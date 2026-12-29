
(function (global) {
'use strict';
var doc = global.document, N = 16, W = 6, H = 12;
function medians(px) {
if (!px) return null;
var out = [];
for (var s = 0; s < N; s++) {
var ch = [[], [], []];
for (var y = 0; y < H; y++) {
for (var x = s * W; x < s * W + W; x++) {
for (var i = 0, o = (y * N * W + x) * 4; i < 3; i++) ch[i].push(px[o + i]);
}
}
out.push(ch.map(function (v) { v.sort(function (a, b) { return a - b; }); return v[v.length >> 1]; }));
}
return out;
}
function foot(cv, under, top) {
try {
var c = doc.createElement('canvas'), g = c.getContext('2d');
c.width = N * W; c.height = H;
g.fillStyle = rgb(under || [255, 255, 255]);
g.fillRect(0, 0, N * W, H);
g.drawImage(cv, cv.width * 0.01, cv.height * (top ? 0.01 : 0.875), cv.width * 0.98, cv.height * 0.115, 0, 0, N * W, H);
return medians(g.getImageData(0, 0, N * W, H).data);
} catch (e) { return null; }
}
function ground(el) {
for (var e = el; e && e.nodeType === 1; e = e.parentElement) {
var m = getComputedStyle(e).backgroundColor.match(/[\d.]+/g);
if (m && (m.length < 4 || +m[3] > 0.5)) return [+m[0], +m[1], +m[2]];
}
return [255, 255, 255];
}
function rgb(v) { return 'rgb(' + v[0] + ' ' + v[1] + ' ' + v[2] + ')'; }
function gradient(cols) {
return 'linear-gradient(to right, ' + cols.map(function (v, k) {
return rgb(v) + ' ' + ((k + 0.5) / cols.length * 100).toFixed(1) + '%';
}).join(', ') + ')';
}
function luma(v) { return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; }
function tone(el, at, words) {
var q = el.getBoundingClientRect();
if (words) {
var rg = doc.createRange();
rg.selectNodeContents(el);
var t = rg.getBoundingClientRect();
if (t.width) q = t;
}
var y = (q.top + q.bottom) / 2, L = 0, c = 0, lit = 0;
for (var x = q.left; x <= q.right; x += 2) {
var v = luma(at(x, y));
L += v; c++;
if (v >= 115) lit++;
}
var dark = !c || L / c < 115;
el.classList.toggle('t-dark', dark);
el.classList.toggle('t-light', !dark);
return { dark: dark, mixed: lit > 0 && lit < c };
}
var watched = [], themeOn = false;
function themed() {
watched = watched.filter(function (w) {
if (!w.host.isConnected) return false;
w.fn();
return true;
});
}
function watchTheme(host, fn) {
var w = { host: host, fn: fn };
watched.push(w);
if (!themeOn) {
themeOn = true;
if (global.MutationObserver) {
new MutationObserver(themed).observe(doc.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
}
var mq = global.matchMedia && global.matchMedia('(prefers-color-scheme: dark)');
if (mq && mq.addEventListener) mq.addEventListener('change', themed);
}
return function () { watched = watched.filter(function (x) { return x !== w; }); };
}
function full(bar, o) {
var cols = null, head = null, on = false, ro = null, unwatch = null;
function each(sel, fn) {
if (!sel) return;
var list = bar.querySelectorAll(sel);
for (var i = 0; i < list.length; i++) if (list[i].getClientRects().length) fn(list[i]);
}
function off() {
bar.classList.remove('is-smart');
each('.t-dark, .t-light', function (el) { el.classList.remove('t-dark', 't-light', 'cap'); });
(o.also || []).forEach(function (el) { el.classList.remove('t-dark', 't-light'); });
}
function drawn(cv) {
var r = cv.getBoundingClientRect();
if (!o.contain || !cv.width || !cv.height) return r;
var s = Math.min(r.width / cv.width, r.height / cv.height), w = cv.width * s, h = cv.height * s;
return { left: r.left + (r.width - w) / 2, right: r.left + (r.width + w) / 2,
top: r.top + (r.height - h) / 2, bottom: r.top + (r.height + h) / 2 };
}
function update() {
if (!on) return;
var cv = o.canvas && o.canvas();
if (!cv || !cv.width || !bar.isConnected || (o.photo && o.photo())) { cols = head = null; return off(); }
var m = ground(cv), out = o.on ? ground(o.on) : m, a = drawn(cv), b = bar.getBoundingClientRect();
if (!cols) cols = foot(cv, m);
if (!cols || !b.width || a.right - a.left < 8) return off();
var s = bar.style, n = cols.length, w = a.right - a.left;
s.setProperty('--fx-l', Math.max(0, a.left - b.left).toFixed(1) + 'px');
s.setProperty('--fx-r', Math.max(0, b.right - a.right).toFixed(1) + 'px');
s.setProperty('--fx-b', Math.max(0, b.bottom - a.bottom).toFixed(1) + 'px');
s.setProperty('--fade-x', gradient(cols));
bar.classList.add('is-smart');
function by(cs) {
return function (x, y) {
if (x < a.left || x > a.right || y < a.top || y > a.bottom) return out;
return cs[Math.max(0, Math.min(n - 1, Math.floor((x - a.left) / w * n)))];
};
}
var at = by(cols);
each(o.glass, function (el) { tone(el, at, false); });
each(o.words, function (el) { tone(el, at, true); });
each(o.caps, function (el) { el.classList.toggle('cap', tone(el, at, true).mixed); });
if (o.also && (head || (head = foot(cv, m, 1)))) {
o.also.forEach(function (el) { if (el.getClientRects().length) tone(el, by(head), false); });
}
}
return {
start: function () {
if (on) return;
on = true;
cols = head = null;
if (global.ResizeObserver) {
ro = new ResizeObserver(update);
ro.observe(bar);
var cv = o.canvas && o.canvas();
if (cv) ro.observe(cv);
}
unwatch = watchTheme(bar, update);
update();
},
read: function () { if (on) { cols = head = null; update(); } },
stop: function () {
on = false;
if (ro) ro.disconnect();
if (unwatch) unwatch();
ro = unwatch = null;
off();
}
};
}
global.SkriblSmartFade = { foot: foot, medians: medians, ground: ground, gradient: gradient,
tone: tone, watchTheme: watchTheme, full: full };
})(window);
