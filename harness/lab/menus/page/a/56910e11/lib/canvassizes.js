
(function (global) {
'use strict';
var TARGET_PX = 500000;
function make(id, label, wr, hr) {
var k = Math.max(1, Math.round(Math.sqrt(TARGET_PX / (wr * hr))));
return { id: id, label: label, w: wr * k, h: hr * k, wr: wr, hr: hr };
}
var SIZES = [
make('classic', '4:3', 4, 3),
make('wide', '16:9', 16, 9),
make('square', '1:1', 1, 1),
make('tall', '9:16', 9, 16)
];
function idFor(w, h) {
for (var i = 0; i < SIZES.length; i++) {
if (SIZES[i].w === w && SIZES[i].h === h) return SIZES[i].id;
}
return 'custom';
}
function byId(id) {
for (var i = 0; i < SIZES.length; i++) if (SIZES[i].id === id) return SIZES[i];
return null;
}
function nearest(w, h) {
if (!w || !h) return SIZES[0];
var r = w / h, best = SIZES[0], bestErr = Infinity;
for (var i = 0; i < SIZES.length; i++) {
var err = Math.abs(Math.log(r / (SIZES[i].w / SIZES[i].h)));
if (err < bestErr) { bestErr = err; best = SIZES[i]; }
}
return best;
}
function bestFor(availW, availH) {
if (!(availW > 0 && availH > 0)) return SIZES[0];
var best = SIZES[0], bestScale = -1;
for (var i = 0; i < SIZES.length; i++) {
var s = Math.min(1, availW / SIZES[i].w, availH / SIZES[i].h);
if (s > bestScale + 1e-9) { best = SIZES[i]; bestScale = s; }
}
return best;
}
global.SkriblCanvasSizes = {
SIZES: SIZES,
DEFAULT: SIZES[0],
idFor: idFor,
byId: byId,
nearest: nearest,
bestFor: bestFor
};
})(window);
