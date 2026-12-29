
(function () {
'use strict';
var CANON = ['cover', 'contain', 'stretch'];
var ALIAS = { fill: 'stretch' };
function normalise(fit) {
var f = String(fit == null ? '' : fit).trim().toLowerCase();
if (ALIAS[f]) f = ALIAS[f];
return CANON.indexOf(f) === -1 ? 'cover' : f;
}
function rect(iw, ih, cw, ch, opts) {
opts = opts || {};
iw = Number(iw); ih = Number(ih); cw = Number(cw); ch = Number(ch);
if (!(iw > 0) || !(ih > 0) || !(cw > 0) || !(ch > 0)) {
return { x: 0, y: 0, w: cw > 0 ? cw : 0, h: ch > 0 ? ch : 0 };
}
var fit = normalise(opts.fit);
if (fit === 'stretch') return { x: 0, y: 0, w: cw, h: ch };
var scale;
if (fit === 'contain') {
scale = Math.min(cw / iw, ch / ih);
} else {
var z = Number(opts.zoom);
if (!Number.isFinite(z) || z <= 0) z = 1;
scale = Math.max(cw / iw, ch / ih) * z;
}
var w = iw * scale, h = ih * scale;
var fx = 0.5, fy = 0.5;
if (fit === 'cover') {
var ox = Number(opts.offX), oy = Number(opts.offY);
if (Number.isFinite(ox)) fx = ox;
if (Number.isFinite(oy)) fy = oy;
}
return { x: (cw - w) * fx, y: (ch - h) * fy, w: w, h: h };
}
window.SkriblPhotoFit = { rect: rect, normalise: normalise, FITS: CANON.slice() };
}());
