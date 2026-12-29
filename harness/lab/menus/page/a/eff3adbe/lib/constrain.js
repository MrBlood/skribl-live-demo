
(function () {
'use strict';
var STEP = Math.PI / 4;
function snap(ax, ay, x, y) {
var dx = x - ax, dy = y - ay;
var len = Math.sqrt(dx * dx + dy * dy);
if (!(len > 0)) return { x: x, y: y };
var a = Math.round(Math.atan2(dy, dx) / STEP) * STEP;
return { x: ax + Math.cos(a) * len, y: ay + Math.sin(a) * len };
}
function apply(anchor, pos, active) {
if (!active || !anchor) return pos;
return snap(anchor.x, anchor.y, pos.x, pos.y);
}
var api = { STEP: STEP, snap: snap, apply: apply };
if (typeof window !== 'undefined') window.SkriblConstrain = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
