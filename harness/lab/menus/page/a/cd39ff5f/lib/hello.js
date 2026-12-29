
(function () {
'use strict';
var el = document.getElementById('skriblHello');
if (!el) return;
var KEY = el.getAttribute('data-hello-key') || 'skribl.hello.v2';
var LATE = 4000;
var GRACE = 300;
var BUDGET = 8e6;
var root = document.documentElement;
function mark() { try { localStorage.setItem(KEY, '1'); } catch (e) {} }
function away() { if (el.parentNode) el.parentNode.removeChild(el); }
function cover() { return root.getAttribute('data-hello-cover'); }
function lift() {
if (cover() !== 'up' && cover() !== 'on') return;
root.setAttribute('data-hello-cover', 'lift');
setTimeout(function () { if (cover() === 'lift') root.removeAttribute('data-hello-cover'); }, 400);
}
if (!root.hasAttribute('data-hello-comes')) {
away();
return;
}
var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function fade(s) { if (reduce) el.style.setProperty('transition', 'opacity ' + s + 's ease', 'important'); }
fade(0.25);
var stage = el.querySelector('.skribl-hello-stage');
var box = el.querySelector('.skribl-inline');
function script(src, name) {
if (window[name]) return Promise.resolve();
return new Promise(function (done, fail) {
var js = document.createElement('script');
js.src = src;
js.fetchPriority = 'high';
js.onload = function () { if (window[name]) done(); else fail(); };
js.onerror = fail;
document.head.appendChild(js);
});
}
function player() {
if (!window.SkriblInline) {
var css = document.createElement('link');
css.rel = 'stylesheet';
css.href = el.getAttribute('data-player-css');
document.head.appendChild(css);
}
return Promise.all([script(el.getAttribute('data-hold-js'), 'SkriblHold'),
script(el.getAttribute('data-player-js'), 'SkriblInline')]);
}
function drawing() {
return fetch(el.getAttribute('data-hello'), { priority: 'high' }).then(function (r) {
if (!r.ok) throw new Error('hello ' + r.status);
return r.json();
});
}
function late() { return new Promise(function (done, fail) { setTimeout(fail, LATE); }); }
var cw = 9, ch = 16;
function gcd(a, b) { return b ? gcd(b, a % b) : a; }
function fit() {
var dpr = window.devicePixelRatio || 1, g = gcd(cw, ch), a = cw / g, b = ch / g;
var vw = el.clientWidth * dpr, vh = el.clientHeight * dpr;
var m = Math.max(1, Math.floor(Math.min(vw / a, vh / b)));
var s = stage.style;
s.width = a * m / dpr + 'px';
s.height = b * m / dpr + 'px';
s.left = Math.round((vw - a * m) / 2) / dpr + 'px';
s.top = Math.round((vh - b * m) / 2) / dpr + 'px';
return (4 * a * m * b * m <= BUDGET ? 2 : 1) * m / g;
}
var p = null, gone = false;
function leave() {
if (gone) return;
gone = true;
root.removeAttribute('data-hello-cover');
window.removeEventListener('keydown', key, true);
window.removeEventListener('resize', fit);
if (p && p.state().state === 'playing') p.pause();
if (!reduce) {
el.classList.add('is-lifting');
void box.offsetWidth;
el.classList.add('is-evaporating');
}
fade(0.45);
el.classList.add('is-leaving');
setTimeout(function () {
if (p) p.settle();
away();
}, reduce ? 470 : 1070);
}
function key(e) {
if (!p || gone) return;
leave();
if (!e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); e.stopImmediatePropagation(); }
}
window.addEventListener('keydown', key, true);
function noClick(e) { if (gone) e.preventDefault(); }
function never() { window.removeEventListener('keydown', key, true); lift(); away(); }
function ready() {
return new Promise(function (done) {
if (document.readyState === 'complete') { done(); return; }
document.addEventListener('DOMContentLoaded', function () { done(); });
window.addEventListener('load', function () { done(); });
});
}
var have = false;
var files = Promise.all([player(), drawing()]);
files.then(function () { have = true; }, function () {});
ready().then(function () {
if (!have) setTimeout(function () { if (!p) lift(); }, GRACE);
return Promise.race([files, late()]);
}).then(function (got) {
var payload = got[1];
var cs = payload.canvasSize || {};
cw = cs.cssWidth || cw;
ch = cs.cssHeight || ch;
box.setAttribute('data-skribl-w', cw);
box.setAttribute('data-skribl-h', ch);
el.hidden = false;
p = window.SkriblInline.attach(box, payload, { ambient: true, dpr: fit() });
if (!p) { never(); return; }
if (cover() === 'up') root.setAttribute('data-hello-cover', 'on');
mark();
p.setLoop(false);
el.addEventListener('pointerdown', leave);
el.addEventListener('touchend', noClick);
window.addEventListener('resize', fit);
requestAnimationFrame(function () { el.classList.add('is-on'); });
if (reduce) {
setTimeout(leave, 1800);
return;
}
p.toggle();
var end = p.state().totalMs || 3000;
var t0 = Date.now();
(function watch() {
if (gone) return;
var at = p.state().elapsedMs || 0;
if (at >= end - 40 || Date.now() - t0 > end + 3000) { leave(); return; }
requestAnimationFrame(watch);
})();
}).catch(never);
})();
