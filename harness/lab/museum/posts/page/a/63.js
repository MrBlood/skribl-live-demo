
(function () {
'use strict';
var LOOP_SECONDS = 20;
var MAX_LOOP_SECONDS = window.SKRIBL_TUNE ? LOOP_SECONDS : 600;
var MIN_LOOP_SECONDS = 0.5;
function num(v, fallback) {
v = Number(v);
return Number.isFinite(v) ? v : fallback;
}
function setHandle(state, which, time, mode) {
state = state || {};
var duration = num(state.duration, 0);
var start = num(state.start, 0);
var end = num(state.end, duration);
var t = num(time, 0);
var slide = (mode === 'slide');
if (!(duration > 0)) return { start: start, end: end };
if (which === 'start') {
start = Math.max(0, Math.min(t, end - MIN_LOOP_SECONDS));
if (end - start > MAX_LOOP_SECONDS) {
if (slide) end = start + MAX_LOOP_SECONDS;
else start = end - MAX_LOOP_SECONDS;
}
} else {
end = Math.min(duration, Math.max(t, start + MIN_LOOP_SECONDS));
if (end - start > MAX_LOOP_SECONDS) {
if (slide) start = end - MAX_LOOP_SECONDS;
else end = start + MAX_LOOP_SECONDS;
}
}
return { start: start, end: end };
}
function loopLength(seconds, duration) {
var d = num(duration, 0);
var s = num(seconds, 0);
if (!(d > 0)) return 0;
var minLength = Math.min(MIN_LOOP_SECONDS, d);
return Math.min(MAX_LOOP_SECONDS, d, Math.max(minLength, Math.min(s, d)));
}
function long(seconds) { return seconds > LOOP_SECONDS + 0.01; }
window.SkriblLoopTrim = {
setHandle: setHandle,
loopLength: loopLength,
long: long,
LOOP_SECONDS: LOOP_SECONDS,
MAX_LOOP_SECONDS: MAX_LOOP_SECONDS,
MIN_LOOP_SECONDS: MIN_LOOP_SECONDS
};
}());
