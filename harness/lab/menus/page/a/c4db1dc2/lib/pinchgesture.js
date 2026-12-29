
(function () {
'use strict';
function pinchPair(e, ids) {
if (!ids || !e || !e.touches) return null;
var a = null, b = null;
for (var i = 0; i < e.touches.length; i++) {
var t = e.touches[i];
if (t.identifier === ids[0]) a = t;
else if (t.identifier === ids[1]) b = t;
}
return (a && b) ? [a, b] : null;
}
function ownTouches(e) {
if (!e) return null;
if (e.targetTouches && e.targetTouches.length >= 2) return e.targetTouches;
return e.touches || null;
}
var api = { pair: pinchPair, own: ownTouches };
if (typeof window !== 'undefined') window.SkriblPinch = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
