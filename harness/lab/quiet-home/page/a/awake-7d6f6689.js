
(function (global) {
'use strict';
var doc = global.document, phone = global.navigator.wakeLock, all = [], touched = Date.now(), held, asking, no, tick;
if (!phone || global.SkriblAwake) return;
function ask() {
if (held || asking || no || doc.hidden) return;
asking = true;
phone.request('screen').then(function (lock) {
asking = false;
held = lock;
lock.onrelease = function () { if (held === lock) { held = null; no = !doc.hidden; } };
look();
}, function () { asking = false; no = !doc.hidden; });
}
function look() {
var on, alone = Date.now() - touched > 6e5, lock = held;
all = all.filter(function (w) {
var s = w.me.state(), at = s.elapsedMs || 0;
if (s.state !== 'playing' && (s.failed || s.loaded !== false)) return s.state === 'held';
if (w.at >= 0 && at !== w.at && w.way >= 0) w.way = at > w.at ? 1 : -1;
w.at = at;
on = on || !alone || w.way > 0;
return true;
});
if (on) ask(); else if (lock) { held = null; lock.release(); }
global.clearTimeout(tick);
if (all.length) tick = global.setTimeout(look, 250);
}
['pointerup', 'touchend', 'click', 'keydown'].forEach(function (e) {
global.addEventListener(e, function () {
touched = Date.now();
no = false;
all.forEach(function (w) { w.at = -1; w.way = 0; });
global.setTimeout(look);
}, true);
});
global.SkriblAwake = function (me) {
all = all.filter(function (w) { return w.me !== me; });
all.push({ me: me, at: -1, way: 0 });
ask();
global.clearTimeout(tick);
tick = global.setTimeout(look);
};
if (global.SkriblInline) global.SkriblInline.players().forEach(function (p) { if (!p.ambient && p.state().state === 'playing') global.SkriblAwake(p); });
[['playerPlayBtn', 'playerProgress'], ['playBtn', 'playScrub'], ['play', 'flipProgress']].forEach(function (n) {
var play = doc.getElementById(n[0]), bar = doc.getElementById(n[1]);
if (!play || !bar) return;
var page = { state: function () {
return { state: !/Pause|Stop/.test(play.getAttribute('aria-label')) ? '' : doc.body.classList.contains('playback-paused') ? 'held' : 'playing',
elapsedMs: +bar.getAttribute('aria-valuenow') };
} };
function pressed() { if (page.state().state) global.SkriblAwake(page); }
new MutationObserver(pressed).observe(play, { attributes: true, attributeFilter: ['aria-label'] });
pressed();
});
})(window);
