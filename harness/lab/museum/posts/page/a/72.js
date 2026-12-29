
(function (global) {
'use strict';
var doc = global.document, MS = 480, STEPS = 30, SLATE = [31, 27, 46];
function lin(c) { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }
function lum(c) { return 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]); }
function ratio(a, b) { return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05); }
function ink(fill, slate) {
var L = lum(fill), s = slate || SLATE;
if (ratio(L, lum(s)) >= 7) return 'rgb(' + s.join(', ') + ')';
return ratio(L, 0) >= ratio(L, 1) ? 'rgb(0, 0, 0)' : 'rgb(255, 255, 255)';
}
function shape(w, h) {
var f = h * .36, s = h * .1, r = h * .4, n = function (v) { return +v.toFixed(2); };
return 'M0 ' + n(h) + 'C' + [f * .62, h, f, h - f * .3, f + s * .3, h - f].map(n).join(' ') + 'L' + n(f + s * .85) + ' ' + n(r) +
'C' + [f + s + r * .12, r * .36, f + s + r * .45, 0, f + s + r, 0].map(n).join(' ') + 'H' + n(w - f - s - r) +
'C' + [w - f - s - r * .45, 0, w - f - s - r * .12, r * .36, w - f - s * .85, r].map(n).join(' ') + 'L' + n(w - f - s * .3) + ' ' + n(h - f) +
'C' + [w - f, h - f * .3, w - f * .62, h, w, h].map(n).join(' ');
}
function both(tabs) { return [].slice.call(tabs.querySelectorAll(':scope > .mode-side')); }
function cut(tabs, deep) {
var pair = both(tabs);
pair.forEach(function (b) { b.style.width = ''; });
var k = tabs.getBoundingClientRect().height / tabs.offsetHeight || 1;
var w = Math.ceil(Math.max.apply(null, pair.map(function (b) { return b.getBoundingClientRect().width; })) / k - 0.01);
if (!w) return;
pair.forEach(function (b) {
b.style.width = w + 'px';
var h = b.offsetHeight, v = b.querySelector('svg'), at = function (q) { return v.querySelector(q); };
var e = parseFloat(global.getComputedStyle(at('.ms-line')).strokeWidth) || 1, d = shape(w, h), half = 'translate(0 ' + e / 2 + ')';
v.setAttribute('viewBox', '0 0 ' + w + ' ' + h); v.setAttribute('width', w); v.setAttribute('height', h);
at('.ms-body').setAttribute('d', d + 'Z');
at('.ms-join').setAttribute('d', d + 'V' + (h + Math.max(e, deep || 0)) + 'H0Z'); at('.ms-join').setAttribute('transform', half);
at('.ms-line').setAttribute('d', d); at('.ms-line').setAttribute('transform', half);
at('.ms-light').setAttribute('d', 'M' + h * .75 + ' ' + (Math.round(1.1 / e) + .5) * e + 'H' + (w - h * .75));
at('.ms-foot').setAttribute('d', 'M0 ' + (h - e / 2) + 'H' + w);
});
}
function el(cls, into, html) { var e = doc.createElement('div'); e.className = cls; e.innerHTML = html; into.appendChild(e); return e; }
function settle(x) { return (1 - (1 + 7.5 * x) * Math.exp(-7.5 * x)) / (1 - 8.5 * Math.exp(-7.5)); }
function glide(o, from, to, done) {
var pair = both(o.tabs), w = pair[0].offsetWidth, at = pair.map(function (b) { return b.offsetLeft; }), way = to ? -1 : 1;
var layer = o.sides[0], words = o.sides[1], along = o.along || [];
if (o.still || !words.animate || !w) { done(); return null; }
[layer].concat(along).forEach(function (c) { c.style.visibility = ''; });
var m = el('mode-move', o.tabs, '<span class="mode-side on" style="width:' + w + 'px"></span><div class="mode-lens"><div class="mode-said">' +
pair.map(function (b, i) { return '<span class="mode-side on" style="left:' + at[i] + 'px;width:' + w + 'px"><span>' + b.lastElementChild.textContent + '</span></span>'; }).join('') + '</div></div>');
m.setAttribute('aria-hidden', 'true'); m.style.width = w + 'px';
m.firstChild.appendChild(pair[from].querySelector('svg').cloneNode(true));
pair.forEach(function (b, i) { b.classList.remove('on'); b.setAttribute('aria-pressed', String(i === to)); });
var f = o.frame.getBoundingClientRect(), l = layer.getBoundingClientRect(), far = Math.max(f.width, l.right - f.left) + f.width * .04;
function go(e, fr) {
var list = [];
for (var i = 0; i <= STEPS; i++) list.push(fr(settle(i / STEPS)));
return e.animate(list, { duration: MS, easing: 'linear', fill: 'both' });
}
function tab(e) { return at[from] + (at[to] - at[from]) * e; }
function px(v) { return v.toFixed(2) + 'px 0'; }
var out = to ? layer : words, into = to ? words : layer, dOut = out === words ? f.width * 1.04 : far, dIn = into === words ? f.width * 1.04 : far;
var runs = [
go(m, function (e) { return { transform: 'translateX(' + tab(e).toFixed(2) + 'px)' }; }),
go(m.querySelector('.mode-said'), function (e) { return { transform: 'translateX(' + (-tab(e)).toFixed(2) + 'px)' }; }),
go(pair[from].querySelector('svg'), function (e) { return { opacity: Math.min(1, e * 12).toFixed(3) }; }),
go(pair[to].querySelector('svg'), function (e) { return { opacity: Math.min(1, (1 - e) * 12).toFixed(3) }; }),
go(out, function (e) { return { translate: px(way * e * dOut) }; }),
go(into, function (e) { return { translate: px(-way * (1 - e) * dIn) }; })
];
[].forEach.call(o.frame.children, function (c) {
if (c !== words && c !== layer && c.getClientRects().length) runs.push(go(c, function (e) { return { translate: px(to ? way * e * far : -way * (1 - e) * far) }; }));
});
along.forEach(function (c) {
if (c.getClientRects().length) runs.push(go(c, function (e) { var q = to ? e : 1 - e; return { translate: px((to ? way : -way) * q * f.width * 1.04), opacity: Math.max(0, 1 - q * 1.5).toFixed(3) }; }));
});
var ended = false;
function end() { if (ended) return; ended = true; global.clearTimeout(late); done(); runs.forEach(function (a) { a.cancel(); }); m.remove(); }
var late = global.setTimeout(end, MS + 500);
runs[5].onfinish = end;
return end;
}
function set(tabs, k) { both(tabs).forEach(function (b, i) { b.classList.toggle('on', i === k); b.setAttribute('aria-pressed', String(i === k)); }); }
global.SkriblPaperTabs = { cut: cut, ink: ink, glide: glide, set: set };
})(window);
