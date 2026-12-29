
(function () {
'use strict';
var SAME_PRESS_MS = 250;
function now() { return (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now(); }
function touchOf(e, down) {
var list = e.changedTouches, best = null, d = Infinity;
for (var i = 0; list && i < list.length; i++) {
var t = list[i], dd = Math.abs(t.clientX - down.clientX) + Math.abs(t.clientY - down.clientY);
if (dd < d) { d = dd; best = t; }
}
return best ? best.identifier : null;
}
function listed(e, id) {
for (var i = 0; e.touches && i < e.touches.length; i++) if (e.touches[i].identifier === id) return true;
return false;
}
function watch(surface, o) {
var refused = null, pressed = null, at = 0;
var mine = null;
function gone(e) {
var own = o.owner();
if (own == null || !mine || mine.pointer !== own) return own != null && e.touches && e.touches.length === 1 ? 'count' : false;
return listed(e, mine.touch) ? false : 'touch';
}
surface.addEventListener('pointerdown', function (e) {
var own = o.owner();
refused = (own != null && e.pointerId !== own && e.pointerType === 'touch') ? e : null;
pressed = e.pointerType === 'touch' ? e : null;
at = now();
}, true);
surface.addEventListener('touchstart', function (e) {
var down = refused, press = pressed;
refused = null; pressed = null;
if (!press || now() - at > SAME_PRESS_MS) return;
var own = o.owner();
if (down && own != null && own !== down.pointerId && gone(e)) {
o.end();
o.down(down);
own = o.owner();
}
if (own != null && own === press.pointerId) mine = { pointer: own, touch: touchOf(e, press) };
}, { capture: true, passive: true });
function lifted(e) { if (gone(e) === 'touch') o.end(); }
window.addEventListener('touchend', lifted, true);
window.addEventListener('touchcancel', lifted, true);
}
var api = { watch: watch };
if (typeof window !== 'undefined') window.SkriblLostLift = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
