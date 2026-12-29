
(function () {
'use strict';
var PREVIEW_SPAN = 120;
function radiusText(v) {
return (+v || 0) > 0 ? String(+v) : 'Sharp';
}
function attach(pop, close) {
if (!pop) return;
var grip = pop.querySelector('.pop-grip');
var seg = pop.querySelector('#shapeSeg');
var sides = pop.querySelector('#shapeSides');
var radius = pop.querySelector('#shapeRadius');
var radiusOut = pop.querySelector('#shapeRadiusOut');
var box = pop.querySelector('.shape-preview');
var line = box && box.querySelector('polyline');
close = close || function () { pop.hidden = true; };
function kind() {
var on = seg && seg.querySelector('[data-shape][aria-pressed="true"]');
return on ? on.getAttribute('data-shape') : 'line';
}
function draw() {
if (radiusOut && radius) radiusOut.textContent = radiusText(radius.value);
if (!box || !line || !window.SkriblShapes) return;
var k = kind();
box.hidden = !window.SkriblShapes.hasKnob(k, 'radius');
if (box.hidden) return;
var s = 48 / PREVIEW_SPAN;
var a = k === 'rect' ? { x: 4, y: 14 } : { x: 8, y: 8 };
var b = k === 'rect' ? { x: 60, y: 50 } : { x: 56, y: 56 };
var pts = window.SkriblShapes.points(k, a, b, {
sides: sides ? +sides.value : 5,
radius: (radius ? +radius.value : 0) * s
});
line.setAttribute('points', pts.map(function (p) {
return p.x.toFixed(1) + ',' + p.y.toFixed(1);
}).join(' '));
}
function soon() { requestAnimationFrame(draw); }
if (sides) sides.addEventListener('input', soon);
if (radius) radius.addEventListener('input', soon);
if (seg) seg.addEventListener('click', soon);
new MutationObserver(function () { if (!pop.hidden) soon(); })
.observe(pop, { attributes: true, attributeFilter: ['hidden'] });
soon();
if (!grip) return;
var pid = null, sy = 0, done = false;
grip.addEventListener('pointerdown', function (e) {
e.preventDefault();
e.stopPropagation();
pid = e.pointerId; sy = e.clientY; done = false;
try { grip.setPointerCapture(e.pointerId); } catch (err) {}
});
grip.addEventListener('pointermove', function (e) {
if (e.pointerId !== pid || done) return;
if (e.clientY - sy > 24) { done = true; close(); }
});
grip.addEventListener('pointerup', function (e) {
if (e.pointerId !== pid) return;
pid = null;
if (!done) close();
});
grip.addEventListener('pointercancel', function (e) {
if (e.pointerId === pid) pid = null;
});
}
window.SkriblShapeCard = { attach: attach, radiusText: radiusText };
}());
