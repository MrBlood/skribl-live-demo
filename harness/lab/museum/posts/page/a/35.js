
(function () {
'use strict';
var MIN_POINTS = 1500;
var MAX_BYTES = 64 * 1024 * 1024;
function store() {
return { map: new Map(), bytes: 0, closed: false };
}
function captureSize(backW, backH, dispW, dispH) {
var w = Math.max(1, Math.min(Math.round(backW), Math.round(dispW || backW)));
var h = Math.max(1, Math.round(w * (backH / backW)));
return { w: w, h: h };
}
function wants(s, pointCount, w, h) {
return !!s && !s.closed && pointCount >= MIN_POINTS
&& s.bytes + w * h * 4 <= MAX_BYTES;
}
function capture(s, key, srcCanvas, w, h) {
if (!s || s.closed) return null;
try {
var cv = document.createElement('canvas');
cv.width = w; cv.height = h;
var c = cv.getContext('2d');
if (!c) throw new Error('no 2d context');
c.drawImage(srcCanvas, 0, 0, w, h);
s.map.set(key, cv);
s.bytes += w * h * 4;
return cv;
} catch (e) {
s.closed = true;
return null;
}
}
function get(s, key) {
return (s && s.map.get(key)) || null;
}
window.SkriblFrameBitmap = {
MIN_POINTS: MIN_POINTS,
MAX_BYTES: MAX_BYTES,
store: store,
captureSize: captureSize,
wants: wants,
capture: capture,
get: get
};
})();
