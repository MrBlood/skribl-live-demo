/* SIGNING YOUR NAME (_sign.html; the signature, the owner's pick, Dec 28): a strip of paper, a finger, and the name as it was written.
 *
 * A REAL STROKE, KEPT AS IT WAS MADE: a brush pen's, thick where the hand is slow and a hair where it is quick (a pen that says how hard it is pressed is
 * asked instead). Nothing of it is straightened or closed up. The stroke under it is the pen's own, the same under every name, so a name on a drawing
 * always looks like something to touch.
 *
 *   SocialSign.ask(why) -> Promise     raises the strip, `why` 'first', 'new' or 'again'; the name signed, or null for not now
 *   SocialSign.mark(lines) -> { d, box, wide, high }     what a page draws of one (signature.py mark, the same)
 *   SocialSign.wear(m)                 puts it on every drawing of yours on the page (Skribl's lib/twosides.js hears skribl:name)
 */
(function () {
  'use strict';
  var doc = document, wrap = doc.getElementById('signSheet');
  if (!wrap || !window.SocialSheet) return;
  function q(s) { return wrap.querySelector(s); }
  var strip = q('[data-sign-strip]'), cv = strip.querySelector('canvas'), here = q('[data-sign-here]'), over = q('[data-sign-over]'), keep = q('[data-sign-keep]'), not = q('[data-sign-not]');
  var c = cv.getContext('2d'), lines = [], cur = null, answer = null, said = null, k = 1, INK = '#5d3ce0';
  var UNDER = [[0.0, 31.5, 4.4], [1.3, 31.1, 4.7], [2.3, 31.1, 5.2], [3.5, 31.0, 5.5], [5.1, 31, 5.6], [8.4, 30.9, 5.9], [16.5, 30.7, 6.3], [35.1, 30.1, 6.7], [57.8, 29.5, 7.1], [80.7, 28.9, 7.5], [103.2, 28.1, 7.7], [124.8, 27.3, 7.8], [145.2, 26.2, 8.0], [164.6, 25.1, 8.2], [183.2, 23.7, 8.7], [199.4, 22.4, 9.2], [213.2, 20.9, 9.7], [223.4, 19.6, 10.1], [228.8, 18.6, 10.4], [232.2, 17.9, 10.4], [234.6, 17.1, 10.4], [236.6, 16.5, 10.6], [238.3, 15.9, 10.7], [239.9, 15.4, 10.8], [241.9, 14.6, 10.8]], still = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };

  /* ---- The pen ---- */
  function size() {
    var r = strip.getBoundingClientRect(), d = Math.min(3, window.devicePixelRatio || 1), w = strip.clientWidth, h = strip.clientHeight;
    if (!w || cv.width === Math.round(w * d)) return;
    k = d; cv.width = Math.round(w * d); cv.height = Math.round(h * d);
    lines.forEach(function (l) { paint(l, 1); });
  }
  function paint(l, from) {
    c.setTransform(k, 0, 0, k, 0, 0); c.lineCap = c.lineJoin = 'round'; c.strokeStyle = INK;
    for (var i = Math.max(1, from); i < l.length; i++) {
      var a = l[i - 1], b = l[i], z = l[i - 2] || a, x0 = (z[0] + a[0]) / 2, y0 = (z[1] + a[1]) / 2;
      c.lineWidth = (a[2] + b[2]) / 2; c.beginPath(); c.moveTo(i > 1 ? x0 : a[0], i > 1 ? y0 : a[1]); c.quadraticCurveTo(a[0], a[1], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
      if (i === l.length - 1) c.lineTo(b[0], b[1]);
      c.stroke();
    }
    if (l.length === 1) { c.fillStyle = INK; c.beginPath(); c.arc(l[0][0], l[0][1], l[0][2] / 2, 0, 7); c.fill(); }
  }
  function add(e) {
    var r = strip.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, last = cur[cur.length - 1], t = e.timeStamp;
    if (!last) { cur.push([x, y, e.pointerType === 'pen' ? 1.6 + 7 * e.pressure : 5, t]); paint(cur, 1); return; }
    var d = Math.hypot(x - last[0], y - last[1]);
    if (d < 1.6) return;
    var v = d / Math.max(1, t - last[3]), w = e.pointerType === 'pen' ? 1.6 + 7 * e.pressure : 2.6 + 4.6 * Math.exp(-v * 1.5);
    cur.push([last[0] + (x - last[0]) * 0.8, last[1] + (y - last[1]) * 0.8, last[2] + (w - last[2]) * 0.22, t]);
    paint(cur, cur.length - 1);
  }
  var id = null;
  strip.addEventListener('pointerdown', function (e) {
    if (id !== null || e.target.closest('button') || e.button > 0) return;
    e.preventDefault(); size();
    id = e.pointerId; cur = []; lines.push(cur); here.classList.add('is-gone');
    try { strip.setPointerCapture(id); } catch (x) { /* (one already up) */ }
    add(e);
  });
  strip.addEventListener('pointermove', function (e) {
    if (e.pointerId !== id) return;
    var all = e.getCoalescedEvents ? e.getCoalescedEvents() : [];
    (all.length ? all : [e]).forEach(add);
  });
  function lift(e) {
    if (e.pointerId !== id) return;
    id = null; cur = null;
    var ready = long(lines) > 40;
    keep.disabled = !ready; over.hidden = !lines.length;
  }
  strip.addEventListener('pointerup', lift); strip.addEventListener('pointercancel', lift);
  function long(l) { return l.reduce(function (t, r) { for (var i = 1; i < r.length; i++) t += Math.hypot(r[i][0] - r[i - 1][0], r[i][1] - r[i - 1][1]); return t; }, 0); }
  function clear() { lines = []; cur = null; id = null; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, cv.width, cv.height); here.classList.remove('is-gone'); over.hidden = true; keep.disabled = true; }
  over.addEventListener('click', clear);

  /* ---- What a page draws of it: signature.py mark(), the same ---- */
  function fewer(r, off) {
    if (r.length < 3) return r;
    var a = r[0], b = r[r.length - 1], dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1, far = -1, at = 0, wide = 0, i, f;
    for (i = 1; i < r.length - 1; i++) { f = d > 1 ? Math.abs((r[i][0] - a[0]) * dy - (r[i][1] - a[1]) * dx) / d : Math.hypot(r[i][0] - a[0], r[i][1] - a[1]); if (f > far) { far = f; at = i; } wide = Math.max(wide, Math.abs(r[i][2] - (a[2] + b[2]) / 2)); }
    if (far <= off && wide <= 1.1) return [a, b];
    if (far <= off) at = r.length >> 1;
    return fewer(r.slice(0, at + 1), off).slice(0, -1).concat(fewer(r.slice(at), off));
  }
  function mark(from) {
    var all = [].concat.apply([], from), x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    all.forEach(function (p) { x0 = Math.min(x0, p[0] - p[2] / 2); x1 = Math.max(x1, p[0] + p[2] / 2); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); });
    var h = Math.max(20, y1 - y0), w = Math.max(20, x1 - x0), s = Math.min(1.9, 96 / h, 330 / w), pen = Math.max(1, Math.min(1.7, 6.8 / (4.6 * s)));
    // (Its own foot is the baseline, but for a tail: the stroke goes under what most of it stands on.)
    var ys = all.map(function (p) { return p[1]; }).sort(function (a, b) { return a - b; }), foot = ys[Math.floor(ys.length * 0.93)], low = (y1 - foot) * s;
    var out = from.map(function (r) { return r.map(function (p) { return [(p[0] - x0) * s, (p[1] - foot) * s, p[2] * s * pen]; }); }), wide = w * s, drop = Math.max(0, Math.min(20, low - 12));
    out.push((UNDER).map(function (u, i, a) { return [u[0] * wide / a[a.length - 1][0], u[1] - 7 + drop, u[2]]; }));
    var X0 = 1e9, Y0 = 1e9, X1 = -1e9, Y1 = -1e9;
    out.forEach(function (r) { r.forEach(function (p) { X0 = Math.min(X0, p[0] - p[2] / 2); X1 = Math.max(X1, p[0] + p[2] / 2); Y0 = Math.min(Y0, p[1] - p[2] / 2); Y1 = Math.max(Y1, p[1] + p[2] / 2); }); });
    X0 -= 1; Y0 -= 1;
    var d = [], n = 0;
    out.forEach(function (r, ri) {
      if (ri === out.length - 1) n = d.length;
      r = fewer(r.map(function (p) { return [p[0] - X0, p[1] - Y0, p[2]]; }), 0.5);
      if (r.length === 1) r = [r[0], [r[0][0] + 0.1, r[0][1], r[0][2]]];
      var run = [r[0]], was = r[0][2], i, a, b, v;
      function done() { d.push([path(run), +was.toFixed(1)]); }
      for (i = 1; i < r.length; i++) { a = r[i - 1]; b = r[i]; v = (a[2] + b[2]) / 2; if (Math.abs(v - was) > 0.9 && run.length > 1) { done(); run = [a]; was = v; } else if (run.length === 1) was = v; run.push(b); }
      done();
    });
    return { d: d, box: '0 0 ' + (X1 + 1 - X0).toFixed(1) + ' ' + (Y1 + 1 - Y0).toFixed(1), wide: +(X1 + 1 - X0).toFixed(1), high: +(Y1 + 1 - Y0).toFixed(1), own: true, under: d.length - n, scale: 1 / s, at: [x0 + X0 / s, foot + Y0 / s] };
  }
  function path(r) { return 'M' + r.map(function (p) { return p[0].toFixed(1) + ' ' + p[1].toFixed(1); }).join('L'); }
  function svg(m) {
    var NS = 'http://www.w3.org/2000/svg', e = doc.createElementNS(NS, 'svg');
    e.setAttribute('class', 'sign-svg'); e.setAttribute('viewBox', m.box); e.setAttribute('aria-hidden', 'true'); e.style.setProperty('--w', m.wide); e.style.setProperty('--h', m.high);
    m.d.forEach(function (p) { var n = doc.createElementNS(NS, 'path'); n.setAttribute('d', p[0]); n.setAttribute('stroke-width', p[1]); e.appendChild(n); });
    return e;
  }
  // It writes itself, as it was written.
  function writes(e, ms) {
    var all = [].slice.call(e.querySelectorAll('path')), L = all.map(function (p) { return p.getTotalLength(); }), sum = L.reduce(function (a, b) { return a + b; }, 0) || 1, t = 0;
    if (still.matches || !e.animate) return;
    all.forEach(function (p, i) { var d = Math.max(16, ms * L[i] / sum), l = L[i] + 1; p.style.strokeDasharray = l + ' ' + (l + 20); p.animate([{ strokeDashoffset: l + 8 }, { strokeDashoffset: 0 }], { duration: d, delay: t, fill: 'backwards' }).onfinish = function () { p.style.strokeDasharray = ''; }; t += d; });
  }
  function wear(m) { [].forEach.call(doc.querySelectorAll('.skribl-name[data-mine]'), function (e) { e.dispatchEvent(new CustomEvent('skribl:name', { detail: m })); }); }

  /* ---- The sheet ---- */
  var sheet = window.SocialSheet(wrap, { ownTouch: '[data-sign-strip]', onOpen: function () { requestAnimationFrame(size); }, onSettled: function () { var f = answer; answer = null; if (f) f(said); } });
  function ask(why) {
    [].forEach.call(wrap.querySelectorAll('[data-' + why + ']'), function (e) { e.textContent = e.getAttribute('data-' + why); });
    clear(); said = null;
    return new Promise(function (ok) { answer = ok; sheet.open(); });
  }
  keep.addEventListener('click', function () { if (keep.disabled) return; said = mark(lines); said.from = strip.getBoundingClientRect(); sheet.close(); });
  not.addEventListener('click', function () { sheet.close(); });

  /* ---- Settings: the name as it is now, and signing it ---- */
  var panel = doc.querySelector('[data-sign-panel]'), shows = null;
  if (panel) {
    var now = panel.querySelector('[data-sign-now]'), open = panel.querySelector('[data-sign-open]'), told = panel.querySelector('[data-sign-said]'), old = null, sub = panel.querySelector('[data-sign-own]');
    function show(m, ms) { now.textContent = ''; now.appendChild(svg(m)); if (ms) writes(now.firstChild, ms); sub.textContent = sub.getAttribute(m.own ? 'data-sign-own' : 'data-sign-none'); open.textContent = open.getAttribute(m.own ? 'data-own' : 'data-none'); open.classList.toggle('btn-primary', !m.own); wrap.setAttribute('data-own', String(!!m.own)); }
    shows = show;
    open.addEventListener('click', function () {
      ask(wrap.getAttribute('data-own') === 'true' ? 'again' : 'new').then(function (m) {
        if (!m) return;
        old = now.firstElementChild.cloneNode(true); old._own = wrap.getAttribute('data-own') === 'true';
        show(m, 1100); kept(m);
        told.hidden = false; told.querySelector('[data-sign-saying]').textContent = 'That’s on all of them now.';
        told.querySelector('[data-sign-back]').hidden = false;
      });
    });
    panel.querySelector('[data-sign-back]').addEventListener('click', function () {
      if (!old) return;
      var m = { own: old._own, box: old.getAttribute('viewBox'), wide: +old.style.getPropertyValue('--w'), high: +old.style.getPropertyValue('--h'), d: [].map.call(old.querySelectorAll('path'), function (p) { return [p.getAttribute('d'), +p.getAttribute('stroke-width')]; }) };
      show(m, 700); kept(m); old = null;
      told.querySelector('[data-sign-saying]').textContent = 'The old one’s back.'; this.hidden = true;
    });
  }
  function kept(m) { wear(m); doc.dispatchEvent(new CustomEvent('social:signed', { detail: m })); }

  window.SocialSign = { ask: ask, mark: mark, wear: wear, svg: svg, writes: writes, show: shows };
})();
