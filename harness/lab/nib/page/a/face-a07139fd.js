
(function (global) {
'use strict';
var doc = global.document;
var CUR = doc && doc.currentScript, BLINK_SRC = CUR && CUR.getAttribute('data-faceblink'), asked = null;
function blinker() {
return asked || (asked = new Promise(function (done) {
if (global.SkriblFaceBlink || !BLINK_SRC) return done(global.SkriblFaceBlink);
var sc = doc.createElement('script');
sc.src = BLINK_SRC;
sc.onload = function () { done(global.SkriblFaceBlink); };
sc.onerror = function () { asked = null; done(null); };
doc.head.appendChild(sc);
}));
}
var WAIT_FRAMES = 240;
function reduced() {
return !!(global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches);
}
function stillInstead(face) {
face.classList.add('is-still');
}
function watchStill(face) {
var img = face.querySelector('.skribl-face-still');
if (!img) return;
function gone() { face.classList.add('is-gone'); }
img.addEventListener('error', gone);
if (img.complete && img.getAttribute('src') && !img.naturalWidth) gone();
}
function trimmed(api) {
while (api.length && api.charAt(api.length - 1) === '/') api = api.slice(0, -1);
return api;
}
function withEngine(then) {
if (global.SkriblInline && global.SkriblInline.attach) { then(global.SkriblInline); return; }
if (doc.readyState === 'complete') { then(null); return; }
global.addEventListener('load', function () { then(global.SkriblInline || null); });
}
function drawOnce(face) {
var api = face.getAttribute('data-skribl-api') || '';
var id = face.getAttribute('data-skribl-id') || '';
var box = face.querySelector('.skribl-face-draw .skribl-inline');
face.classList.add('is-held');
withEngine(function (SI) {
if (!SI || !global.fetch || !api || !id || !box) { stillInstead(face); return; }
global.fetch(trimmed(api) + '/' + encodeURIComponent(id), { credentials: 'same-origin' })
.then(function (r) {
if (!r.ok) throw new Error('HTTP ' + r.status);
return r.json();
})
.then(function (body) {
var p = (body && (body.skribl || body.payload)) || body;
var player = SI.attach(box, p, { ambient: true });
if (!player) throw new Error('not the face markup');
var frames = 0;
(function start() {
var s = player.state();
if (!s.loaded) {
if (++frames < WAIT_FRAMES) global.requestAnimationFrame(start);
else stillInstead(face);
return;
}
face._skriblPlayer = player;
face._skriblDrawing = p;
run(face, player, s.totalMs);
face.classList.add('is-live');
var said = face.getAttribute('data-skribl-blink');
if (said) blinker().then(function (B) { if (B && face.isConnected) B.live(face, player, p, said); });
})();
})
.catch(function () { stillInstead(face); });
});
}
function run(face, player, total) {
var secs = +face.getAttribute('data-skribl-secs') || 0;
var most = +face.getAttribute('data-skribl-most') || 0;
var rate = +face.getAttribute('data-skribl-speed') || 4;
if (secs > 0 && total > 0) rate = total / (secs * 1000);
else if (most > 0 && total > 0 && total / rate > most * 1000) rate = total / (most * 1000);
player.setLoop(false);
player.setRate(rate);
player.play();
face.setAttribute('data-skribl-rate', String(Math.round(rate * 100) / 100));
}
function again(face, secs) {
var player = face && face._skriblPlayer;
if (!player || reduced()) return false;
face.setAttribute('data-skribl-secs', secs);
player.seek(0);
run(face, player, player.state().totalMs);
if (face._skriblBlink) face._skriblBlink.wait();
return true;
}
function mount(root) {
var faces = (root || doc).querySelectorAll('[data-skribl-face]');
for (var i = 0; i < faces.length; i++) {
var face = faces[i];
if (face._skriblFace) continue;
face._skriblFace = true;
watchStill(face);
var tapOnly = doc.documentElement && doc.documentElement.getAttribute('data-watch-self') === 'tap';
if (face.getAttribute('data-play') === 'once' && !reduced() && !tapOnly) drawOnce(face);
}
}
global.SkriblFace = { mount: mount, again: again };
if (doc) {
if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', function () { mount(); });
else mount();
}
})(typeof window !== 'undefined' ? window : this);
