
(function (global) {
'use strict';
var CARD_W = 1200, CARD_H = 630;
var PAD = 54;
var FOOTER = 84;
var AREA_W = CARD_W - PAD * 2;
var AREA_H = CARD_H - PAD - FOOTER;
function drawingRect(w, h) {
if (!(w > 0 && h > 0)) return { x: PAD, y: PAD, w: AREA_W, h: AREA_H };
var scale = Math.min(AREA_W / w, AREA_H / h);
var dw = Math.round(w * scale), dh = Math.round(h * scale);
return { x: Math.round((CARD_W - dw) / 2),
y: Math.round((CARD_H - FOOTER - dh) / 2),
w: dw, h: dh };
}
function band() {
var y = (CARD_H - FOOTER - AREA_H) / 2;
return { top: y / CARD_H, height: AREA_H / CARD_H,
scale: CARD_H / AREA_H, offset: y / AREA_H,
aspect: CARD_W / AREA_H };
}
var PLATE_R = 18;
var PLATE_LW = 2;
var api = { CARD_W: CARD_W, CARD_H: CARD_H, PAD: PAD, FOOTER: FOOTER,
AREA_W: AREA_W, AREA_H: AREA_H,
PLATE_R: PLATE_R, PLATE_LW: PLATE_LW,
drawingRect: drawingRect, band: band };
if (typeof window !== 'undefined') window.SkriblShareCard = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : this);
