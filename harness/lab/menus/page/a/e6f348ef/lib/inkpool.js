
(function () {
'use strict';
var REST = 0.12;
var STEP = 0.35;
var hooks = null, timer = null, restFrom = 0, restAt = null, restW = 0, restColor = null;
function darken(c, k) {
var f = function (v) { return Math.max(0, Math.min(255, Math.round(v * (1 - k)))); };
var m = /^#([0-9a-f]{6})$/i.exec(c || '');
if (m) {
var h = m[1], out = '#';
for (var i = 0; i < 3; i++) out += ('0' + f(parseInt(h.slice(i * 2, i * 2 + 2), 16)).toString(16)).slice(-2);
return out;
}
m = /^rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*(?:,\s*([\d.]+)\s*)?\)$/.exec(c || '');
if (m) return 'rgba(' + f(+m[1]) + ', ' + f(+m[2]) + ', ' + f(+m[3]) + ', ' + (m[4] === undefined ? 1 : +m[4]) + ')';
return c;
}
function tick() {
if (!hooks) return;
if (hooks.live && !hooks.live()) { end(); return; }
var B = window.SkriblBrush;
if (!B || B.name() !== 'ink') return;
var r = (performance.now() - restFrom) / 1000 - REST;
if (r <= 0) return;
var last = hooks.last();
if (!last) return;
if (!restAt) { restAt = { x: last.x, y: last.y }; restW = B.inkRest(last.size); restColor = last.color; }
var s = B.ink(), size = s.pool / 10;
var f = 1 + (size - 1) * (1 - Math.exp(-r / B.tau(s.rate))), w = restW * f;
if (w - last.size < STEP) return;
var deep = s.deepen / 100 * (f - 1) / Math.max(0.01, size - 1);
var a = hooks.count() * 2.399, j = w * 0.07;
var pt = { x: restAt.x + Math.cos(a) * j, y: restAt.y + Math.sin(a) * j, size: w, color: darken(restColor, 0.45 * deep) };
hooks.add(pt);
B.inkFollow(w);
}
function begin(h) {
end();
if (!window.SkriblBrush || window.SkriblBrush.name() !== 'ink' || !h) return;
hooks = h; restFrom = performance.now(); restAt = null;
timer = setInterval(tick, 40);
}
function moved() { restFrom = performance.now(); restAt = null; }
function end() {
if (timer) clearInterval(timer);
timer = null; hooks = null; restAt = null;
}
var api = { begin: begin, moved: moved, end: end, darken: darken, REST: REST };
if (typeof window !== 'undefined') window.SkriblInkPool = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
