/* SIGNING YOUR NAME (_sign.html; signature.py; the signature, Dec 28): a strip of paper, a finger, and the name as it was written.
 *
 * A REAL STROKE, KEPT AS IT WAS MADE: a brush pen's, thick where the hand is slow and a hair where it is quick (a pen that says how hard it is pressed is
 * asked instead). Nothing of it is straightened or closed up. What a page draws of it is made in one place, on the site (signature.py mark), and comes
 * back with the answer: so nothing is shown as kept that is not.
 *
 *   SocialSign.ask(why, by) -> Promise raises the strip, `why` 'first', 'new' or 'again', from the button `by`: the answer the site gave, or null for not now
 *   SocialSign.first(otherwise)        a drawing of theirs with words has just been posted, their first: signed, the name goes from the strip to its
 *                                      corner; not now, and `otherwise` is what the page would have done
 */
(function () {
  'use strict';
  var doc = document, wrap = doc.getElementById('signSheet'), NS = 'http://www.w3.org/2000/svg';
  if (!wrap || !window.SocialSheet) return;
  var still = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false }, meta = doc.querySelector('meta[name="social-csrf"]');
  function q(s) { return wrap.querySelector(s); }
  function each(list, f) { Array.prototype.forEach.call(list, f); }
  var strip = q('[data-sign-strip]'), cv = strip.querySelector('canvas'), here = q('[data-sign-here]'), over = q('[data-sign-over]'), keep = q('[data-sign-keep]'), not = q('[data-sign-not]'), fail = q('[data-sign-fail]');
  var c = cv.getContext('2d'), lines = [], cur = null, k = 1, colour = getComputedStyle(strip).color, wide = 0, answer = null, said = null, sending = false, no = false;
  // The least ink that is a name, how many lines and points one has at most and how long it takes (signature.py's own, a little inside them); how far apart
  // two of its points are, the longest rest between two, and the line it is written on (social.css .sign-strip::before).
  var LEAST = 40, LINES = 60, POINTS = 3900, LONG = 590000, STEP = 1.6, REST = 1500, FOOT = 122;

  /* ---- The pen: points of [x, y, how wide, when] ---- */
  function size() {
    var d = Math.min(3, window.devicePixelRatio || 1), w = strip.clientWidth, h = strip.clientHeight, g = wide ? Math.min(1, w / wide) : 1;
    if (!w || cv.width === Math.round(w * d)) return;
    // (A phone turned while there is a name on it: all of it stays on the paper, and on its line.)
    if (g < 1) lines.forEach(function (l) { l.forEach(function (p) { p[0] *= g; p[1] = FOOT + (p[1] - FOOT) * g; p[2] *= g; }); });
    wide = w; k = d; cv.width = Math.round(w * d); cv.height = Math.round(h * d);
    lines.forEach(function (l) { paint(l, 1); });
  }
  function paint(l, from) {
    c.setTransform(k, 0, 0, k, 0, 0); c.lineCap = c.lineJoin = 'round'; c.strokeStyle = c.fillStyle = colour;
    if (l.length === 1) { c.beginPath(); c.arc(l[0][0], l[0][1], l[0][2] / 2, 0, 7); c.fill(); }
    for (var i = Math.max(1, from); i < l.length; i++) {      // (through the middles of its points, so a corner of them is a curve)
      var z = l[i - 2] || l[i - 1], a = l[i - 1], b = l[i];
      c.lineWidth = (a[2] + b[2]) / 2; c.beginPath(); c.moveTo(i > 1 ? (z[0] + a[0]) / 2 : a[0], i > 1 ? (z[1] + a[1]) / 2 : a[1]);
      c.quadraticCurveTo(a[0], a[1], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
      if (i === l.length - 1) c.lineTo(b[0], b[1]);
      c.stroke();
    }
  }
  function count() { return lines.reduce(function (n, l) { return n + l.length; }, 0); }
  function ink() { return lines.reduce(function (n, l) { for (var i = 1; i < l.length; i++) n += Math.hypot(l[i][0] - l[i - 1][0], l[i][1] - l[i - 1][1]); return n; }, 0); }
  // Its own clock: how long since the first touch, a long rest between two lines counted as a short one.
  var clock = 0, stamp = 0;
  function when(e) { clock = Math.min(LONG, clock + (stamp ? Math.max(0, Math.min(REST, e.timeStamp - stamp)) : 0)); stamp = e.timeStamp; return Math.round(clock); }
  function add(x, y, t, press) {
    var last = cur[cur.length - 1], far, w;
    if (!last) { cur.push([x, y, press ? 1.6 + 7 * press : 5, t]); return paint(cur, 1); }
    far = Math.hypot(x - last[0], y - last[1]);
    if (far < STEP) return;
    w = press ? 1.6 + 7 * press : 2.6 + 4.6 * Math.exp(-far / Math.max(1, t - last[3]) * 1.5);
    cur.push([last[0] + (x - last[0]) * 0.8, last[1] + (y - last[1]) * 0.8, last[2] + (w - last[2]) * 0.22, t]);
    paint(cur, cur.length - 1);
  }
  // THE PAPER HAS EDGES: a line that runs off one ends there, and one that comes back begins there. (Kept as far as the finger went, a flourish was more than
  // a name may be, and the whole of it was refused.)
  var off = null;
  function to(e, r) {
    var x = e.clientX - r.left, y = e.clientY - r.top, W = strip.clientWidth, H = strip.clientHeight, a = Math.max(0, Math.min(W, x)), b = Math.max(0, Math.min(H, y)), on = a === x && b === y, t = when(e), press = e.pointerType === 'pen' && e.pressure > 0 ? e.pressure : 0;
    if (on && !cur && lines.length < LINES) { cur = []; lines.push(cur); if (off) add(off[0], off[1], t, press); }
    if (cur && count() < POINTS) add(a, b, t, press);
    if (!on) cur = null;
    off = on ? null : [a, b];
  }

  /* ONE FINGER AT A TIME, AND ONE WHOSE LIFT NEVER CAME IS GONE: off the glass's edge an iPhone may not say it was lifted, and the pen would wait for it for
     ever (the owner's, in the Pad: skribl/static/lib/lostlift.js). Every touch names every finger there is, so one that is not among them has gone; and so
     has one whose number a new finger has been given. */
  var id = null, touch = null, fresh = false, refused = null;
  function down(e) {
    if (sending || e.button > 0 || e.target.closest('button')) return;
    e.preventDefault();
    if (id !== null) { refused = e; return; }
    size(); refused = null; fresh = true; touch = null;
    id = e.pointerId; cur = off = null; here.classList.add('is-gone');
    try { strip.setPointerCapture(id); } catch (x) { /* (one already up) */ }
    to(e, strip.getBoundingClientRect());
  }
  function lifted() { id = cur = off = touch = null; ready(); }
  function gone(e) {
    function ours(t) { return t.identifier === touch; }
    return id !== null && touch !== null && (![].some.call(e.touches, ours) || e.type === 'touchstart' && [].some.call(e.changedTouches, ours));
  }
  strip.addEventListener('pointerdown', down);
  strip.addEventListener('pointermove', function (e) {
    if (e.pointerId !== id) return;
    var all = e.getCoalescedEvents ? e.getCoalescedEvents() : [], r = strip.getBoundingClientRect();
    (all.length ? all : [e]).forEach(function (p) { to(p, r); });
  });
  function up(e) { if (e.pointerId === id) lifted(); }
  strip.addEventListener('pointerup', up); strip.addEventListener('pointercancel', up);
  // (And the touch is the pen's own, as the Pad's canvas has it (editor_draw.js): an iPhone zooms the page under one that is not, and Chrome takes a name that
  // ends with a flourish for a flick, and the next tap for a hand that stops the page: "Use this one", pressed at once, did nothing.)
  strip.addEventListener('touchstart', function (e) {
    if (e.target.closest('button')) return;
    if (e.cancelable) e.preventDefault();
    if (gone(e)) { lifted(); if (refused) down(refused); }
    if (fresh) { touch = e.changedTouches[0].identifier; fresh = false; }
  }, { passive: false });
  ['touchend', 'touchcancel'].forEach(function (k) { window.addEventListener(k, function (e) { if (gone(e)) lifted(); }, { capture: true, passive: true }); });

  // What can be done with what is there.
  function ready() { here.classList.toggle('is-gone', !!lines.length); over.hidden = !lines.length; keep.disabled = ink() < LEAST; }
  function clear() {
    lines = []; id = cur = off = touch = refused = null; clock = stamp = 0;
    c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, cv.width, cv.height);
    fail.hidden = true; ready();
  }
  over.addEventListener('click', function () { if (!sending) clear(); });

  /* ---- What is sent of it (signature.py check says what each number is) ---- */
  function packed() {
    return { wide: wide, lines: lines.map(function (l) {
      var at = [0, 0, 0, 0], out = [];
      l.forEach(function (p) { [p[0] * 10, p[1] * 10, p[2] * 10, p[3]].forEach(function (v, i) { v = Math.round(v); out.push(v - at[i]); at[i] = v; }); });
      return out;
    }) };
  }
  function send(body) {
    return fetch(wrap.getAttribute('data-to'), { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': meta ? meta.getAttribute('content') : '' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().then(function (j) { return j && j.ok ? j : Promise.reject(r.status === 429 ? 'limited' : r.status === 403 ? 'stale' : 'network'); }, function () { return Promise.reject('network'); }); }, function () { return Promise.reject('network'); });
  }

  /* ---- Its picture ---- */
  function svg(m) {
    var e = doc.createElementNS(NS, 'svg');
    e.setAttribute('class', 'sign-svg'); e.setAttribute('viewBox', m.box); e.setAttribute('aria-hidden', 'true'); e.style.setProperty('--w', m.wide); e.style.setProperty('--h', m.high);
    m.d.forEach(function (p) { var n = doc.createElementNS(NS, 'path'); n.setAttribute('d', p[0]); n.setAttribute('stroke-width', p[1]); e.appendChild(n); });
    return e;
  }
  // It writes itself, a line after another.
  function writes(e, ms) {
    var all = [].slice.call(e.querySelectorAll('path')), far = all.map(function (p) { return p.getTotalLength(); }), sum = far.reduce(function (a, b) { return a + b; }, 0) || 1, t = 0;
    if (still.matches || !e.animate) return;
    all.forEach(function (p, i) { var d = ms * far[i] / sum, l = far[i] + 1; p.style.strokeDasharray = l + ' ' + (l + 20); p.animate([{ strokeDashoffset: l + 8 }, { strokeDashoffset: 0 }], { duration: Math.max(1, d), delay: t, fill: 'backwards' }).onfinish = function () { p.style.strokeDasharray = ''; }; t += d; });
  }

  /* ---- The sheet ---- */
  var sheet = window.SocialSheet(wrap, { ownTouch: '[data-sign-strip]', first: function () { return q('.sign-title'); }, onOpen: function () { requestAnimationFrame(size); }, onSettled: settled });
  // It has gone: kept, or not now, and the strip is clean again. (Put away by a slip, the name on it is there still when it comes up again.)
  function settled() {
    var f = answer, j = said;
    if (sending || !f) return;
    answer = null;
    if (j || no) clear();
    f(j);
  }
  function ask(why, by) {
    each(wrap.querySelectorAll('[data-' + why + ']'), function (e) { e.textContent = e.getAttribute('data-' + why); });
    said = null; no = false; fail.hidden = true; ready();
    return new Promise(function (ok) { answer = ok; sheet.open(by); });
  }
  keep.addEventListener('click', function () {
    if (keep.disabled || sending) return;
    var from = strip.getBoundingClientRect();
    sending = true; keep.setAttribute('aria-busy', 'true'); fail.hidden = true;
    // (Put away while it was on its way: what comes back is still said, and what did not go brings the strip up again, the name on it.)
    function came() { sending = false; keep.removeAttribute('aria-busy'); }
    send({ name: packed() }).then(function (j) { came(); said = j; said.from = from; if (sheet.isOpen()) sheet.close(); else settled(); },
      function (why) { came(); fail.textContent = fail.getAttribute('data-' + why); fail.hidden = false; sheet.open(); });
  });
  not.addEventListener('click', function () { if (!sending) { no = true; sheet.close(); } });
  window.addEventListener('resize', function () { if (sheet.isOpen()) size(); });

  /* ---- Edit profile: the name as it is now, and signing it ---- */
  var panel = doc.querySelector('[data-sign-panel]');
  if (panel) {
    var now = panel.querySelector('[data-sign-now]'), open = panel.querySelector('[data-sign-open]'), sub = panel.querySelector('[data-sign-sub]'), told = panel.querySelector('[data-sign-said]'), saying = told.querySelector('[data-sign-saying]'), back = told.querySelector('[data-sign-back]'), was = null;
    var show = function (j, ms, key) {
      var way = j.own ? 'data-own' : 'data-none';
      now.textContent = ''; now.appendChild(svg(j.name)); writes(now.firstChild, ms);
      sub.textContent = sub.getAttribute(way); open.textContent = open.getAttribute(way); open.classList.toggle('btn-primary', !j.own); wrap.setAttribute('data-own', String(!!j.own));
      saying.textContent = saying.getAttribute('data-' + key); told.hidden = false;
    };
    open.addEventListener('click', function () {
      ask(wrap.getAttribute('data-own') === 'true' ? 'again' : 'new', open).then(function (j) {
        if (!j) return;
        was = { name: j.was };
        show(j, 1100, 'new'); back.hidden = false;
      });
    });
    // (Whatever there was: the one they had signed, or none, and it is in Skribl's hand again.)
    back.addEventListener('click', function () {
      if (!was || sending) return;
      sending = true;
      send(was).then(function (j) { was = null; show(j, 700, 'back'); back.hidden = true; }, function () { saying.textContent = saying.getAttribute('data-fail'); }).then(function () { sending = false; });
    });
  }

  /* ---- The first time: from the strip to its corner, as one thing ---- */
  function first(otherwise) {
    try { window.history.replaceState(window.history.state, '', window.location.pathname + window.location.search); } catch (e) { /* (then it is asked again on a reload, and no more) */ }
    var name = doc.querySelector('.post-page [data-skribl-name]'), waits = 30;
    (function raise() {      // (once the name it has is there to be signed over, or after a while all the same)
      if (name && name.hidden && waits--) setTimeout(raise, 100); else ask('first').then(done);
    })();
    function done(j) {
      // (With a name on the strip it was put away by a slip, and that is no answer: the next drawing of theirs with words asks again.)
      if (!j) { if (no || !lines.length) send({ later: true }).catch(function () {}); return otherwise(); }
      if (!name) return;
      name.dispatchEvent(new CustomEvent('skribl:name', { detail: j.name }));
      var to = name.querySelector('svg').getBoundingClientRect(), f = svg(j.name), s = f.style, g = to.width / j.name.wide;
      if (still.matches || !f.animate || !to.width) return;
      s.cssText += ';position:fixed;left:0;top:0;z-index:80;width:' + j.name.wide + 'px;height:' + j.name.high + 'px;color:' + colour + ';transform-origin:0 0;pointer-events:none';
      doc.body.appendChild(f); name.style.visibility = 'hidden';
      f.animate([{ transform: 'translate(' + (j.from.left + (j.from.width - j.name.wide * 1.1) / 2) + 'px,' + (j.from.top + 24) + 'px) scale(1.1)' }, { transform: 'translate(' + to.left + 'px,' + to.top + 'px) scale(' + g + ')' }], { duration: 820, easing: 'cubic-bezier(.45, .05, .2, 1)', fill: 'forwards' })
        .onfinish = function () { name.style.visibility = ''; f.remove(); };
    }
  }

  window.SocialSign = { ask: ask, first: first };
})();
