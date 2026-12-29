
(function (global) {
'use strict';
var KEY = 'skribl_grid_density';
var DENSITY = { fine: 12, medium: 8, coarse: 5 };
var density = 'medium';
try {
var savedD = localStorage.getItem(KEY);
if (Object.prototype.hasOwnProperty.call(DENSITY, savedD)) density = savedD;
} catch (e) {}
function skriblGrid(canvasEl, overlayEl) {
if (!canvasEl || !overlayEl) return { sync: function () {} };
function draw(w, h) {
var dpr = Math.max(1, Math.min(3, global.devicePixelRatio || 1));
var W = Math.round(w * dpr), H = Math.round(h * dpr);
if (!W || !H) return;
if (overlayEl.width !== W || overlayEl.height !== H) {
overlayEl.width = W; overlayEl.height = H;
}
var c = overlayEl.getContext('2d');
c.clearRect(0, 0, W, H);
var majors = api.majors();
var cols, rows;
if (W >= H) { cols = majors; rows = Math.max(1, Math.round(majors * H / W)); }
else        { rows = majors; cols = Math.max(1, Math.round(majors * W / H)); }
var line = Math.max(1, Math.round(dpr));
var ink = '';
try { ink = getComputedStyle(overlayEl).getPropertyValue('--on-canvas-grid-rgb').trim(); } catch (e) {}
if (!/^\d+\s*,\s*\d+\s*,\s*\d+$/.test(ink)) ink = '255,255,255';
paint(cols * 2, rows * 2, 'rgba(' + ink + ',.10)');
paint(cols, rows, 'rgba(' + ink + ',.26)');
function paint(nx, ny, colour) {
c.fillStyle = colour;
var spanX = Math.max(1, W - line), spanY = Math.max(1, H - line);
for (var i = 0; i <= nx; i++) c.fillRect(Math.round(i * spanX / nx), 0, line, H);
for (var j = 0; j <= ny; j++) c.fillRect(0, Math.round(j * spanY / ny), W, line);
}
}
function sync() {
var b = parseFloat(getComputedStyle(canvasEl).borderTopWidth) || 0;
var w = Math.max(0, canvasEl.offsetWidth - 2 * b);
var h = Math.max(0, canvasEl.offsetHeight - 2 * b);
overlayEl.style.left = (canvasEl.offsetLeft + b) + 'px';
overlayEl.style.top = (canvasEl.offsetTop + b) + 'px';
overlayEl.style.width = w + 'px';
overlayEl.style.height = h + 'px';
draw(w, h);
}
return { sync: sync };
}
var api = {
DENSITIES: Object.keys(DENSITY),
majors: function () { return DENSITY[density]; },
density: function () { return density; },
setDensity: function (name) {
if (!Object.prototype.hasOwnProperty.call(DENSITY, name)) return density;
density = name;
try { localStorage.setItem(KEY, density); } catch (e) {}
return density;
},
wireDensity: function (isOnFn, repaintFn) {
var seg = document.getElementById('gridDensitySeg');
var group = document.getElementById('gridDensityGroup');
if (!seg) return function () {};
function render() {
var btns = seg.querySelectorAll('[data-density]');
for (var i = 0; i < btns.length; i++) {
btns[i].classList.toggle('on', btns[i].getAttribute('data-density') === density);
}
if (group) group.hidden = !isOnFn();
}
seg.addEventListener('click', function (e) {
var b = e.target.closest ? e.target.closest('[data-density]') : null;
if (!b || !seg.contains(b)) return;
api.setDensity(b.getAttribute('data-density'));
render();
repaintFn();
});
render();
return render;
}
};
global.skriblGrid = skriblGrid;
global.SkriblGrid = api;
})(window);
