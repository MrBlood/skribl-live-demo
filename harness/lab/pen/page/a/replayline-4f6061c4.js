
(function (global) {
'use strict';
var RATES = [0.25, 0.5, 1, 2, 4, 8, 16];
var FIT_MS = 30000;
var AUTO_MS = 60000;
function rate(choice, playMs) {
return choice === 'fit' ? Math.max(1, (playMs || 0) / FIT_MS) : choice;
}
function songRate(r, pick) { return pick === 'with' ? r : pick === 'own' ? 1 : r >= 0.5 && r <= 2 ? r : 1; }
function fromPost(v, drawnMs, inTime) {
if (v === 'fit' || RATES.indexOf(v) >= 0) return v;
return v === 'auto' && drawnMs > AUTO_MS && !inTime ? 'fit' : 1;
}
function drawnMs(pts) {
var ms = 0;
for (var i = 1; i < (pts ? pts.length : 0); i++) {
var g = pts[i].t - pts[i - 1].t;
if (g > 0) ms += g;
}
return ms;
}
function words(ms) {
var s = Math.round(ms / 1000), m = Math.round(ms / 60000);
return s < 60 ? Math.max(1, s) + ' sec'
: m < 60 ? m + ' min'
: Math.floor(m / 60) + ' hr' + (m % 60 ? ' ' + m % 60 + ' min' : '');
}
function madeOver(ms) {
var d = (+ms || 0) / 864e5;
return d < 2 ? '' : 'over ' + (d < 14 ? Math.round(d) + ' days' : d < 61 ? Math.round(d / 7) + ' weeks'
: d < 730 ? Math.round(d / 30.44) + ' months' : Math.round(d / 365.25) + ' years');
}
function label(r) {
return r === 0.25 ? '¼×' : r === 0.5 ? '½×'
: (r < 10 ? Math.round(r * 10) / 10 : Math.round(r)) + '×';
}
var CARET = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5"/></svg>';
var n = 0;
function attach(host, o) {
if (!host || !o) return null;
var id = 'rl' + (++n);
host.classList.add('replay-line');
host.innerHTML = '<span class="rl-text"><span class="rl-drawn"></span>' +
'<span class="rl-m rl-at">watching at</span> <button type="button" class="rl-speed" aria-expanded="false" aria-controls="' + id +
'"><span></span>' + CARET + '</button><span class="rl-skip">long pauses skipped</span></span>' +
'<span class="rl-chips" id="' + id + '" role="group" aria-label="Speed" hidden>' +
RATES.map(function (r) { return '<button type="button" data-r="' + r + '">' + label(r) + '</button>'; }).join('') +
(o.fit === false ? '' : '<button type="button" data-r="fit" title="The whole replay in about 30 seconds">Fit</button>') +
'</span>' +
(o.song ? '<span class="rl-chips rl-song" role="group" aria-label="Song" hidden><span class="rl-song-k" aria-hidden="true">Song</span>' +
'<button type="button" data-s="with">With the drawing</button><button type="button" data-s="own">Normal speed</button></span>' : '');
var btn = host.querySelector('.rl-speed'), chips = host.querySelector('.rl-chips'), song = host.querySelector('.rl-song');
var drawn = host.querySelector('.rl-drawn'), skip = host.querySelector('.rl-skip'), at = host.querySelector('.rl-at');
function open(on) {
chips.hidden = !on;
if (song) song.hidden = !on || !o.song();
btn.setAttribute('aria-expanded', '' + on);
host.classList.toggle('open', on);
}
function update() {
var c = o.choice(), p = o.playMs(), d = o.drawnMs ? o.drawnMs() : null, r = rate(c, p);
var it = !!(o.inTime && o.inTime());
at.hidden = it && c === 1;
btn.firstChild.textContent = at.hidden ? 'in time with its music' : (c === 'fit' ? 'Fit · ' : '') + label(r);
var mo = d && o.madeMs ? madeOver(o.madeMs()) : '';
drawn.innerHTML = d ? '<span class="rl-m">Drawn in </span><b>' + words(d) + '</b>' + (mo ? '<span class="rl-m"> ' + mo + '</span>' : '') +
'<span class="rl-m"> · </span>' : o.lead ? o.lead() || '' : '';
skip.hidden = it || !(d && d - p >= d / 10 && d - p >= 1000);
var s = song && (o.songPick() || (songRate(r) === r ? 'with' : 'own'));
host.querySelectorAll('.rl-chips button').forEach(function (b) {
b.setAttribute('aria-pressed', '' + (b.dataset.s ? b.dataset.s === s : b.dataset.r === String(c)));
});
}
btn.addEventListener('click', function () { open(chips.hidden); });
function tap(e) {
var b = e.target.closest('button');
if (!b) return;
if (b.dataset.s) o.pickSong(b.dataset.s); else o.pick(b.dataset.r === 'fit' ? 'fit' : +b.dataset.r);
update();
open(false);
btn.focus();
}
chips.addEventListener('click', tap);
if (song) song.addEventListener('click', tap);
host.addEventListener('keydown', function (e) {
if (e.key === 'Escape' && !chips.hidden) { open(false); btn.focus(); e.stopPropagation(); }
});
document.addEventListener('pointerdown', function (e) {
if (!chips.hidden && !host.contains(e.target)) open(false);
});
update();
return { update: update, close: function () { open(false); } };
}
function clockMap(tl, pts) {
var d = [0], acc = 0, k;
for (k = 1; k < tl.length; k++) {
var g = pts[tl[k].i].t - pts[tl[k - 1].i].t;
if (tl[k - 1].fresh) acc = 0;
d.push(acc += g > 0 ? g : 0);
}
return function (ms) {
var lo = 0, hi = tl.length - 1;
if (hi < 1 || ms >= tl[hi].playT) return acc;
while (lo < hi - 1) { k = (lo + hi) >> 1; if (tl[k].playT <= ms) lo = k; else hi = k; }
var span = tl[hi].playT - tl[lo].playT;
return d[lo] + (span > 0 ? (d[hi] - d[lo]) * (ms - tl[lo].playT) / span : 0);
};
}
function clock(ms) {
var s = Math.floor(ms / 1000), h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60;
return (h ? h + ':' + (m < 10 ? '0' : '') : '') + m + ':' + (s % 60 < 10 ? '0' : '') + s % 60;
}
var FINE = [[110, 0.25], [48, 0.5]], LIFT = 56;
function rgbOf(c) {
var m = /^#([0-9a-f]{6})$/i.exec(c || '');
if (m) return [parseInt(m[1].slice(0, 2), 16), parseInt(m[1].slice(2, 4), 16), parseInt(m[1].slice(4), 16), 1];
m = /rgba?\(([^)]+)\)/.exec(c || '');
var s = !m && /color\(srgb ([^)]+)\)/.exec(c || '');
if (!m && !s) return null;
var v = (m || s)[1].split(/[\s,/]+/).map(parseFloat), k = s ? 255 : 1;
return [v[0] * k, v[1] * k, v[2] * k, v.length > 3 ? v[3] : 1];
}
function over(a, b) { return [0, 1, 2].map(function (k) { return a[k] * a[3] + b[k] * (1 - a[3]); }); }
function lum(c) {
return [0.2126, 0.7152, 0.0722].reduce(function (s, w, k) {
var v = c[k] / 255; return s + w * (v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4));
}, 0);
}
function behind(el) {
var ls = [], c = [255, 255, 255];
for (; el && el.nodeType === 1; el = el.parentElement) {
var b = rgbOf(getComputedStyle(el).backgroundColor);
if (b && b[3] > 0) { ls.push(b); if (b[3] >= 1) break; }
}
while (ls.length) c = over(ls.pop(), c);
return c;
}
function scrub(bar, o) {
if (!bar || !o) return null;
bar.classList.add('rl-scrub');
var cv = document.createElement('canvas'), tip = document.createElement('span'),
head = document.createElement('span');
cv.className = 'rl-strip'; tip.className = 'rl-bubble'; head.className = 'rl-head';
[cv, head, tip].forEach(function (e) { e.setAttribute('aria-hidden', 'true'); bar.appendChild(e); });
var cols = null, drawnCol = -2, drag = null, marks = [], marksOf = null;
function moments() {
var tl = o.points() || [], T = o.total() || 1;
if (tl === marksOf) return marks;
marksOf = tl; marks = [];
for (var k = 0; k < tl.length; k++) {
var e = tl[k], n = tl[k + 1];
if (e.rc && !e.rcEnd) marks.push({ f: (e.playT + (n && n.rcEnd ? n.playT : e.playT)) / 2 / T, c: e.color });
}
return marks;
}
function bin() {
var tl = o.points() || [], T = o.total() || 1, w = bar.clientWidth;
var n = Math.max(12, Math.round(w / 5)), c = new Array(n).fill(0), mx = 0, k;
var sh = o.shape && o.shape();
drawnCol = -2;
if (sh && sh.length) {
cols = c.map(function (_, j) {
var v = 0, q = Math.floor(j * sh.length / n), e = Math.max(q + 1, Math.floor((j + 1) * sh.length / n));
for (; q < e && q < sh.length; q++) v = Math.max(v, sh[q]);
return v;
});
return;
}
for (k = 1; k < tl.length; k++) {
if (tl[k].start) continue;
var j = Math.min(n - 1, Math.floor(tl[k].playT / T * n));
c[j] += Math.hypot(tl[k].x - tl[k - 1].x, tl[k].y - tl[k - 1].y);
}
for (k = 0; k < n; k++) mx = Math.max(mx, c[k]);
cols = c.map(function (v) { return mx ? (v ? Math.sqrt(v / mx) : 0) : 0.2; });
}
function paint(f) {
var dpr = Math.min(2, window.devicePixelRatio || 1), w = bar.clientWidth, h = bar.clientHeight;
if (!w || !h) return;
if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) {
cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); cols = null;
}
if (!cols) bin();
f = Math.max(0, Math.min(1, f));
head.style.left = f * 100 + '%';
var n = cols.length, at = Math.round(f * (o.draw ? cv.width : n));
if (at === drawnCol) return;
drawnCol = at;
var x = cv.getContext('2d'), cw = cv.width / n, H = cv.height;
x.clearRect(0, 0, cv.width, H);
var ink = x.fillStyle = getComputedStyle(bar).color;
if (o.draw && o.draw(x, f, cv.width, H, dpr) !== false) return;
var cuts = chapters(x, cv.width, H, dpr);
x.fillStyle = ink;
at = Math.round(f * n);
for (var k = 0; k < n; k++) {
if (!cols[k] || cuts && cuts.some(function (c) { return Math.abs(c - (k + 0.5) * cw) < 2 * dpr + cw * 0.3; })) continue;
var ch = Math.max(2 * dpr, (0.15 + 0.85 * cols[k]) * H * 0.78);
x.globalAlpha = k < at ? 1 : 0.36;
x.fillRect(k * cw + cw * 0.2, (H - ch) / 2, cw * 0.6, ch);
}
var ms = moments(), track = ms.length ? behind(bar) : null;
for (k = 0; k < ms.length; k++) {
var c = rgbOf(ms[k].c);
if (!c) continue;
var la = lum(over(c, track)), lb = lum(track);
x.globalAlpha = ms[k].f < f ? 1 : 0.5;
x.beginPath(); x.arc(ms[k].f * cv.width, H / 2, 3.5 * dpr, 0, 2 * Math.PI);
x.fillStyle = ms[k].c; x.fill();
if ((Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05) < 3) { x.strokeStyle = ink; x.lineWidth = dpr; x.stroke(); }
}
x.globalAlpha = 1; x.fillStyle = ink;
}
function chapters(x, W, H, dpr) {
var g = o.breaks ? o.breaks() : o.sittings && o.sittings(), e = [0], k;
bar.style.background = '';
if (!g || !g.length) return null;
var st = getComputedStyle(bar), c = rgbOf(st.backgroundColor), gw = 3 * dpr,
rr = (parseFloat(st.borderTopLeftRadius) || 0) * dpr;
bar.style.background = 'none';
g.forEach(function (v) { e.push(v * W); });
e.push(W);
if (c) x.fillStyle = 'rgba(' + c + ')';
for (k = 1; c && k < e.length; k++) {
var a = e[k - 1] + (k > 1 ? gw / 2 : 0), b = e[k] - (k < e.length - 1 ? gw / 2 : 0);
if (b <= a) continue;
x.beginPath();
if (x.roundRect) x.roundRect(a, 0, b - a, H, Math.min(rr, H / 2, (b - a) / 2)); else x.rect(a, 0, b - a, H);
x.fill();
}
return e.slice(1, -1);
}
function say(f, fine, r, lift, fast) {
var T = o.total() || 0, m = o.map && o.map(), vw = document.documentElement.clientWidth,
w = sitting(o.sittings && o.sittings(f), f);
tip.textContent = ((o.tip && o.tip(f)) || clock(m ? m(f * T) : f * T)) + (w ? ' · ' + w : '')
+ (fine < 1 ? '  · fine ' + label(fine) : '') + (fast ? '  · ' + label(fast) : '');
var w = tip.offsetWidth / 2;
tip.style.left = Math.max(w + 8, Math.min(vw - w - 8, r.left + f * r.width)) - r.left + 'px';
tip.style.bottom = 'calc(100% + ' + Math.max(10, Math.min(lift, r.top - tip.offsetHeight - 8)) + 'px)';
}
function begin(e, f) {
drag = { x: e.clientX, f: f, id: e.pointerId };
bar.classList.add('dragging');
o.start();
move(e);
}
function move(e) {
if (!drag || e.pointerId !== drag.id) return;
var r = bar.getBoundingClientRect(), up = r.top - e.clientY, fine = 1;
FINE.forEach(function (p) { if (fine === 1 && up > p[0]) fine = p[1]; });
drag.f = Math.max(0, Math.min(1, drag.f + (e.clientX - drag.x) / r.width * fine));
drag.x = e.clientX;
o.seek(drag.f); paint(drag.f); say(drag.f, fine, r, e.pointerType === 'mouse' ? 10 : up + LIFT);
}
function finish(e) {
if (!drag || (e && e.pointerId !== drag.id)) return;
drag = null;
bar.classList.remove('dragging');
o.end();
}
bar.addEventListener('pointerdown', function (e) {
if (e.button > 0) return;
try { bar.setPointerCapture(e.pointerId); } catch (_) {}
var r = bar.getBoundingClientRect();
e.preventDefault();
begin(e, Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)));
});
bar.addEventListener('pointermove', move);
bar.addEventListener('pointerup', finish);
bar.addEventListener('pointercancel', finish);
function dragOn(surface, on) {
var T = global.SkriblTapPause;
if (T && T.scratch) T.scratch(surface, {
on: on, total: o.total, frac: o.frac,
start: function () { bar.classList.add('dragging'); o.start(); },
seek: function (f, rt, e) {
var r = bar.getBoundingClientRect();
o.seek(f); paint(f); say(f, 1, r, !e || e.pointerType === 'mouse' ? 10 : r.top - e.clientY + LIFT, rt);
},
end: function () { bar.classList.remove('dragging'); o.end(); }
});
}
return (bar._bar = { o: o, paint: paint, reset: function () { cols = null; drawnCol = -2; }, drag: dragOn });
}
function sitting(g, f) {
if (!g || !g.length) return '';
var n = 1;
g.forEach(function (v) { if (v <= f) n++; });
return 'sitting ' + n + ' of ' + (g.length + 1);
}
global.SkriblReplayLine = {
RATES: RATES, FIT_MS: FIT_MS, rate: rate, songRate: songRate, fromPost: fromPost,
drawnMs: drawnMs, words: words, madeOver: madeOver, label: label, attach: attach,
clockMap: clockMap, clock: clock, scrub: scrub, sitting: sitting
};
})(window);
