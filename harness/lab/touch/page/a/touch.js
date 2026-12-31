/* A DRAWING THAT DOES SOMETHING WHILE IT IS TOUCHED, tried on a post as it stands. D: { w, h, ground, base, touch (each a list of lines, a line [colour, x, y, size, ...]),
   goes: [[which of its own lines run back as this one comes], ...], T: how long all of it takes }. By itself, once, it does the first line of it and no more: that
   there is something is said, and not what. how: 'goes', the pen goes on; 'turns', it is the other drawing at once. */
window.TouchOn = function (box, D, o) {
  var c = document.createElement('canvas'), x = c.getContext('2d'), under = document.createElement('canvas'), done = document.createElement('canvas'), on = false, p = 0, last = 0, raf = 0, k = 1, hide = {}, W, peek = 0, stay = 0, had = 0;
  c.className = 'touches'; c.setAttribute('aria-hidden', 'true'); c.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;max-width:none;max-height:none;z-index:' + (o.z || 20) + ';pointer-events:none;opacity:0;border-radius:inherit'; box.appendChild(c);
  (D.goes || []).forEach(function (g) { g.forEach(function (i) { hide[i] = 1; }); });
  function lines(all) { return all.map(function (l) { var n = (l.length - 1) / 3, q = { col: l[0], n: n, x: [], y: [], s: [], far: [0] }, i; for (i = 0; i < n; i++) { q.x.push(l[1 + i * 3]); q.y.push(l[2 + i * 3]); q.s.push(l[3 + i * 3]); if (i) q.far.push(q.far[i - 1] + Math.hypot(q.x[i] - q.x[i - 1], q.y[i] - q.y[i - 1])); } q.long = q.far[n - 1] || 1; return q; }); }
  var base = lines(D.base), touch = lines(D.touch), T = D.T, sum = 0, t = 0;
  // Each line is given as long as a hand gives it: more for a long one, but not as much more; and a breath between two.
  touch.forEach(function (q) { q.w = Math.pow(q.long + 26, 0.72); sum += q.w; }); touch.forEach(function (q) { q.a = t; t += q.w / sum * T; q.b = t - Math.min(34, 0.14 * q.w / sum * T); });
  // One line, as far as `f` of it.
  function ink(g, q, f) {
    if (f <= 0) return; var to = q.long * Math.min(1, f), i; g.strokeStyle = g.fillStyle = q.col; g.lineCap = g.lineJoin = 'round';
    g.beginPath(); g.arc(q.x[0], q.y[0], q.s[0] / 2, 0, 7); g.fill();
    for (i = 1; i < q.n; i++) { var a = q.far[i - 1], b = q.far[i], r = b > to ? (to - a) / ((b - a) || 1) : 1; if (r <= 0) break; g.lineWidth = q.s[i]; g.beginPath(); g.moveTo(q.x[i - 1], q.y[i - 1]); g.lineTo(q.x[i - 1] + (q.x[i] - q.x[i - 1]) * r + 0.01, q.y[i - 1] + (q.y[i] - q.y[i - 1]) * r); g.stroke(); if (r < 1) break; }
  }
  function size() {
    var dpr = Math.min(3, window.devicePixelRatio || 1), w = Math.round(box.clientWidth * dpr); if (!w || w === c.width) return; W = w; k = w / D.w;
    [c, under, done].forEach(function (e) { e.width = w; e.height = Math.round(w * D.h / D.w); }); had = 0;
    var g = under.getContext('2d'); g.fillStyle = D.ground; g.fillRect(0, 0, w, under.height); g.setTransform(k, 0, 0, k, 0, 0); base.forEach(function (q, i) { if (!hide[i]) ink(g, q, 1); });
  }
  function smooth(v) { v = v < 0 ? 0 : v > 1 ? 1 : v; return v * v * (3 - 2 * v); }
  function paint() {
    size(); x.setTransform(1, 0, 0, 1, 0, 0); x.drawImage(under, 0, 0); x.setTransform(k, 0, 0, k, 0, 0);
    if (o.how() === 'turns') { c.style.opacity = smooth(p / 120).toFixed(3); touch.forEach(function (q) { ink(x, q, 1); }); return; }
    c.style.opacity = Math.min(1, p / 90).toFixed(3);
    touch.forEach(function (q, i) { ((D.goes || [])[i] || []).forEach(function (j) { ink(x, base[j], 1 - smooth((p - q.a) / Math.max(150, 0.6 * (q.b - q.a)))); }); });
    // (What is whole is kept, and only the line that is on its way is drawn anew.)
    var n = 0, g = done.getContext('2d'); while (n < touch.length && touch[n].b <= p) n++;
    if (n < had) { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, done.width, done.height); had = 0; }
    g.setTransform(k, 0, 0, k, 0, 0); for (; had < n; had++) ink(g, touch[had], 1);
    x.setTransform(1, 0, 0, 1, 0, 0); x.drawImage(done, 0, 0); x.setTransform(k, 0, 0, k, 0, 0);
    if (n < touch.length) { var q = touch[n], f = (p - q.a) / (q.b - q.a); if (f > 0) ink(x, q, f < 1 ? 1 - Math.pow(1 - f, 1.35) : 1); }
  }
  function go(now) {
    var d = last ? Math.min(48, now - last) : 16, end = o.how() === 'turns' ? 120 : T; last = now;
    if (peek && p >= peek) { stay -= d; if (stay <= 0) { on = false; peek = 0; } }
    p = on ? Math.min(peek || end, p + d) : Math.max(0, Math.min(end, p) - d * (o.how() === 'turns' ? 1 : 2.6)); paint();
    if (o.at) o.at(p / end, on);
    if (on ? p < end || peek : p > 0) raf = requestAnimationFrame(go); else { raf = 0; last = 0; if (!on) c.style.opacity = 0; }
  }
  function set(v) { on = v; if (!raf) { last = 0; raf = requestAnimationFrame(go); } }
  // By a finger, or a mouse, kept on it; a tap is still the player's.
  var down = null, held = false, late = 0;
  function let_() { clearTimeout(late); down = null; if (held) { held = false; set(false); if (o.held) o.held(false); } }
  box.addEventListener('pointerdown', function (e) {
    if (!o.ready() || e.button > 0 || (e.target.closest && e.target.closest('button, a'))) return;
    e.stopPropagation(); down = { x: e.clientX, y: e.clientY, id: e.pointerId }; peek = 0;
    late = setTimeout(function () { held = true; swallow = true; set(true); if (o.held) o.held(true); }, o.wait == null ? 150 : o.wait);
  }, true);
  window.addEventListener('pointermove', function (e) { if (down && e.pointerId === down.id && !held && Math.hypot(e.clientX - down.x, e.clientY - down.y) > 12) let_(); }, true);
  ['pointerup', 'pointercancel'].forEach(function (n) { window.addEventListener(n, function (e) { if (down && e.pointerId === down.id) let_(); }, true); });
  var swallow = false; box.addEventListener('click', function (e) { if (swallow) { swallow = false; e.stopPropagation(); e.preventDefault(); } }, true);
  box.addEventListener('contextmenu', function (e) { e.preventDefault(); });
  return { peek: function () { if (on || p) return; if (o.how() === 'turns') setTimeout(function () { if (!held) set(false); }, 700); else { peek = Math.min(700, touch[0].b); stay = 420; } set(true); }, hold: function () { peek = 0; set(true); }, let: function () { set(false); }, p: function () { return p; }, long: T };
};
