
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
global.SkriblImmersive = { attach: attach };
})(window);
