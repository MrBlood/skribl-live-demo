/* BLOOBY LEAPS AS A DRAWING GOES UP (the owner's Yes, Dec 30, to "It's posted" and to "Your very first drawing", on the page "Where Blooby turns up"; posts.py
 * leaps() says when, to its maker alone and once). On the post's own page he leaps out from behind the top of the drawing, his arms in the air, and as he
 * drops back the drawing begins to draw itself. THE VERY FIRST ONE OF THEIR OWN is a big one, up from behind the bar at the foot of the screen, where there is
 * room for it under the drawing; where there isn't, he leaps twice. On a desk the drawing stands at the very top of the window, so he comes up from the foot
 * of it, under the talk, where there is nothing yet.
 *
 * NEVER ON THE DRAWING, AND NOTHING WAITS FOR HIM. What is over the edge he leaps from is seen and what is under it is behind; a tap goes through him; where
 * there is no room for him, or his picture hasn't come in a moment and a half, the page is as it always was. With no motion wanted he stands there, comes up as
 * a fade and goes as one.
 *
 * HE IS THE SPLASH'S OWN STRIP (brand/blooby-splash-jump.webp, harness/tools/blooby.py): his shoes are his own line, open in the middle, and he has no legs and
 * no fingers. IN THE DARK there is a light behind him, so that his line and his shoes show, on before he comes and off after; by day the page is his light. It is
 * behind the words at the drawing's head too, where a long name reaches it.
 *
 *   BloobyLeap.then(f)     f, once he is dropping back; at once where he isn't coming (posts.js: the drawing plays, or is signed) */
(function () {
  'use strict';
  var doc = document, spot = doc.querySelector('[data-leap]'), next = [], over = false;
  var LATE = 1500, SETTLE = 260;                                        // (how long his picture is waited for; how long the page stands before he moves)
  var SMALL = 128, BESIDE = 168, BIG = 262, LEAST = 96, TALL = 566 / 540;    // (how wide he is: on a phone, on a desk, the very first; under the least, he stays away)
  var RISE = 320, HANG = 560, DROP = 270, behind = null;      // (behind: the window his light is in, where that is not his own)

  function done() { if (over) return; over = true; next.splice(0).forEach(function (f) { f(); }); }
  window.BloobyLeap = { then: function (f) { if (over) f(); else next.push(f); } };

  /* The address loses the note that asked for him: a reload, a Back to it and the address passed on are the page as any other. */
  try {
    var u = new URL(window.location.href);
    if (u.searchParams.has('note')) { u.searchParams.delete('note'); window.history.replaceState(window.history.state, '', u.pathname + u.search + u.hash); }
  } catch (e) { /* (the page says it to its maker alone, and only while it is new) */ }

  var page = doc.querySelector('.post-page'), paper = page && page.querySelector('.post-art .skribl-inline');
  if (!spot || !paper || !spot.animate) return done();
  var still = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches), first = spot.hasAttribute('data-first');

  function say(tag, cls, into) { var e = doc.createElement(tag); e.className = cls; into.appendChild(e); return e; }
  function dark() { return window.getComputedStyle(doc.documentElement).getPropertyValue('--him-lit').trim() === '1'; }      // (the page's own word for it, however the theme was chosen)
  function fits(room, share) { return room / share / TALL; }

  /* WHERE HE LEAPS FROM: across, the edge, how wide he is, how much of him comes over it, how many times, how much is free over the edge (what is over
     that stands in front of his light), and whether the edge is the screen's own. */
  function place() {
    var p = paper.getBoundingClientRect(), H = window.innerHeight, edge = H, low = p.bottom, w;
    var desk = !!(window.matchMedia && window.matchMedia('(min-width: 900px)').matches);
    if (desk) {
      low = 0;
      [].forEach.call(page.children, function (e) { if (e !== spot && !e.classList.contains('post-art')) low = Math.max(low, e.getBoundingClientRect().bottom); });
      w = Math.min(first ? BIG : BESIDE, fits(H - low - 16, first ? 1.04 : 0.98));
      var head = page.querySelector('.post-head').getBoundingClientRect();
      return w >= LEAST ? { x: head.left + head.width / 2, edge: H, w: w, up: first ? 0.98 : 0.92, times: 1, free: H - low - 12, foot: true } : null;
    }
    if (first) {
      [].forEach.call(doc.querySelectorAll('.nav, .ans-bar'), function (e) {
        var r = e.getBoundingClientRect();
        if (r.height && window.getComputedStyle(e).position === 'fixed') edge = Math.min(edge, r.top);
      });
      w = Math.min(BIG, fits(edge - low - 6, 1.04));
      if (w >= 180) return { x: p.left + p.width / 2, edge: edge, w: w, up: 0.98, times: 1, free: edge - low - 1, foot: true };
    }
    w = Math.min(SMALL, fits(p.top - 2, 0.9));
    return w >= LEAST ? { x: Math.max(p.left + p.width / 2, p.right - w * 0.66 - 16), edge: p.top - 1, w: w, up: 0.84, times: first ? 2 : 1, free: p.top - 1 } : null;
  }

  function leap() {
    var at = place();
    if (!at) return end();
    var w = at.w, h = w * TALL, lit = dark() && window.BloobyLight ? window.BloobyLight(w, { cut: at.free }) : null;
    var W = Math.ceil(Math.max(w, lit ? parseFloat(lit.style.width) : 0)), T = Math.ceil(Math.max(h * 1.08, lit ? parseFloat(lit.style.height) : 0));
    // (Never past the side of the screen, where his light would reach: that makes the whole page wider, and the bar at a phone's foot jumps down and back.)
    var left = at.x - W / 2, most = doc.documentElement.clientWidth - left;
    spot.style.width = Math.min(W, most) + 'px'; spot.style.height = T + 'px'; spot.classList.toggle('is-foot', !!at.foot); spot.hidden = false;
    var o = spot.getBoundingClientRect();      // (from where it stands, whatever it is placed by)
    spot.style.left = left - o.left + 'px'; spot.style.top = at.edge - T - o.top + 'px';
    if (lit) {
      lit.className = 'leap-light'; lit.style.left = W / 2 + 'px'; behind = spot;
      if (!at.foot) { behind = page.insertBefore(spot.cloneNode(false), spot.nextSibling); behind.removeAttribute('data-leap'); behind.classList.add('is-behind'); page.classList.add('is-leapt'); }
      behind.appendChild(lit);
    }
    var him = say('div', 'leap-him', spot); him.style.left = W / 2 + 'px'; him.style.width = w + 'px'; him.style.height = h + 'px'; him.appendChild(strip);
    function y(q) { return 'translateY(' + ((1 - q) * 100).toFixed(2) + '%)'; }
    function pose(i) { return 'translateX(' + (-i * 100 / 7).toFixed(4) + '%)'; }

    if (still) {
      him.style.transform = y(at.up); strip.style.transform = pose(3);
      spot.animate([{ opacity: 0 }, { opacity: 1, offset: 0.12 }, { opacity: 1, offset: 0.86 }, { opacity: 0 }], { duration: 2200, fill: 'both' }).onfinish = end;
      return done();
    }
    var big = at.w > 200 ? 1.2 : 1, before = lit ? 520 : 0, one = (RISE + HANG + DROP) * big, all = before + one * at.times, k = function (ms) { return ms / one; }, last;
    him.style.transform = y(-0.1); strip.style.transform = pose(1);
    for (var n = 0; n < at.times; n++) (function (n) {
      var top = at.times > 1 && !n ? at.up * 0.72 : at.up, o_ = { duration: one, delay: before + n * one, fill: n ? 'forwards' : 'both' };
      // Up as anything thrown goes, fast and then slower; a moment in the air, never quite still; and down as anything falls.
      last = him.animate([{ transform: y(0), easing: 'cubic-bezier(.25,.46,.45,.94)' }, { transform: y(top), offset: k(RISE * big), easing: 'cubic-bezier(.4,0,.6,1)' },
        { transform: y(top + 0.05), offset: k((RISE + HANG / 2) * big), easing: 'cubic-bezier(.4,0,.6,1)' }, { transform: y(top), offset: k((RISE + HANG) * big), easing: 'cubic-bezier(.55,.085,.68,.53)' },
        { transform: y(-0.02) }], o_);
      strip.animate([{ transform: pose(1), easing: 'step-end' }, { transform: pose(2), offset: k(150 * big), easing: 'step-end' }, { transform: pose(3), offset: k(RISE * big), easing: 'step-end' },
        { transform: pose(4), offset: k((RISE + HANG) * big), easing: 'step-end' }, { transform: pose(4) }], o_);
    })(n);
    if (lit) last = lit.animate([{ opacity: 0, easing: 'ease-in-out' }, { opacity: 1, offset: 440 / (all + 480), easing: 'linear' }, { opacity: 1, offset: (all + 40) / (all + 480), easing: 'ease-in-out' }, { opacity: 0 }],
      { duration: all + 480, fill: 'both' });
    setTimeout(done, all - DROP * big);
    // (Taken away as the last of it ends, by its own clock: the page's runs on while a slow phone sets out on the drawing, and he would be gone in the middle of his fall.)
    if (last.finished) last.finished.then(end, end); else last.onfinish = end;
  }
  function end() { [spot, behind].forEach(function (e) { if (e && e.parentNode) e.parentNode.removeChild(e); }); page.classList.remove('is-leapt'); done(); }

  var strip = new Image(); strip.alt = ''; strip.src = spot.getAttribute('data-strip');
  var late = setTimeout(end, LATE);
  (strip.decode ? strip.decode() : new Promise(function (ok, no) { strip.onload = ok; strip.onerror = no; })).then(function () {
    if (over) return;
    clearTimeout(late);
    var go = function () { setTimeout(leap, SETTLE); };
    if (doc.hidden) doc.addEventListener('visibilitychange', function seen() { if (!doc.hidden) { doc.removeEventListener('visibilitychange', seen); go(); } }); else go();
  }, function () { clearTimeout(late); end(); });
})();
