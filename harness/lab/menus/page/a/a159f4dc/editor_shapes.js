
let shapeKind = 'line';
let _shapeAnchor = null, _shapeBase = null, _shapeStartT = 0;
function _shapeCaptureBase() {
const { width: cw, height: ch } = getCanvasLogicalSize();
const c = document.createElement('canvas');
c.width = cw; c.height = ch;
c.getContext('2d').drawImage(canvas, 0, 0, cw, ch);
_shapeBase = c;
}
function _shapeRestoreBase() {
if (!_shapeBase) return;
const { width: cw, height: ch } = getCanvasLogicalSize();
ctx.save();
ctx.globalCompositeOperation = 'source-over';
ctx.globalAlpha = 1;
ctx.clearRect(0, 0, cw, ch);
ctx.drawImage(_shapeBase, 0, 0, cw, ch);
ctx.restore();
}
function _shapePreview(pos, square) {
if (!_shapeAnchor || typeof SkriblShapes === 'undefined') return;
_shapeRestoreBase();
const pts = SkriblShapes.points(shapeKind, _shapeAnchor, pos,
{ square: square, sides: shapeSides, radius: shapeRadius });
if (pts.length < 2) return;
const erase = false;
const drawColor = penColorFor(color);
for (let i = 1; i < pts.length; i++) {
drawLine(pts[i - 1].x, pts[i - 1].y, pts[i].x, pts[i].y, drawColor, size, erase);
}
}
function _shapeCommit(pos, square) {
if (!_shapeAnchor || typeof SkriblShapes === 'undefined') return;
const pts = SkriblShapes.points(shapeKind, _shapeAnchor, pos,
{ square: square, sides: shapeSides, radius: shapeRadius });
if (pts.length < 2) { _shapeAnchor = null; _shapeBase = null; return; }
const drawColor = penColorFor(color);
const endT = recording ? Date.now() - startTime : 0;
const span = Math.max(1, endT - _shapeStartT);
currentStroke = [];
for (let i = 0; i < pts.length; i++) {
currentStroke.push({
x: pts[i].x, y: pts[i].y, color: drawColor, size: size,
t: _shapeStartT + Math.round(span * (i / (pts.length - 1))),
...(i === 0 ? { start: true } : {}), erase: false
});
}
_shapeRestoreBase();
for (let i = 1; i < pts.length; i++) {
drawLine(pts[i - 1].x, pts[i - 1].y, pts[i].x, pts[i].y, drawColor, size, false);
}
_shapeAnchor = null; _shapeBase = null;
hasContent = true;
}
window.SkriblShapeTool = {
begin: function (pos, t) {
_shapeAnchor = { x: pos.x, y: pos.y };
_shapeStartT = t;
_shapeCaptureBase();
},
preview: function (pos, square) { _shapePreview(pos, square); },
commit: function (pos, square) { _shapeCommit(pos || _shapeAnchor, square); },
};
const shapeSeg = document.getElementById('shapeSeg');
if (shapeSeg && window.SkriblShapes) {
shapeSeg.addEventListener('click', (e) => {
const b = e.target.closest('[data-shape]');
if (!b || !shapeSeg.contains(b)) return;
const kind = b.getAttribute('data-shape');
if (SkriblShapes.KINDS.indexOf(kind) === -1 && !(kind === 'text' && window.SkriblText)) return;
shapeKind = kind;
shapeSeg.querySelectorAll('[data-shape]').forEach(x => {
const on = x === b;
x.classList.toggle('active', on);
x.setAttribute('aria-pressed', String(on));
});
setTool('shape');
syncShapeKnobs();
const pop = document.getElementById('shapePop');
if (pop && !window.SkriblShapes.knobs(kind).length) pop.hidden = true;
if (kind === 'text' && window.SkriblText) window.SkriblText.start();
});
attachSegSlider(shapeSeg);
}
let shapeSides = 5, shapeRadius = 0;
function syncShapeKnobs() {
const sidesRow = document.getElementById('shapeSidesRow');
const radiusRow = document.getElementById('shapeRadiusRow');
if (sidesRow) sidesRow.hidden = !window.SkriblShapes.hasKnob(shapeKind, 'sides');
if (radiusRow) radiusRow.hidden = !window.SkriblShapes.hasKnob(shapeKind, 'radius');
}
(function shapeKnobs() {
const sides = document.getElementById('shapeSides');
const sidesOut = document.getElementById('shapeSidesOut');
const radius = document.getElementById('shapeRadius');
const radiusOut = document.getElementById('shapeRadiusOut');
if (sides) {
sides.value = String(shapeSides);
if (sidesOut) sidesOut.textContent = String(shapeSides);
sides.addEventListener('input', () => {
shapeSides = Math.max(3, Math.min(12, parseInt(sides.value, 10) || 3));
if (sidesOut) sidesOut.textContent = String(shapeSides);
});
}
if (radius) {
radius.value = String(shapeRadius);
const rt = v => window.SkriblShapeCard ? window.SkriblShapeCard.radiusText(v) : String(v);
if (radiusOut) radiusOut.textContent = rt(shapeRadius);
radius.addEventListener('input', () => {
shapeRadius = Math.max(0, parseInt(radius.value, 10) || 0);
if (radiusOut) radiusOut.textContent = rt(shapeRadius);
});
}
syncShapeKnobs();
})();
const mirrorSeg = document.getElementById('mirrorSeg');
if (mirrorSeg && window.SkriblMirror) {
window.SkriblMirror.create({ seg: mirrorSeg });
}
