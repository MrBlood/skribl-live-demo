/* The header's ground, only while the drawing is under it.
 *
 * On the Pad and Flip the header has no card at rest (styles.css, NO CONTAINER
 * AT REST): its controls sit on the page. A phone pins the header (sticky), so
 * once the page scrolls -- the Pen drawer opening is what scrolls it -- the
 * drawing slides under the controls, and Play, Tune and the menu would sit on
 * the ink. This marks the header .over-canvas whenever anything is under it:
 * the page scrolled at all (the drawing, the dock, a drawer or a settings
 * panel passing beneath), or the canvas's box overlapping the header's with
 * no scroll. The stylesheet gives it its ground back for that long.
 *
 * Measured, not inferred from scrollY: what matters is whether the two boxes
 * overlap, and the canvas moves for reasons other than a scroll (a drawer
 * opening above the fold, the canvas re-fitting to a new aspect). Each check is
 * one pair of getBoundingClientRect calls, batched to one per frame.
 *
 * Loaded by the Pad and Flip, which each call SkriblHeaderGlass.wire(header,
 * canvas) with their own canvas (app.js, flip.js). The player keeps its header
 * card and does not load this.
 */
(function (global) {
  'use strict';
  var doc = global.document;

  function wire(header, canvas) {
    if (!header || !canvas) return;
    var queued = false;
    function check() {
      queued = false;
      var a = header.getBoundingClientRect(), b = canvas.getBoundingClientRect();
      // ANYTHING scrolled under the header gets the ground, not only the
      // drawing (owner's iPhone, after v321). Scrolled to the end of a long
      // drawer (Music, Fine-tune) the drawing had passed above the header and
      // the dock's icons showed through it, stacked on the header's own; and
      // Flip's Playback settings open ABOVE the drawing, so its panel slid
      // under a header with no ground at all. The page at rest is not
      // scrolled, so "no container at rest" still holds. The overlap stays
      // for the canvas moving with no scroll (re-fitting, a drawer above it).
      var scrolled = (global.scrollY || doc.documentElement.scrollTop || 0) > 1;
      // (On the words' side the paper is kept clear of the bar and only passes it on its way: lib/bloob.js room.)
      var over = scrolled || (!doc.body.classList.contains('on-bloob') && a.bottom > b.top + 1 && a.top < b.bottom - 1 && a.right > b.left && a.left < b.right);
      header.classList.toggle('over-canvas', over);
      // The band's foot (styles.css, .header::before): a fixed strip from the
      // screen's top to here, so it has to be told where "here" is. On the
      // header, whose foot it is, and not on the whole page: said there, every
      // element on it had its style worked out again (Jan 1; FUTURE.md 18b).
      header.style.setProperty('--header-foot', Math.round(a.bottom) + 'px');
    }
    function later() {
      if (queued) return;
      queued = true;
      global.requestAnimationFrame(check);
    }
    global.addEventListener('scroll', later, { passive: true });
    global.addEventListener('resize', later);
    // ...and once either has been moved to its place and has come to rest there: asked half way, it found them one over the other.
    doc.addEventListener('transitionend', function (e) { if (e.propertyName === 'transform' && (e.target === header || e.target.contains(canvas))) later(); });
    if (global.visualViewport) {
      global.visualViewport.addEventListener('scroll', later, { passive: true });
      global.visualViewport.addEventListener('resize', later);
    }
    if (typeof global.ResizeObserver === 'function') {
      var ro = new global.ResizeObserver(later);
      ro.observe(canvas);
      ro.observe(doc.body);
    }
    check();
  }

  global.SkriblHeaderGlass = { wire: wire };
})(window);
