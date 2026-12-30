/* OUT OF THE STUDIO, AND BLOOBY PULLS THE CLOTH OFF (the owner's Yes, Dec 30, to "Out of the Studio" on the page "Where Blooby turns up"; posts.py leaps() says
 * when: a piece released from the Studio, to its maker alone and once). Its page comes up with a cloth over the piece. He looks over the top of it (him.js, cloth),
 * takes hold, has a look down at it, and pulls; the piece is there, whole, for a moment, and then it begins to draw itself.
 *
 * ON A DESK the drawing stands at the very top of the window, with no room over it, so there he is between the cloth and the paper: he comes up as the cloth comes
 * down a little, looks over it, and goes down with it. The paper behind him is bare until it goes, so he is never standing on the drawing.
 *
 * NOBODY WAITS FOR HIM WHO WOULD RATHER NOT: a touch on the cloth, or any key, and it is off at once; its picture or his late, and the piece is simply there. With
 * no motion wanted he is there holding it, still, and they fade.
 *
 *   BloobyLeap.then(f)     as leap.js's: f, once the piece has been seen; at once where there is no cloth (posts.js: the drawing plays, or is signed) */
(function () {
  'use strict';
  var doc = document, page = doc.querySelector('.post-page'), spot = doc.querySelector('[data-cloth]'), paper = page && page.querySelector('.post-art .skribl-inline'), next = [], over = false, off = false;
  var LATE = 1800, SEEN = 1000, SINK = 150;      // (how long the pictures are waited for; how long the piece is there whole before it plays; how far the cloth comes down for him on a desk)

  function done() { if (over) return; over = true; next.splice(0).forEach(function (f) { f(); }); }
  window.BloobyLeap = { then: function (f) { if (over) f(); else next.push(f); } };

  /* The address loses the note that asked for it: a reload, a Back to it and the address passed on are the page as any other. */
  try {
    var u = new URL(window.location.href);
    if (u.searchParams.has('note')) { u.searchParams.delete('note'); window.history.replaceState(window.history.state, '', u.pathname + u.search + u.hash); }
  } catch (e) { /* (the page says it to its maker alone, and only while it is new) */ }

  function bare() { if (page) page.classList.remove('is-covered', 'is-leapt'); if (spot && spot.parentNode) spot.parentNode.removeChild(spot); }
  if (!spot || !paper || !spot.animate || !window.BloobyHim) { bare(); return done(); }
  var still = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  function add(tag, cls, into) { var e = doc.createElement(tag); e.className = cls; into.appendChild(e); return e; }

  /* THE CLOTH OVER IT, from before the page is first shown: a little wider than the paper, its hem a little lower. */
  var at = paper.getBoundingClientRect(), inside = at.top < 96 || !!(window.matchMedia && window.matchMedia('(min-width: 900px)').matches);
  spot.hidden = false;
  var o = spot.getBoundingClientRect();      // (from where it stands, whatever it is placed by)
  spot.style.left = at.left - o.left + 'px'; spot.style.top = at.top - o.top + 'px'; spot.style.width = at.width + 'px'; spot.style.height = at.height + 'px';
  var him = doc.createElement('span'), frame = add('div', 'cloth-window', spot), mover = add('div', 'cloth-mover', frame), sheet = add('img', 'cloth-sheet', mover);
  /* (Over the drawing he and his light are in a window of their own, as wide as the screen and no wider: past the side of it they would make the whole page wider.) */
  var over_ = inside ? null : doc.createElement('div');
  him.className = 'cloth-him' + (inside ? ' is-inside' : ''); him.setAttribute('data-him', inside ? 'curtain' : 'cloth'); him.setAttribute('data-him-from', spot.getAttribute('data-him-from'));
  sheet.alt = '';
  var foot = inside ? Math.max(26, window.innerHeight - at.bottom) : 26;      // (coming down it hangs over what is under the drawing, to the foot of the window)
  frame.style.bottom = -foot + 'px'; mover.style.bottom = foot - 19 + 'px';
  frame.style.right = -Math.min(6 + at.width * 0.03, doc.documentElement.clientWidth - at.right) + 'px';      // (its side leans in below its corner: past the paper there too)
  page.classList.add('is-leapt');

  function then(go, f) { if (go.finished) go.finished.then(f, f); else go.onfinish = f; }

  /* OFF IT COMES. Over the top and away behind the drawing, swinging as it goes; or down, and him with it. */
  function pull() {
    if (off) return;
    off = true;
    page.classList.remove('is-covered');
    var h = at.height, steps = [], n = 24, go;
    for (var i = 0; i <= n; i++) {
      var t = i / n * 710, q = t < 150 ? 0.035 * (3 - 2 * t / 150) * t * t / 22500 : 0, e = (t - 150) / 560;
      if (t >= 150) q = 0.035 + e * e * e * 0.45 + e * 0.55;
      var w = Math.sin(Math.PI * Math.min(1, q));
      steps.push(inside ? { transform: 'translateY(' + (SINK - 14 * Math.sin(Math.PI * Math.min(1, t / 300)) + q * q * (h + foot + 20)).toFixed(1) + 'px) rotate(' + (2.4 * w).toFixed(2) + 'deg)' }
        : { transform: 'translateY(' + (-q * (h + 46) + 24 * w).toFixed(1) + 'px) rotate(' + (-8 * w).toFixed(2) + 'deg) skewX(' + (t < 150 ? 0 : 2.2 * Math.sin(e * 7)).toFixed(2) + 'deg)' });
    }
    go = mover.animate(steps, { duration: 710, easing: 'linear', fill: 'both' });
    then(go, function () { bare(); setTimeout(done, SEEN); });
  }
  function hurry() { doc.removeEventListener('keydown', hurry); if (off) return; if (him.parentNode && him._him && !him.hidden) him.dispatchEvent(new CustomEvent('him-hurry')); else pull(); if (!off) pull(); }
  spot.addEventListener('click', hurry);
  doc.addEventListener('keydown', hurry);
  him.addEventListener('him', function (e) {
    if (e.detail === 'peek' && inside && !off) mover.animate([{ transform: 'none' }, { transform: 'translateY(' + SINK + 'px)' }], { duration: 640, easing: 'cubic-bezier(.2,.75,.3,1)', fill: 'both' });
    if (e.detail === 'pull') pull();
    if (e.detail === 'none') pull();
  });

  /* His picture is asked for beside the cloth's, and he comes once it is there. */
  var late = 0, early = new Image();
  early.src = spot.getAttribute('data-him-from');
  function wait() { late = setTimeout(function () { bare(); done(); }, LATE); }
  if (doc.hidden) doc.addEventListener('visibilitychange', function seen() { if (!doc.hidden) { doc.removeEventListener('visibilitychange', seen); if (!him.parentNode) wait(); } }); else wait();
  sheet.src = spot.getAttribute('data-cloth');
  function both(i) { return i.decode ? i.decode() : new Promise(function (ok, no) { i.onload = ok; i.onerror = no; }); }
  Promise.all([both(sheet), both(early)]).then(function () {
    if (over || off) return;
    clearTimeout(late);
    if (inside) { mover.insertBefore(him, null); if (still) mover.style.transform = 'translateY(' + SINK + 'px)'; } else {
      over_.className = 'cloth-over'; over_.style.left = -at.left + 'px'; over_.style.width = doc.documentElement.clientWidth + 'px'; over_.style.height = at.top + 18 + 'px';
      him.style.left = at.right - 74 + 'px'; over_.appendChild(him); spot.insertBefore(over_, frame);
    }
    window.BloobyHim.look(spot);
    if (still) setTimeout(function () { off = true; page.classList.remove('is-covered'); then(spot.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 360, fill: 'both' }), function () { bare(); done(); }); }, 1300);
  }, function () { clearTimeout(late); bare(); done(); });
})();
