
(function (global) {
'use strict';
var DARK = '#0d0f14';
var PAPER = '#f6f2ea';
function groundFor(theme) { return theme === 'light' ? PAPER : DARK; }
function themes() { return groundFor(global.SkriblTheme ? global.SkriblTheme.get() : 'dark'); }
function water() {
var B = global.SkriblBrush;
return !global.SKRIBL_LETTERS && !!(B && B.name && B.name() === 'watercolor');
}
function groundNow() { return water() ? PAPER : themes(); }
function opening() {
var F = global.SkriblChromeFit, L = global.location || {}, flip = global.document && global.document.getElementById('pad');
var comes = global.SKRIBL_REWRAP || global.SKRIBL_REEDIT || /[?&]draft=/.test(L.search || '') || /^#skribl=/.test(L.hash || '')
|| (F && F.noted && F.noted(flip ? 'flip' : 'pad'));
return comes ? themes() : groundNow();
}
var given = null, bare = null;
function start() { given = bare = groundNow(); return given; }
function open() { given = bare = opening(); return given; }
function keep() { given = null; }
if (global.document) {
global.document.addEventListener('click', function (e) {
if (e.target && e.target.closest && e.target.closest('.bg-swatch[data-bg]')) given = null;
}, true);
global.document.addEventListener('input', function (e) {
if (e.target && e.target.id === 'customBgInput') given = null;
}, true);
}
var on = null, was = typeof WeakMap === 'function' ? new WeakMap() : null;
function follow(o) {
if (!o) return;
on = o;
var T = global.SkriblTheme;
if (T && T.onChange) T.onChange(function () { look(false); });
if (global.document) global.document.addEventListener('skribl:brush', function () { look(true); });
}
function ours() { return !!given && !!on && String(on.ground() || '').toLowerCase() === given; }
function look(glides) {
var want = groundNow();
if (want === given || !ours() || !on.blank()) return;
(on.past ? on.past() : []).forEach(keptOn);
given = bare = want;
var el = glides && (global.document.querySelector('.canvas-wrap') || global.document.getElementById('pad'));
var from = el && global.getComputedStyle(el).backgroundColor;
on.set(want);
if (el && el.animate && !still()) el.animate([{ backgroundColor: from }, { backgroundColor: want }], { duration: GLIDE, easing: 'ease' });
}
var GLIDE = 300;
function still() {
try { return global.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; }
}
function keptOn(it) { if (was && given && it && typeof it === 'object' && !was.has(it)) was.set(it, given); }
function turned(gone, come) {
if (!ours()) return;
keptOn(gone);
var g = on.blank() ? bare : was && come && typeof come === 'object' ? was.get(come) : null;
if (g && g !== given) { given = g; on.set(g); }
}
var first = opening();
if (global.document) {
var sw = global.document.querySelectorAll('.bg-swatch[data-bg]');
for (var i = 0; i < sw.length; i++) {
sw[i].classList.toggle('active', String(sw[i].getAttribute('data-bg')).toLowerCase() === first);
}
var wrap = global.document.querySelector('.canvas-wrap');
if (wrap && first === PAPER) wrap.classList.add('light-bg');
}
global.SkriblCanvasGround = { DARK: DARK, PAPER: PAPER, first: first, groundFor: groundFor, start: start, open: open, keep: keep,
follow: follow, turned: turned };
})(window);
