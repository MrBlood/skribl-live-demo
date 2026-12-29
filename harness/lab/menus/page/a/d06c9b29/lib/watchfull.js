
(function (global) {
'use strict';
var doc = global.document;
var PLAY = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7.42 5v14l11-7z"/></svg>';
var PAUSE = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="5" width="4" height="14" rx="1"/>' +
'<rect x="14" y="5" width="4" height="14" rx="1"/></svg>';
var CLOSE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" ' +
'stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></svg>';
var EXPAND = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" ' +
'stroke-linejoin="round" aria-hidden="true"><path d="M8 3H5a2 2 0 0 0-2 2v3"/><path d="M16 3h3a2 2 0 0 1 2 2v3"/>' +
'<path d="M8 21H5a2 2 0 0 1-2-2v-3"/><path d="M16 21h3a2 2 0 0 0 2-2v-3"/></svg>';
function button(cls, html, label) {
var b = doc.createElement('button');
b.type = 'button';
b.className = cls;
b.innerHTML = html;
if (label) b.setAttribute('aria-label', label);
return b;
}
function attach(o) {
if (!o || !o.wrap || !o.button || !global.SkriblImmersive) return null;
var wrap = o.wrap, carry = o.carry || [];
wrap.classList.add('watch-full');
var band = doc.createElement('div');
band.className = 'player-bar watch-band';
var row = doc.createElement('div');
row.className = 'watch-row';
var play = button('player-btn primary watch-play', PLAY, 'Play');
row.appendChild(play);
var exit = button('player-btn full-exit watch-exit', CLOSE, 'Leave full screen');
var homes = [];
var fade = global.SkriblChromeFade ? global.SkriblChromeFade.attach(wrap, {
tapWakes: true,
awake: function () { return o.paused() || !!band.querySelector('[aria-expanded="true"]'); }
}) : null;
var smart = global.SkriblSmartFade && o.canvas ? global.SkriblSmartFade.full(band, {
canvas: o.canvas,
photo: o.photo,
glass: '.player-btn:not(.primary), .rl-speed, .rl-repeat, .full-btn',
words: '.rl-drawn, .rl-m, .rl-skip',
also: [exit]
}) : null, was = null;
function sync() {
var running = o.playing() && !o.paused();
play.innerHTML = running ? PAUSE : PLAY;
play.setAttribute('aria-label', running ? 'Pause' : 'Play');
if (fade) fade.poke();
if (smart && running !== was) { was = running; smart.read(); }
}
function onChange(on) {
var a = doc.activeElement;
var had = a === o.button || (!on && (!a || a === doc.body || wrap.contains(a)));
o.button.setAttribute('aria-pressed', '' + on);
o.button.setAttribute('aria-label', on ? 'Leave full screen' : 'Full screen');
if (on) {
homes = carry.map(function (el) { return { el: el, parent: el.parentNode, next: el.nextSibling }; });
carry.forEach(function (el) { band.appendChild(el); });
band.appendChild(row);
wrap.appendChild(band);
wrap.appendChild(exit);
sync();
if (fade) fade.start();
} else {
if (fade) fade.stop();
homes.reverse().forEach(function (h) { h.parent.insertBefore(h.el, h.next); });
homes = [];
if (band.parentNode) band.parentNode.removeChild(band);
if (exit.parentNode) exit.parentNode.removeChild(exit);
}
o.fit(on);
if (smart) { was = null; smart[on ? 'start' : 'stop'](); }
if (had) o.button.focus({ preventScroll: true });
}
var full = global.SkriblImmersive.attach(wrap, { onChange: onChange });
o.button.addEventListener('click', full.toggle);
exit.addEventListener('click', full.close);
play.addEventListener('click', function () {
if (!o.playing()) o.play();
else if (o.paused()) o.resume();
else o.pause();
sync();
});
wrap.addEventListener('pointerdown', function (e) {
if (!full.isOn() || o.playing() || band.contains(e.target) || exit.contains(e.target)) return;
e.preventDefault();
e.stopPropagation();
}, true);
new MutationObserver(function () { if (full.isOn()) sync(); })
.observe(doc.body, { attributes: true, attributeFilter: ['class'] });
return { isOn: full.isOn, close: full.close };
}
function makeButton() {
var b = button('full-btn', EXPAND, 'Full screen');
b.setAttribute('aria-pressed', 'false');
return b;
}
global.SkriblWatchFull = { attach: attach, makeButton: makeButton };
})(window);
