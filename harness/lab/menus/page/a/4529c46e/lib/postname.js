
(function (global) {
'use strict';
var doc = global.document;
function on(o) {
var frame = o.frame, img = o.img, name = o.name, field = o.field, box = doc.createElement('div'), W = global.SkriblBloobWatch, up = 0, want = 0, going = false, again = false, B = null, page = null, is = '', tiles = field ? [].slice.call(field.querySelectorAll('[data-comes]')) : [];
box.className = 'post-words'; box.hidden = true; frame.appendChild(box);
frame.parentNode.insertBefore(name, frame);
frame.classList.add('is-signed');
var me = {
state: function () { return { state: 'idle', kind: 'flip', elapsedMs: 0, totalMs: 1 }; },
now: function () {
page = page || o.page();
var s = page.canvasSize || {}, f = (page.frames || [])[0] || {};
return { size: s.cssWidth ? [s.cssWidth, s.cssHeight] : null, strokes: f.strokes || [], upto: 1 / 0, picture: img.naturalWidth ? { of: img, x: 0, y: 0, w: img.naturalWidth, h: img.naturalHeight } : null };
}
};
function sizeNow() {
var f = frame.getBoundingClientRect(), w = frame.offsetWidth, k = w ? f.width / w : 1, by = name.offsetParent, r = by ? by.getBoundingClientRect() : f;
if (Math.abs(k - 1) < 0.006) return f;
return { left: r.left + (f.left - r.left) / k, top: r.top + (f.top - r.top) / k, width: f.width / k, height: f.height / k };
}
var N = global.SkriblSignedName.on({ el: frame, box: sizeNow, me: me, name: name, side: function () { return up; }, busy: function () { return going; }, words: function () { return B; } });
function lay() {
var K = o.keep(), d = K.kept(), of = JSON.stringify([d.text, d.look, K.comes()]);
return K.ready().then(function () { return N.comes({ comes: K.comes() }); }).then(function () {
if (B && B.of === of) return B;
var as = K.written(), L = as && W ? W.lay(as, 0.11) : null, hue = N.laid(L), paper = N.dress();
if (B && B.on) B.on.off();
box.hidden = false; box.textContent = ''; box.style.background = 'rgb(' + (hue ? global.SkriblWays[K.comes()].over(1) : paper).join() + ')';
B = { of: of, box: box, laid: L, as: as, text: d.text, player: { state: me.state }, on: W ? W.on(box, { text: d.text, as: as }, { ink: global.SkriblPaperTabs && global.SkriblPaperTabs.ink(paper), wears: hue }) : null };
B.view = box.querySelector('.bw-view');
if (!W) { box.textContent = d.text; }
box.hidden = !up;
return B;
});
}
function turn(k) {
want = k;
if (N.flying()) return N.turn(k, landed);
if (going || up === k) return;
going = true;
var slow = global.setTimeout(function () { name.setAttribute('aria-busy', 'true'); }, 200);
(k ? lay() : Promise.resolve()).then(function () {
global.clearTimeout(slow); name.removeAttribute('aria-busy');
if (want !== k || !frame.isConnected) { going = false; return next(); }
box.hidden = false;
if (k && B.view) B.view.scrollTop = 0;
N.turn(k, landed);
});
}
function landed(k) { going = false; up = k; N.say(k); box.hidden = !k; next(); }
function next() { if (want !== up) turn(want); else if (!up && again) { again = false; if (!name.hidden) turn(1); } }
function reset() { want = 0; page = null; again = false; if (going) return; up = 0; box.hidden = true; N.say(0); N.reset(); }
var answered = -1e9;
name.addEventListener('click', function (e) { if (!e.detail || e.timeStamp - answered > 700) turn(want ? 0 : 1); });
var hold = null, slid = false, SLOP = 5;
function put(at) { if (at) name.setAttribute('data-place', at.join(' ')); else name.removeAttribute('data-place'); N.place(); }
function at(e) { var R = N.free(), f = frame.getBoundingClientRect(); return [[e.clientX - hold.dx - f.left, R[0], R[2]], [e.clientY - hold.dy - f.top, R[1], R[3]]].map(function (q) { return q[2] ? Math.round(Math.max(0, Math.min(1, (q[0] - q[1]) / q[2])) * 1e4) / 1e4 : 1; }); }
name.addEventListener('pointerdown', function (e) {
if (e.button > 0 || hold || N.flying()) return;
var r = name.getBoundingClientRect();
slid = false; hold = { id: e.pointerId, x: e.clientX, y: e.clientY, dx: e.clientX - r.left, dy: e.clientY - r.top };
try { name.setPointerCapture(hold.id); } catch (x) {   }
});
name.addEventListener('pointermove', function (e) {
if (!hold || e.pointerId !== hold.id) return;
if (!slid && Math.hypot(e.clientX - hold.x, e.clientY - hold.y) <= SLOP) return;
if (!slid) { slid = true; name.classList.add('is-held'); }
put(hold.at = at(e));
});
function lifted(e) {
if (!hold || e.pointerId !== hold.id) return;
var p = hold.at;
hold = null; slid = false; name.classList.remove('is-held');
if (p) { o.keep().put(p); N.shade(); }
if (e.type === 'pointercancel') return;
answered = e.timeStamp;
if (!p) turn(want ? 0 : 1);
}
name.addEventListener('pointerup', lifted); name.addEventListener('pointercancel', lifted);
name.addEventListener('touchstart', function (e) { e.stopPropagation(); }, { passive: true });
frame.addEventListener('dragstart', function (e) { if (hold) e.preventDefault(); });
name.addEventListener('keydown', function (e) {
var d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key], p;
if (!d || N.flying()) return;
e.preventDefault();
p = (name.getAttribute('data-place') || '1 1').split(' ').map(function (v, i) { return Math.round(Math.max(0, Math.min(1, +v + d[i] * 0.04)) * 1e4) / 1e4; });
put(p); o.keep().put(p); N.shade();
});
var CORNERS = [[1, 1], [0, 1], [1, 0], [0, 0]], WIDE = 220;
function busy(d, w, x0, y0, x1, y1) {
var lights = [], x, y, i, mid, n = 0;
for (y = y0; y < y1; y++) for (x = x0; x < x1; x++) { i = (y * w + x) * 4; lights.push(d[i] * 0.3 + d[i + 1] * 0.59 + d[i + 2] * 0.11); }
mid = lights.slice().sort(function (a, b) { return a - b; })[lights.length >> 1];
lights.forEach(function (l) { if (Math.abs(l - mid) > 26) n++; });
return n / Math.max(1, lights.length);
}
function quietest() {
var f = frame.getBoundingClientRect(), q = me.now(), as = o.keep().written(), w = WIDE, h = Math.round(WIDE * f.height / f.width), c = doc.createElement('canvas'), g, d, L, R = N.free(), W = name.offsetWidth, H = name.offsetHeight, k = w / sizeNow().width, best = 0, all, part = page.wrap, s;
if (!q.picture || !f.width || !h) return null;
c.width = w; c.height = h; g = c.getContext('2d', { willReadFrequently: true });
try {
g.fillStyle = 'rgb(' + N.dress().join() + ')';
if (part && part.paper) g.fillRect(0, 0, w, h); else g.drawImage(q.picture.of, 0, 0, w, h);
if (part && q.size) {
s = w / q.size[0]; g.lineCap = g.lineJoin = 'round';
q.strokes.forEach(function (p, i) {
var from = p.start || !i ? p : q.strokes[i - 1];
g.strokeStyle = p.erase ? g.fillStyle : p.color; g.lineWidth = Math.max(1, p.size * s);
g.beginPath(); g.moveTo(from.x * s, from.y * s); g.lineTo(p.x * s, p.y * s + .01); g.stroke();
});
}
if (as && global.SkriblBloobWatch) {
L = global.SkriblBloobWatch.lay(as, 0.11);
if (L) { g.setTransform(w / L.page[0], 0, 0, w / L.page[0], 0, 0); global.SkriblBloobWatch.paint(g, L, 0, Infinity); }
}
d = g.getImageData(0, 0, w, h).data;
} catch (e) { return null; }
all = CORNERS.map(function (p) { var x = (R[0] + p[0] * R[2]) * k, y = (R[1] + p[1] * R[3]) * k; return busy(d, w, Math.max(0, Math.round(x)), Math.max(0, Math.round(y)), Math.min(w, Math.round(x + W * k)), Math.min(h, Math.round(y + H * k))); });
if (all[0] > 0.012) all.forEach(function (v, i) { if (v < all[best] - 0.01) best = i; });
return best ? CORNERS[best] : null;
}
var sought = false, leant = null;
function stand() {
var K = o.keep(), by = K.place();
put(by || leant);
K.lean(by ? null : leant);
if (by || sought) return;
sought = true;
K.ready().then(function () {
var to;
if (name.hidden || hold || K.place()) return;
to = quietest();
if (String(to) === String(leant)) return tell();
K.lean(leant = to);
name.classList.add('is-going'); put(to); N.shade();
global.setTimeout(function () { name.classList.remove('is-going'); tell(); }, 420);
});
}
var TIP = 'name-slides';
function untell() { if (global.SkriblHints) global.SkriblHints.hide(TIP); }
function tell() {
var last = null, H = global.SkriblHints, sheet = name.closest('.menu-sheet');
function rising() { return !!(sheet && sheet.getAnimations && sheet.getAnimations().some(function (a) { return a.playState !== 'finished'; })); }
if (H) (function look() {
var r = name.getBoundingClientRect(), at = r.left + ' ' + r.top;
if (name.hidden || !r.width || hold || want || N.flying()) return;
if (at !== last || rising()) { last = at; return void global.requestAnimationFrame(look); }
if (!H.show(TIP, 'Slide your name anywhere on it.', { under: name, into: sheet })) return;
doc.addEventListener('pointerdown', untell, { capture: true, once: true });
var f = frame.getBoundingClientRect(), by = (r.left + r.width / 2 > f.left + f.width / 2 ? -22 : 22) + 'px ' + (r.top + r.height / 2 > f.top + f.height / 2 ? -7 : 7) + 'px';
if (name.animate && !global.matchMedia('(prefers-reduced-motion: reduce)').matches) name.animate({ translate: ['0 0', by, by, '0 0'], offset: [0, .4, .55, 1] }, { duration: 1100, delay: 350, easing: 'ease-in-out' });
})();
}
function pressed() { var c = o.keep().comes(); tiles.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-comes') === c)); }); if (field) { var h = field.querySelector('[data-hint]'); h.textContent = h.getAttribute('data-' + c); } }
function pictures() {
var K = o.keep(), d = K.kept(), of = JSON.stringify([d.text, d.look, img.src.length, img.src.slice(-60)]);
if (is === of) return;
is = of;
K.ready().then(function () {
var as = K.written();
if (!as || !W) { field.hidden = true; return; }
N.dress();
tiles.reduce(function (then, b) {
return then.then(function () { return N.small(b.getAttribute('data-comes'), as, 104); }).then(function (c) { if (is !== of) return; var at = b.querySelector('.post-comes-pic'); at.textContent = ''; at.appendChild(c); });
}, Promise.resolve());
});
}
tiles.forEach(function (b) { b.addEventListener('click', function () {
o.keep().come(b.getAttribute('data-comes')); pressed();
if (going) { again = true; want = 0; if (N.flying()) N.turn(0, landed); return; }
if (up) { up = 0; want = 0; box.hidden = true; }
if (!name.hidden) turn(1);
}); });
function show(open) {
var K = o.keep(), any = open && !!(K && K.kept());
reset();
if (name.hidden || !any) sought = false;
name.hidden = !any;
if (!any) untell();
if (field) field.hidden = !any;
if (!any) return;
N.dress(); N.place(); N.shade();
if (img.complete) stand();
if (field) { pressed(); if (img.complete) pictures(); }
}
img.addEventListener('load', function () { page = null; if (!name.hidden) { stand(); N.shade(); if (field) pictures(); } });
if (global.ResizeObserver) new global.ResizeObserver(function () { if (!name.hidden) N.place(); }).observe(frame);
var up_ = frame.closest('.menu-sheet');
if (up_) up_.addEventListener('transitionend', function (e) { if (e.target === up_ && !name.hidden) N.place(); });
return { show: show };
}
global.SkriblPostName = { on: on };
})(window);
