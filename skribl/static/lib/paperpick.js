/* The paper a new drawing is on, in the bar where Undo and Redo will be (THE PAPER, IN THE BAR: the owner, Dec 30; DECISIONS.md, "A paper with nothing on it").
 * Until there is anything to undo a little fan of papers stands there
 * (_skribl_paper_pick.html), and pressed, the papers come up over the bar.
 * Shared by the Pad and Flip, which both build their papers from the draw
 * drawer's one template (_skribl_draw_drawer.html, #bgGroup).
 *
 * IT PICKS NOTHING OF ITS OWN. A tap presses the drawer's own swatch for
 * that paper, so the editor paints, lights and saves it exactly as a tap in
 * the drawer does, and lib/canvasground.js hears a ground picked by hand (a
 * pick, even of the paper already on, is the person's: the canvas no longer
 * follows the theme). The ring is the drawer's: whichever swatch the drawer
 * has lit, the row lights the same paper, or none for a paper the row does
 * not carry (navy, say). So a theme switch on a blank canvas, a draft
 * restored, a pick in the drawer: the row says it, because the drawer does,
 * and so does the sheet in front of the fan.
 *
 * WHOSE PLACE IT IS is on <html>, `on-paper`: the canvas is empty (the
 * editors' own word for it, their hint's `hidden`) and there is nothing to
 * undo. A line undone to nothing can still be brought back: then the fan has
 * Undo's place alone, and Redo stands beside it (`redo-kept`). The early
 * script says it before the first frame (_skribl_fit_early.html), and takes it
 * back where this file does not come; from then on it is said here. */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  var tray = doc.querySelector('[data-paper-pick]'), btn = doc.getElementById('paperBtn'), group = doc.getElementById('bgGroup');
  var hint = doc.querySelector('#canvasEmptyHint, #flipEmptyHint'), undo = doc.querySelector('#undoBtn, #undo'), redo = doc.querySelector('#redoBtn, #redo');
  if (!tray || !btn || !group || !hint || !undo || !redo) return;
  var opts = Array.prototype.slice.call(tray.querySelectorAll('[data-paper]'));
  var any = tray.querySelector('[data-paper-any]'), anyIn = any && any.querySelector('input[type="color"]');
  var anyDot = any && any.querySelector('.paper-dot');
  var custom = doc.getElementById('customBgInput'), customBtn = doc.getElementById('customBgBtn');
  var photo = doc.getElementById('photoUploadBtn');
  function hexOf(b) { return String(b.getAttribute('data-paper')).toLowerCase(); }

  /* The ring in the row, and the fan: the paper it is on in front, two of the others behind. */
  function lit() {
    var on = group.querySelector('.bg-swatch.active[data-bg]');
    var hex = on ? String(on.getAttribute('data-bg')).toLowerCase() : '', now = hex;
    opts.forEach(function (b) { b.setAttribute('aria-pressed', String(hexOf(b) === hex)); });
    // The rainbow is ringed when the drawer's own is (a colour picked there or here), its middle that colour.
    if (any) {
      var mine = !!(customBtn && customBtn.classList.contains('active')), c = customBtn && customBtn.style.getPropertyValue('--custom-color');
      any.classList.toggle('is-on', mine);
      anyDot.classList.toggle('has-color', !!(mine && c));
      if (mine && c) { anyDot.style.setProperty('--custom-color', c); now = c; }
    }
    if (!now) return;
    var rest = opts.map(hexOf).filter(function (h) { return h !== now; });
    btn.style.setProperty('--fan-on', now); btn.style.setProperty('--fan-left', rest[0]); btn.style.setProperty('--fan-right', rest[1]);
  }

  /* ---- Whose place it is ---- */
  function empty() {
    return !hint.classList.contains('hidden') && undo.disabled && hint.getClientRects().length > 0      // (a draw-back's canvas has no hint: her paper is hers)
      && !(photo && photo.classList.contains('loaded'));      // (a photo covers its paper: the drawer's own zone says one is on)
  }
  function sync() {
    var on = empty();
    root.classList.toggle('on-paper', on);
    root.classList.toggle('redo-kept', on && !redo.disabled);
    if (!on) open(false);
    place();
  }
  /* Between Undo and Redo, wherever the bar has them; or over Undo, with Redo beside it. */
  function place() {
    var last = root.classList.contains('redo-kept') ? undo : redo, a = undo.offsetLeft, z = last.offsetLeft + last.offsetWidth;
    if (z > a) btn.style.left = (a + z) / 2 + 'px';
    if (tray.hidden) return;
    /* Over it, and never past the drawing's own sides. */
    var bar = undo.offsetParent.getBoundingClientRect(), paper = hint.parentNode.getBoundingClientRect(), f = btn.getBoundingClientRect(), w = tray.offsetWidth;
    var side = 8, left = Math.max(side, Math.min(paper.left, innerWidth - side - w)), right = Math.min(innerWidth - side, Math.max(paper.right, left + w));
    var x = Math.max(left, Math.min(f.left + f.width / 2 - w / 2, right - w));
    var fixed = getComputedStyle(tray).position === 'fixed';      // (over a bar that scrolls sideways, on the smallest phones: lib/toolscroll.js)
    tray.style.left = x - (fixed ? 0 : bar.left + undo.offsetParent.clientLeft - undo.offsetParent.scrollLeft) + 'px';
    tray.style.bottom = fixed ? innerHeight - bar.top + 8 + 'px' : '';
    tray.style.setProperty('--from', f.left + f.width / 2 - x - tray.clientLeft + 'px');      // (its little V, at the fan's middle)
  }

  /* ---- The papers, up over the bar ---- */
  function up() { return !tray.hidden && !tray.classList.contains('is-away'); }
  function open(on, back) {
    var was = up();
    tray.classList.remove('is-away');
    tray.hidden = !on;
    if (was !== on) said(on, back);
  }
  function said(on, back) {
    if (on) bring();
    btn.classList.toggle('open', on);
    btn.setAttribute('aria-expanded', String(on));
    if (on) place(); else if (back) btn.focus();
  }
  btn.addEventListener('click', function (e) {
    open(!up());
    if (up() && !e.detail) (opts.filter(function (b) { return b.getAttribute('aria-pressed') === 'true'; })[0] || opts[0]).focus();      // (by the keys: to the one it is on)
  });
  // A press anywhere else puts them away, and does what it does: a line begun with them up is a line.
  doc.addEventListener('pointerdown', function (e) { if (!tray.hidden && !tray.contains(e.target) && !btn.contains(e.target)) open(false); }, true);
  doc.addEventListener('keydown', function (e) {
    if (tray.classList.contains('is-away') && tray.contains(doc.activeElement)) { open(false); btn.focus(); if (e.key === 'Escape') e.stopPropagation(); return; }      // (put away unseen, below: the keys are the fan's again)
    if (e.key !== 'Escape' || !up()) return;
    e.stopPropagation(); e.preventDefault();
    open(false, true);
  }, true);
  tray.addEventListener('focusout', function (e) { if (e.relatedTarget && !tray.contains(e.relatedTarget) && e.relatedTarget !== btn) open(false); });

  /* A PAPER PICKED CLEARS THE CANVAS (the owner, Dec 12: "once you select
   * paper the canvas should clear"): the papers go, and the words a first
   * drawing has, in the first stroke's own fade (styles.css). They come back
   * only with another drawing begun (lib/handwords.js). */
  function chosen(keys) { hint.classList.add('is-picked'); open(false, keys); }

  /* AND THE PAGE TURNS TO IT (the page the owner pressed, Dec 30): the paper it
   * was on, a sheet of it, is taken off by its corner, and what was picked is
   * there already under it (lib/paperturn.js, brought as the papers come up).
   * Where it can't, or needn't, the paper just changes: the same one picked, no
   * motion wanted, a grain or the grid on it, a paper not all in the window. */
  var sheet = doc.querySelector('.canvas-wrap') || doc.getElementById('pad'), brought = false, still = matchMedia('(prefers-reduced-motion: reduce)');
  function bring() {
    if (brought || still.matches) return;
    brought = true;
    var js = doc.createElement('script');
    js.src = tray.getAttribute('data-turn');
    doc.head.appendChild(js);
  }
  function ground() { return (getComputedStyle(sheet).backgroundColor.match(/[\d.]+/g) || []).map(Number); }
  function plain() {
    var r = sheet.getBoundingClientRect(), grid = doc.getElementById('gridBtn');
    return !still.matches && r.top >= 0 && r.bottom <= innerHeight && !(grid && (grid.classList.contains('active') || grid.getAttribute('aria-checked') === 'true'))
      && ![].some.call(doc.querySelectorAll('.grain-layer'), function (e) { return e.getClientRects().length > 0; });
  }
  function onto(change) {
    var was = ground(), T = window.SkriblPaperTurn, svg = hint.querySelector('.canvas-empty-hand'), can = T && was.length >= 3 && plain(), words = null, r, s;
    if (can && svg && svg.getAttribute('data-state') === 'done') {      // (the words, where they are still on it, go with the sheet)
      r = sheet.getBoundingClientRect(); s = svg.getBoundingClientRect();
      if (s.width) words = { d: svg.firstElementChild.getAttribute('d'), x: s.left - r.left, y: s.top - r.top, k: s.width / svg.viewBox.baseVal.width, wide: +svg.firstElementChild.getAttribute('stroke-width'), ink: getComputedStyle(svg).color };
    }
    change();      // (first, whatever becomes of the sheet)
    if (can && ground().join() !== was.join()) T.off(sheet, was.slice(0, 3), words);
  }
  tray.addEventListener('click', function (e) {
    var b = e.target && e.target.closest && e.target.closest('[data-paper]');
    if (!b) return;
    var sw = Array.prototype.find.call(group.querySelectorAll('.bg-swatch[data-bg]'), function (s) {
      return String(s.getAttribute('data-bg')).toLowerCase() === hexOf(b);
    });
    onto(function () { if (sw) sw.click(); });
    lit();
    chosen(!e.detail);
  });

  /* ANY COLOR (the owner, Dec 12: "one of the choices should be the rainbow
   * choose a color circle"): the draw drawer's own rainbow, its picker the
   * option itself, invisible over it, as the drawer's is. What it picks is
   * the drawer's custom colour, handed to the drawer's own picker
   * (#customBgInput), so the editor paints, rings and saves it as a pick in
   * the drawer does, and lib/canvasground.js hears it as the person's. The
   * papers go once the colour is set (its change). In most browsers that is as
   * the picker closes; in Apple's it is every touch in it, and a picker goes
   * when what it belongs to does: so there they are only out of sight, and
   * hidden at the next press anywhere, or key. */
  if (anyIn && custom) {
    ['input', 'change'].forEach(function (k) {
      anyIn.addEventListener(k, function () {
        custom.value = anyIn.value;
        custom.dispatchEvent(new Event(k, { bubbles: true }));
        if (k !== 'change' || !up()) return;
        if (!/Apple/.test(navigator.vendor)) { chosen(doc.activeElement === anyIn); return; }
        hint.classList.add('is-picked'); tray.classList.add('is-away'); said(false);
      });
    });
    anyIn.value = custom.value;
  } else if (any) {
    any.hidden = true;
  }

  // (A canvas made empty again after it had a line is no longer just picked: `is-picked` is over.)
  var wasHidden = hint.classList.contains('hidden');
  function words() {
    var h = hint.classList.contains('hidden');
    if (wasHidden && !h) hint.classList.remove('is-picked');
    wasHidden = h;
  }
  new MutationObserver(function () { words(); sync(); }).observe(hint, { attributes: true, attributeFilter: ['class'] });
  [undo, redo].forEach(function (b) { new MutationObserver(sync).observe(b, { attributes: true, attributeFilter: ['disabled'] }); });
  if (photo) new MutationObserver(sync).observe(photo, { attributes: true, attributeFilter: ['class'] });
  new MutationObserver(sync).observe(doc.body, { attributes: true, attributeFilter: ['class'] });
  new MutationObserver(lit).observe(group, { subtree: true, attributes: true, attributeFilter: ['class', 'style'] });
  var bar = undo.offsetParent;
  if (window.ResizeObserver) new ResizeObserver(place).observe(bar || undo);
  if (bar) new MutationObserver(place).observe(bar, { attributes: true, attributeFilter: ['class'] });      // (a small phone's bar is laid again as it is found to scroll: lib/toolscroll.js)
  window.addEventListener('resize', place);
  lit(); sync();
  requestAnimationFrame(function () { requestAnimationFrame(function () { root.classList.add('paper-up'); }); });
  btn.setAttribute('data-up', '');      // (this file has come: _skribl_fit_early.html asks)
  if (btn.early && root.classList.contains('on-paper')) open(true);      // (pressed before this file had come)
})();
