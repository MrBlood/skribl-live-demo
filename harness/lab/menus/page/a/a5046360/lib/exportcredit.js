
(function (global) {
'use strict';
var CHANGE = 600, WORDS_FROM = 250, WORDS = 500, MS = 2500;
var MOVED = WORDS_FROM + WORDS;
var LIGHT = { ink: '#14171d', accent: '#4c31c4' };
var DARK = { ink: '#eef1f6', accent: '#c1b2ff' };
function ease(u) {
if (u <= 0) return 0;
if (u >= 1) return 1;
return u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;
}
function rgb(hex) {
var m = /^#?([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(String(hex || '').trim());
if (!m) return null;
var h = m[1].length === 3 ? m[1].replace(/./g, '$&$&') : m[1];
return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
}
function lum(c) {
var v = c.map(function (x) { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2];
}
function ratio(a, b) {
var x = lum(a), y = lum(b);
return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
}
function inks(paper) {
var p = rgb(paper);
if (!p) return { ink: LIGHT.ink, accent: LIGHT.accent };
var pair = ratio(rgb(LIGHT.ink), p) >= ratio(rgb(DARK.ink), p) ? LIGHT : DARK;
var ink = pair.ink;
if (ratio(rgb(ink), p) < 4.5) ink = ratio([0, 0, 0], p) >= ratio([255, 255, 255], p) ? '#000000' : '#ffffff';
return { ink: ink, accent: ratio(rgb(pair.accent), p) >= 3 ? pair.accent : ink };
}
function words(c) {
return 'drawn on ' + c.label + (c.who ? ' \u00b7 ' + c.who : '');
}
function from(doc) {
var row = (doc || document).getElementById('exportEnd');
if (!row) return null;
var on = row.querySelector('[data-end="credit"]');
if (!on || on.getAttribute('aria-pressed') !== 'true') return null;
var c = { label: row.getAttribute('data-credit-label') || '', who: row.getAttribute('data-credit-who') || '',
icon: row.getAttribute('data-credit-icon') || '' };
if (!c.label) return null;
c.words = words(c);
return c;
}
function ready(c) {
if (!c || !c.icon) return Promise.resolve(c);
return new Promise(function (res) {
var im = new Image();
im.onload = function () { c.img = im; res(c); };
im.onerror = function () { c.img = null; res(c); };
im.src = c.icon;
});
}
function font() {
try { return global.getComputedStyle(document.body).fontFamily || 'sans-serif'; }
catch (e) { return 'sans-serif'; }
}
function rounded(ctx, x, y, w, h, r) {
ctx.beginPath();
ctx.moveTo(x + r, y);
ctx.arcTo(x + w, y, x + w, y + h, r);
ctx.arcTo(x + w, y + h, x, y + h, r);
ctx.arcTo(x, y + h, x, y, r);
ctx.arcTo(x, y, x + w, y, r);
ctx.closePath();
}
function line(ctx, w, h, k, a, c, paper, chip) {
var ground = paper || chip;
var ink = inks(ground), fam = font();
var head = 'drawn on ', tail = c.who ? ' \u00b7 ' + c.who : '';
var size = 26 * k, icon = c.img ? 44 * k : 0, gap = c.img ? 12 * k : 0;
function measure() {
ctx.font = '500 ' + size + 'px ' + fam;
var a1 = ctx.measureText(head).width, a3 = tail ? ctx.measureText(tail).width : 0;
ctx.font = '700 ' + size + 'px ' + fam;
var a2 = ctx.measureText(c.label).width;
return { head: a1, name: a2, tail: a3, all: icon + gap + a1 + a2 + a3 };
}
var m = measure();
if (m.all > w * 0.92) {
var f = (w * 0.92) / m.all;
size *= f; icon *= f; gap *= f;
m = measure();
}
var x = (w - m.all) / 2, mid = h - 56 * k, tall = Math.max(icon, size * 1.25);
ctx.globalAlpha = a;
if (!paper && chip) {
var pad = 10 * k + size * 0.3;
ctx.fillStyle = chip;
rounded(ctx, x - pad, mid - tall / 2 - pad * 0.6, m.all + pad * 2, tall + pad * 1.2, (tall + pad * 1.2) / 2);
ctx.fill();
}
if (c.img) {
ctx.save();
rounded(ctx, x, mid - icon / 2, icon, icon, icon / 4);
ctx.clip();
ctx.drawImage(c.img, x, mid - icon / 2, icon, icon);
ctx.restore();
}
var tx = x + icon + gap;
ctx.textBaseline = 'middle';
ctx.textAlign = 'left';
ctx.fillStyle = ink.ink;
ctx.font = '500 ' + size + 'px ' + fam;
ctx.fillText(head, tx, mid);
ctx.fillStyle = ink.accent;
ctx.font = '700 ' + size + 'px ' + fam;
ctx.fillText(c.label, tx + m.head, mid);
if (tail) {
ctx.fillStyle = ink.ink;
ctx.font = '500 ' + size + 'px ' + fam;
ctx.fillText(tail, tx + m.head + m.name, mid);
}
}
function paint(ctx, w, h, t, o) {
var u = ease(t / CHANGE), u2 = ease((t - WORDS_FROM) / WORDS);
var k = Math.min(w / 816, h / 612), s = 1 - 0.27 * u;
ctx.save();
ctx.setTransform(1, 0, 0, 1, 0, 0);
ctx.globalAlpha = 1;
ctx.globalCompositeOperation = 'source-over';
if (o.paper) { ctx.fillStyle = o.paper; ctx.fillRect(0, 0, w, h); }
else ctx.clearRect(0, 0, w, h);
if (o.picture) {
ctx.imageSmoothingEnabled = true;
ctx.imageSmoothingQuality = 'high';
ctx.drawImage(o.picture, (w - w * s) / 2, 22 * k * u, w * s, h * s);
}
if (u2 > 0 && o.credit) line(ctx, w, h, k, u2, o.credit, o.paper, o.chip);
ctx.restore();
}
function steps(fps) {
var step = 1000 / fps, out = [], t;
for (t = step; t < MOVED; t += step) out.push({ t: t, ms: step });
var used = out.length * step;
out.push({ t: MOVED, ms: MS - used });
return out;
}
function gain(t) {
var u = t <= 0 ? 0 : t >= MS ? 1 : t / MS;
return Math.cos(u * Math.PI / 2);
}
function wire() {
var row = document.getElementById('exportEnd');
if (!row || row._wired) return;
row._wired = true;
var btns = row.querySelectorAll('[data-end]');
Array.prototype.forEach.call(btns, function (b) {
b.addEventListener('click', function () {
Array.prototype.forEach.call(btns, function (x) {
x.classList.toggle('active', x === b);
x.setAttribute('aria-pressed', x === b ? 'true' : 'false');
});
var on = b.getAttribute('data-end') === 'credit';
Array.prototype.forEach.call(row.parentNode.querySelectorAll('[data-end-says]'), function (s) {
s.toggleAttribute('data-end-off', s.getAttribute('data-end-says') !== (on ? 'credit' : 'none'));
});
});
});
var seg = row.querySelector('.gif-seg');
if (seg && typeof global.attachSegSlider === 'function') global.attachSegSlider(seg);
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wire);
else wire();
global.SkriblCredit = { from: from, ready: ready, paint: paint, steps: steps, gain: gain, inks: inks,
words: words, MS: MS, CHANGE: CHANGE };
})(window);
