/* The papers on a new drawing's empty canvas, said: a tap is the draw drawer's own pick, and a stroke that starts on one is a stroke (THE PAPER, SAID: the owner's B, Dec 11; DECISIONS.md, "The paper, said").
 * The empty canvas's own words carry the three main papers and "Everyone
 * sees it on this paper" (_skribl_paper_pick.html, a new drawing's only).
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
 * restored, a pick in the drawer: the row says it, because the drawer does.
 *
 * It goes with the words: the first stroke hides them (each editor's own
 * empty-canvas rule), and the stylesheet takes the row out of reach as they
 * fade (styles.css, THE PAPER, SAID). */
(function () {
  'use strict';
  var pick = document.querySelector('[data-paper-pick]');
  var group = document.getElementById('bgGroup');
  if (!pick || !group) return;
  var opts = Array.prototype.slice.call(pick.querySelectorAll('[data-paper]'));

  function lit() {
    var on = group.querySelector('.bg-swatch.active[data-bg]');
    var hex = on ? String(on.getAttribute('data-bg')).toLowerCase() : '';
    opts.forEach(function (b) {
      b.setAttribute('aria-pressed', String(String(b.getAttribute('data-paper')).toLowerCase() === hex));
    });
  }

  /* A TAP PICKS, A STROKE DRAWS. The papers sit in the canvas's middle, where
   * a first stroke often starts, and a press on one must not swallow it. A
   * press that moves before it lifts is a stroke: it is handed to the canvas
   * where it began (the editor's own pointerdown at the press's first point,
   * then the move that showed it was one; the editor captures the pointer
   * there, as it does any stroke, so the rest of it arrives on the canvas
   * itself, and the click its lift brings goes there too) and nothing is
   * picked. Only a press that lifts where it landed is a tap. A finger on a paper scrolls and zooms nothing: the canvas's own
   * rule (touch-action in the stylesheet; a touchmove refused here, as the
   * canvas refuses one, for iOS). */
  var SLOP = 6;
  var press = null, handed = false;
  function canvasOf() { return document.getElementById('canvas') || document.getElementById('pad'); }
  function again(type, e, x, y) {
    return new PointerEvent(type, {
      bubbles: true, cancelable: true, composed: true,
      pointerId: e.pointerId, pointerType: e.pointerType, isPrimary: e.isPrimary,
      clientX: x, clientY: y, screenX: e.screenX + (x - e.clientX), screenY: e.screenY + (y - e.clientY),
      pressure: e.pressure, tangentialPressure: e.tangentialPressure, tiltX: e.tiltX, tiltY: e.tiltY,
      twist: e.twist, width: e.width, height: e.height,
      button: type === 'pointerdown' ? 0 : -1, buttons: 1
    });
  }
  pick.addEventListener('pointerdown', function (e) {
    if (!e.target.closest('[data-paper]') || (e.button != null && e.button !== 0)) return;
    press = e;
    handed = false;
  });
  document.addEventListener('pointermove', function (e) {
    if (!press || handed || e.pointerId !== press.pointerId) return;
    if (Math.hypot(e.clientX - press.clientX, e.clientY - press.clientY) < SLOP) return;
    var c = canvasOf();
    if (!c) return;
    handed = true;
    c.dispatchEvent(again('pointerdown', press, press.clientX, press.clientY));
    c.dispatchEvent(again('pointermove', e, e.clientX, e.clientY));
  }, true);
  function lift(e) { if (press && e.pointerId === press.pointerId) press = null; }
  document.addEventListener('pointerup', lift, true);
  document.addEventListener('pointercancel', lift, true);
  pick.addEventListener('touchmove', function (e) { if (e.cancelable) e.preventDefault(); }, { passive: false });

  pick.addEventListener('click', function (e) {
    var b = e.target && e.target.closest && e.target.closest('[data-paper]');
    if (!b) return;
    var hex = String(b.getAttribute('data-paper')).toLowerCase();
    var sw = Array.prototype.find.call(group.querySelectorAll('.bg-swatch[data-bg]'), function (s) {
      return String(s.getAttribute('data-bg')).toLowerCase() === hex;
    });
    if (sw) sw.click();
    lit();
  });

  new MutationObserver(lit).observe(group, { subtree: true, attributes: true, attributeFilter: ['class'] });
  lit();

  /* THE PAPERS ARE THE PEN'S. Another tool takes the canvas's taps (Flip's
   * Fill and Stamp land where you tap, Text puts its words there, Recolor
   * picks a line): while one is the tool, or Text is open, the papers fade
   * out of the way, out of reach, and come back with the pen. The words stay.
   * AND NOT OVER A PHOTO: a photo on the canvas covers its paper, so
   * "Everyone sees it on this paper" would not be true, and the papers sat
   * on the photo's middle (main red after #1301, verify_photoblur: the edge
   * it reads runs down that middle). While the photo drawer's drop zone says
   * one is on (`loaded`, both editors: _skribl_image_drawer.html), they step
   * aside the same way, and come back when it is removed. */
  var pen = document.getElementById('penToolBtn');
  var photo = document.getElementById('photoUploadBtn');
  function aside() {
    var b = document.body.classList;
    pick.classList.toggle('is-aside', !!((pen && !pen.classList.contains('active'))
      || (photo && photo.classList.contains('loaded'))
      || b.contains('text-open') || b.contains('text-placing') || b.contains('text-writing') || b.contains('recoloring')));
  }
  if (pen) new MutationObserver(aside).observe(pen, { attributes: true, attributeFilter: ['class'] });
  if (photo) new MutationObserver(aside).observe(photo, { attributes: true, attributeFilter: ['class'] });
  new MutationObserver(aside).observe(document.body, { attributes: true, attributeFilter: ['class'] });
  aside();
})();
