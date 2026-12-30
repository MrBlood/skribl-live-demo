/* BLOOBY LOOKS UP OVER THE FOOT OF A BLANK PAPER (the owner's Yes, Dec 30, to "A blank canvas" on the page "Where Blooby turns up"), in the Pad and in Flip.
 *
 * QUIETER THAN HE ONCE WAS THERE. After v323 the owner took him off this very spot, where he stood over "Draw anything" with his pen: "It's too much." So the page brings
 * this file only once nobody has moved for a couple of seconds over a paper with nothing on it (skribl/brand.py, `blank`; app.py): whoever opens it and draws never meets
 * him, and nothing of him is on the way of the first line. Only his eyes come up, looking at the paper, as somebody waiting to see what you'll draw.
 *
 * GONE THE MOMENT YOU BEGIN: a pen, a finger or a mouse put down anywhere, a key, a mouse come near him, or anything on the paper, and he is under its edge in a tenth of a
 * second, and does not come again for this drawing. He catches no touch, and he is no part of the drawing. With no motion wanted he is there, still, and then isn't.
 *
 * ONE THING AT A TIME, AND NEVER OVER THE WORDS: he doesn't come while something is open or asked over the paper, while it is turned over to its words (the Bloob side), on
 * a first visit's hello, "New here?", small drawing or Home Screen card, or where the paper is too low for him to stand clear of what is written on it (a phone on its side).
 *
 * AUTOMATION MEETS HIM ONLY WHEN IT ASKS (window.__bloobyBlankForce), as it does Skribl's hello: he comes after a stillness, so every check that stops to think on an
 * empty canvas would have him on it, or not.
 *
 * HE IS him.js's `blank`. His picture's address is in this file's own (?him=); his few rules are said here, since the site's stylesheet is not on Skribl's pages. */
(function () {
  'use strict';
  var RIGHT = 92, SIDE = 69, TALL = 81, AIR = 10;      // (his middle from the paper's right edge, half of him, how high he stands, and the room round him; in px)
  /* (What comes by itself and is up: a hint, a first visit's small drawing, another drawing waiting, the Home Screen's card, which lies just where he would stand. And on
     the one visit the first-open hello comes to, he doesn't, not even after it: that was the hello.) */
  var UP = '.skribl-hint.in, .canvas-empty-once.is-on, .othertab:not([hidden]), .hs-banner:not([hidden])';
  var doc = document, root = doc.documentElement, me = doc.currentScript, hint = doc.querySelector('#canvasEmptyHint, #flipEmptyHint'), paper = hint && hint.parentNode;
  var from = me && new URL(me.src, window.location.href).searchParams.get('him'), box = null, watch = null, over = false;
  var still = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  if (!paper || !from || !window.BloobyHim || !window.MutationObserver || (navigator.webdriver && window.__bloobyBlankForce !== true)) return;

  function blank() { return !hint.classList.contains('hidden') && !!hint.getClientRects().length && !root.classList.contains('skribl-coming'); }
  function spot() { var r = paper.getBoundingClientRect(), x = r.right - RIGHT; return { left: x - SIDE, right: x + SIDE, top: r.bottom - TALL, bottom: r.bottom, wide: r.width }; }
  function clear() {
    var s = spot(), said = [].slice.call(hint.children);
    return s.wide > (RIGHT + SIDE) * 1.2 && !root.classList.contains('skribl-covered') && !doc.body.classList.contains('on-bloob') && !root.hasAttribute('data-hello-comes') && !doc.querySelector(UP)
      && !said.some(function (e) { var w = e.getBoundingClientRect(); return w.width && w.bottom > s.top - AIR && w.right > s.left - AIR && w.left < s.right + AIR; });
  }
  if (!blank() || !clear()) return;

  /* IS HIS OWN DARK LINE LOST ON THIS PAPER? Then the soft light stands behind him, as on a dark page (3 to 1 is what a line needs). The paper says its colour on the
     Pad's frame, and on Flip's own canvas. */
  function dark() {
    var pad = doc.getElementById('pad'), c = (getComputedStyle(pad || paper.closest('.canvas-wrap') || paper).backgroundColor.match(/[\d.]+/g) || []).map(Number);
    if (c.length < 3) return !paper.closest('.light-bg');
    var l = [0.2126, 0.7152, 0.0722].reduce(function (sum, w, i) { var v = c[i] / 255; return sum + w * (v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4)); }, 0);
    return l < 0.14;
  }

  function off() { if (box && box.parentNode) box.parentNode.removeChild(box); }
  function begin() {
    if (over) return;
    over = true;
    doc.removeEventListener('pointerdown', begin, true); doc.removeEventListener('keydown', begin, true); doc.removeEventListener('pointermove', near, true);
    window.removeEventListener('resize', begin);
    watch.disconnect();
    if (box.querySelector('canvas') && !still) box.dispatchEvent(new CustomEvent('him-hurry')); else off();
    setTimeout(off, 400);
  }
  function near(e) { if (e.pointerType !== 'touch') { var s = spot(); if (e.clientX > s.left - 28 && e.clientX < s.right + 28 && e.clientY > s.top - 28 && e.clientY < s.bottom + 12) begin(); } }

  box = doc.createElement('span');
  box.setAttribute('aria-hidden', 'true'); box.setAttribute('data-him', 'blank'); box.setAttribute('data-him-from', from);
  box.style.cssText = 'position:absolute;right:' + RIGHT + 'px;bottom:0;width:0;height:0;pointer-events:none;z-index:2';
  box.addEventListener('him', function (e) {
    if (e.detail === 'none' || e.detail === 'gone') return off();
    if (e.detail !== 'here') return;
    var light = box.querySelector('.him-light');
    [].forEach.call(box.children, function (c) { c.style.position = 'absolute'; c.style.left = '50%'; });
    if (!light) return;
    light.style.translate = '-50% 0'; light.style.opacity = 0;
    if (dark()) { light.style.transition = 'opacity .36s ease'; requestAnimationFrame(function () { requestAnimationFrame(function () { light.style.opacity = 1; }); }); }
  });
  watch = new MutationObserver(function () { if (!blank()) begin(); });
  watch.observe(hint, { attributes: true, attributeFilter: ['class'] });
  doc.addEventListener('pointerdown', begin, true); doc.addEventListener('keydown', begin, true); doc.addEventListener('pointermove', near, true);
  window.addEventListener('resize', begin);
  paper.appendChild(box);
  window.BloobyHim.look(paper);
})();
