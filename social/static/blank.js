/* BLOOBY LOOKS UP OVER THE FOOT OF A BLANK PAPER (the owner's Yes, Dec 30, to "A blank canvas" on the page "Where Blooby turns up"), in the Pad and in Flip.
 *
 * QUIETER THAN HE ONCE WAS THERE. After v323 the owner took him off this very spot, where he stood over "Draw anything" with his pen: "It's too much." So the page brings
 * this file only once nobody has moved for a couple of seconds over a paper with nothing on it (skribl/brand.py, `blank`; app.py): whoever opens it and draws never meets
 * him, and nothing of him is on the way of the first line. Only his eyes come up, looking at the paper, as somebody waiting to see what you'll draw.
 *
 * GONE THE MOMENT YOU BEGIN: a pen, a finger or a mouse put down anywhere, a key, or anything on the paper, and he is under its edge in a tenth of a second, and does not
 * come again for this drawing. He catches no touch, and he is no part of the drawing. With no motion wanted he is there, still, and then isn't.
 *
 * HE IS him.js's `blank`. His picture's address is in this file's own (?him=); his few rules are said here, since the site's stylesheet is not on Skribl's pages. */
(function () {
  'use strict';
  var doc = document, me = doc.currentScript, hint = doc.querySelector('#canvasEmptyHint, #flipEmptyHint'), paper = hint && hint.parentNode, box, watch, over = false;
  var from = me && new URL(me.src, window.location.href).searchParams.get('him');
  if (!paper || !from || !window.BloobyHim || !window.MutationObserver) return;
  function blank() { return !hint.classList.contains('hidden') && !(window.SkriblDrawBack && window.SkriblDrawBack.state && window.SkriblDrawBack.state()); }
  if (!blank()) return;

  function off() { if (box && box.parentNode) box.parentNode.removeChild(box); }
  function begin() {
    if (over) return;
    over = true;
    doc.removeEventListener('pointerdown', begin, true); doc.removeEventListener('keydown', begin, true);
    if (watch) watch.disconnect();
    if (box.querySelector('canvas') && !still) box.dispatchEvent(new CustomEvent('him-hurry')); else off();
    setTimeout(off, 400);
  }
  var still = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  box = doc.createElement('span');
  box.setAttribute('aria-hidden', 'true'); box.setAttribute('data-him', 'blank'); box.setAttribute('data-him-from', from);
  box.style.cssText = 'position:absolute;right:92px;bottom:0;width:0;height:0;pointer-events:none;z-index:2';
  box.addEventListener('him', function (e) {
    if (e.detail === 'none') return off();
    if (e.detail === 'gone') return off();
    if (e.detail !== 'here') return;
    // (A dark paper has the soft light behind him, as a dark page does; the paper says which it is: .light-bg, on the Pad's frame and on Flip's.)
    var light = box.querySelector('.him-light'), dark = !paper.closest('.light-bg');
    [].forEach.call(box.children, function (c) { c.style.position = 'absolute'; c.style.left = '50%'; });
    if (light) { light.style.translate = '-50% 0'; light.style.transition = 'opacity .36s ease'; light.style.opacity = 0; if (dark) requestAnimationFrame(function () { light.style.opacity = 1; }); }
  });
  watch = new MutationObserver(function () { if (!blank()) begin(); });
  watch.observe(hint, { attributes: true, attributeFilter: ['class'] });
  doc.addEventListener('pointerdown', begin, true); doc.addEventListener('keydown', begin, true);
  paper.appendChild(box);
  window.BloobyHim.look(paper);
})();
