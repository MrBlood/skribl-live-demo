
(function (global) {
'use strict';
var doc = global.document;
var LOCK = 'skribl-immersive';
var ON = 'is-immersive-page';
function fsEl() {
return doc.fullscreenElement || doc.webkitFullscreenElement || null;
}
function apiFor(el) {
var req = el.requestFullscreen || el.webkitRequestFullscreen;
return (doc.fullscreenEnabled || doc.webkitFullscreenEnabled) && req ? req : null;
}
function lock(on) { doc.documentElement.classList.toggle(LOCK, on); }
function attach(el, opts) {
opts = opts || {};
var onChange = opts.onChange || function () {};
var usingClass = false, said = false;
function on() { return fsEl() === el || usingClass; }
function report() {
doc.documentElement.classList.toggle('skribl-fullscreen', !!fsEl());
var now = on();
if (now === said) return;
said = now;
try { onChange(now); } catch (e) {}
}
function openClass() {
usingClass = true;
el.classList.add(ON);
lock(true);
doc.addEventListener('keydown', esc, true);
report();
}
function closeClass() {
usingClass = false;
el.classList.remove(ON);
lock(false);
doc.removeEventListener('keydown', esc, true);
report();
}
function esc(e) {
if (e.key === 'Escape' || e.keyCode === 27) { e.preventDefault(); closeClass(); }
}
function open() {
var req = apiFor(el);
if (!req) { openClass(); return; }
var p;
try { p = req.call(el); } catch (e) { openClass(); return; }
if (p && p.catch) p.catch(function () { openClass(); });
}
function close() {
if (usingClass) { closeClass(); return; }
if (fsEl()) {
var ex = doc.exitFullscreen || doc.webkitExitFullscreen;
if (ex) { try { ex.call(doc); } catch (e) {} }
}
}
doc.addEventListener('fullscreenchange', report);
doc.addEventListener('webkitfullscreenchange', report);
return {
toggle: function () { if (on()) close(); else open(); },
close: close,
isOn: on,
isNative: function () { return !!apiFor(el); }
};
}
var ME = doc.currentScript, NAMED = ME && ME.dataset || {}, coming = null;
function one(tag, src) {
return new Promise(function (ok, no) {
var e = doc.createElement(tag);
if (tag === 'link') { e.rel = 'stylesheet'; e.href = src; } else e.src = src;
e.onload = ok; e.onerror = no;
doc.head.appendChild(e);
});
}
function warm() {
if (!NAMED.wears) return Promise.reject();
return coming || (coming = Promise.all([one('link', NAMED.wearsCss)].concat(NAMED.wears.split(' ').map(function (s) { return one('script', s); })))
.catch(function (e) { coming = null; throw e; }));
}
function dress(wrap, bar, o) {
var on = false, worn = null;
function back(h) { [bar, o.exit, o.who].forEach(function (e) { if (e) { e.style.opacity = h; e.style.transition = h && 'none'; } }); }
return {
start: function () {
on = true;
back('0');
var late = setTimeout(function () { late = 0; back(''); }, 1000);
function shown() { if (late) { clearTimeout(late); back(''); } }
warm().then(function () { if (on && late) worn = global.SkriblOwnInk.wear(wrap, bar, o); shown(); }).catch(shown);
},
read: function () { if (worn) worn.read(); },
stop: function () { var w = worn; on = false; worn = null; back(''); return !!(w && w.off()); }
};
}
function soon() { warm().catch(function () {   }); }
function early() {
if (NAMED.wears && !global.SkriblWatchFull && !(global.navigator.connection || {}).saveData)
setTimeout(function () { (global.requestIdleCallback || setTimeout)(soon); }, 1500);
}
if (doc.readyState === 'complete') early(); else global.addEventListener('load', early);
global.SkriblImmersive = { attach: attach, dress: dress, warm: soon };
})(window);
