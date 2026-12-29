
function skriblPostHeaders(){
const h = {'Content-Type':'application/json'};
if (window.SKRIBL_CSRF_TOKEN) { h['X-Skribl-CSRF'] = window.SKRIBL_CSRF_TOKEN; }
return h;
}
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
const canvasWrap = document.querySelector('.canvas-wrap');
const canvasArea = document.querySelector('.canvas-area') || (canvasWrap && canvasWrap.parentElement);
const toolSlider = document.getElementById('toolSlider');
const eraserCursor = document.createElement('div');
eraserCursor.id = 'eraserCursor';
eraserCursor.style.cssText = `
  position: absolute;
  border: 2px solid rgba(255,255,255,0.6);
  border-radius: 50%;
  pointer-events: none;
  display: none;
  transform: translate(-50%, -50%);
  z-index: 10;
  box-shadow: 0 0 0 1px rgba(0,0,0,0.3);
`;
canvasWrap.appendChild(eraserCursor);
const shapeCursor = document.createElement('div');
shapeCursor.id = 'shapeCursor';
shapeCursor.style.cssText = `
  position: absolute;
  pointer-events: none;
  display: none;
  transform: translate(14px, 14px);
  z-index: 11;
  opacity: .85;
`;
canvasWrap.appendChild(shapeCursor);
const _SHAPE_GLYPH = {
line:    '<line x1="3" y1="15" x2="15" y2="3"/>',
rect:    '<rect x="3" y="4.5" width="12" height="9" rx="1.5"/>',
ellipse: '<ellipse cx="9" cy="9" rx="6.5" ry="5"/>',
poly:    '<path d="M9 3l6 4.4-2.3 7H5.3L3 7.4z"/>'
};
function updateShapeCursor(x, y) {
const kind = (typeof shapeKind !== 'undefined') ? shapeKind : 'line';
shapeCursor.innerHTML =
'<svg aria-hidden="true" width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="#fff" ' +
'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" ' +
'style="filter:drop-shadow(0 1px 2px rgba(0,0,0,.8))">' +
(_SHAPE_GLYPH[kind] || _SHAPE_GLYPH.line) + '</svg>';
shapeCursor.style.left = x + 'px';
shapeCursor.style.top = y + 'px';
}
let bgColor = window.SkriblCanvasGround ? SkriblCanvasGround.first : '#0d0f14';
let bgGrain = '';
function grainOf(bg) { const g = bg && bg.grain; return typeof g === 'string' ? g.slice(0, 24) : ''; }
function layGrain() {
layWater();
if (typeof padWaterKick === 'function') padWaterKick();
if (!window.SkriblGrain) return;
const lg = getCanvasLogicalSize();
SkriblGrain.lay(canvas, bgGrain, lg.width, lg.height, bgColor);
}
let water = null;
function layWater() { if (window.SkriblWatercolor) SkriblWatercolor.layer(canvas, water, getCanvasLogicalSize()); }
function drawWater() { if (window.SkriblWatercolor) SkriblWatercolor.paint(canvas, water, getCanvasLogicalSize()); }
function waterFor(list, tl) {
const W = window.SkriblWatercolor, lg = getCanvasLogicalSize(), o = { w: Math.round(lg.width), h: Math.round(lg.height), paper: bgGrain || '', ground: bgColor, rate: () => replayRate };
return W && W.has(list) ? (tl && W.helper(list, o, tl)) || W.track(list, o) : null;
}
function waterHold(tl, ms, on) { const h = SkriblWatercolor.hold(tl, ms, replayRate); if (h < ms) on((ms - h) / replayRate); return h; }
function waterStep(tl, i, ms) { if (tl.water) { SkriblWatercolor.follow(tl, i, ms); drawWater(); } }
function pageWo() { const s = getCanvasLogicalSize(); return { w: Math.round(s.width), h: Math.round(s.height), paper: bgGrain || '', ground: bgColor }; }
function waterEnd(tl) { if (!tl || !tl.water) return true; const d = SkriblWatercolor.finish(tl); drawWater(); return d; }
let photoBg = null;
let photoFit = 'cover';
let photoEnabled = true;
let musicEnabled = true;
let photoOpacityVal_ = 1;
let photoBlur_ = 0;
let photoOffsetX = 0.5, photoOffsetY = 0.5;
let photoZoom = 1;
let repositioning = false;
function getCanvasLogicalSize() {
const r = canvasRatio();
return { width: canvas.width / r, height: canvas.height / r };
}
let canvasGrowth = 1;
let _canvasRatio = 0;
function canvasRatio() { return _canvasRatio || (window.devicePixelRatio || 1) * canvasGrowth; }
const CANVAS_RATIO_MAX = 3;
function drawingPixelSize() {
const dpr = window.devicePixelRatio || 1;
return { w: Math.round(authoredW * dpr), h: Math.round(authoredH * dpr), dpr: dpr };
}
function drawingPixels() {
const px = drawingPixelSize();
if (canvas.width === px.w && canvas.height === px.h) return canvas;
const c = document.createElement('canvas');
c.width = Math.max(1, px.w); c.height = Math.max(1, px.h);
const x = c.getContext('2d');
x.imageSmoothingQuality = 'high';
x.drawImage(canvas, 0, 0, c.width, c.height);
return c;
}
let authoredW = 0, authoredH = 0;
function establishEditorCanvas(w, h) {
const r = _canvasRatio = (window.devicePixelRatio || 1) * canvasGrowth;
authoredW = Math.max(1, Math.round(w));
authoredH = Math.max(1, Math.round(h));
canvas.width = Math.round(authoredW * r);
canvas.height = Math.round(authoredH * r);
ctx.setTransform(1, 0, 0, 1, 0, 0);
ctx.scale(r, r);
}
let _growWant = 1, _growTimer = 0, _grownOnce = false;
function canvasBusy() {
return drawing || playing || pinching || repositioning || pickingColor
|| !!(window.SkriblSelectTool && SkriblSelectTool.hasSelection());
}
function grownTo(g) {
const r = (window.devicePixelRatio || 1) * g;
return Math.round(authoredW * r) === canvas.width && Math.round(authoredH * r) === canvas.height;
}
function growCanvasNow(g) {
const keep = unrecordedInk || !baseReadyNow();
let old = null;
if (keep && canvas.width && canvas.height) {
old = document.createElement('canvas');
old.width = canvas.width; old.height = canvas.height;
old.getContext('2d').drawImage(canvas, 0, 0);
}
canvasGrowth = g;
establishEditorCanvas(authoredW, authoredH);
if (old) {
ctx.save();
ctx.setTransform(1, 0, 0, 1, 0, 0);
ctx.imageSmoothingQuality = 'high';
ctx.drawImage(old, 0, 0, canvas.width, canvas.height);
ctx.restore();
} else if (strokes.length || preRecordSnapshot) {
clearAndRestore(() => paintStrokesStatic(strokes));
}
layoutEditorCanvas();
}
function growCanvasWhenStill() {
clearTimeout(_growTimer);
_growTimer = 0;
if (grownTo(_growWant)) return;
if (canvasBusy()) { _growTimer = setTimeout(growCanvasWhenStill, 250); return; }
_grownOnce = true;
growCanvasNow(_growWant);
}
function wantCanvasGrowth(g) {
_growWant = g;
clearTimeout(_growTimer);
_growTimer = 0;
if (grownTo(g)) return;
_growTimer = setTimeout(growCanvasWhenStill, _grownOnce ? 150 : 0);
}
function layoutEditorCanvas() {
if (!authoredW || !authoredH || document.body.classList.contains('player-mode')) return;
if (window._skriblFullFit?.()) return;
const areaEl = canvasArea || canvasWrap.parentElement || canvasWrap;
if (canvasArea && window.SkriblChromeFit && SkriblChromeFit.span) SkriblChromeFit.span(canvasArea);
canvasWrap.style.height = '0px';
const aside = window._skriblDrawersAside ? _skriblDrawersAside() : null;
const area = areaEl.getBoundingClientRect();
const cs = getComputedStyle(areaEl);
const padX = parseFloat(cs.paddingLeft || 0) + parseFloat(cs.paddingRight || 0);
const padY = parseFloat(cs.paddingTop || 0) + parseFloat(cs.paddingBottom || 0);
if (aside) aside.back();
const availW = Math.max(1, area.width - padX);
const availH = Math.max(1, area.height - padY + (aside ? aside.h : 0));
const scale = Math.min(availW / authoredW, availH / authoredH);
const dpr = window.devicePixelRatio || 1;
const g = Math.max(1, Math.min(scale, CANVAS_RATIO_MAX / dpr));
wantCanvasGrowth(g);
const own = g > 1 && g === scale && grownTo(g);
const css = (px) => Math.ceil(px / dpr * 64) / 64;
const dispW = own ? css(canvas.width) : Math.round(authoredW * scale);
const dispH = own ? css(canvas.height) : Math.round(authoredH * scale);
canvasWrap.style.width = dispW + 'px';
canvasWrap.style.height = dispH + 'px';
canvas.style.width = dispW + 'px';
canvas.style.height = dispH + 'px';
canvas.style.minHeight = '0';
canvasWrap.style.backgroundColor = bgColor;
if (window._skriblSyncPadGrid) window._skriblSyncPadGrid();
layGrain();
}
function resizeCanvas() {
if (document.body.classList.contains('player-mode') || /^#skribl=/.test(location.hash)) return;
if (!authoredW || !authoredH) {
const t = window.SkriblCanvasSizes, fit = window.SkriblChromeFit;
let d = t ? t.DEFAULT : null;
if (fit && fit.padShape) d = fit.padShape(canvasArea || canvasWrap.parentElement || canvasWrap) || d;
if (d) establishEditorCanvas(d.w, d.h);
else {
const area = (canvasArea || canvasWrap.parentElement || canvasWrap).getBoundingClientRect();
establishEditorCanvas(area.width || 320, area.height || 320);
}
if (typeof window.syncCanvasSeg === 'function') window.syncCanvasSeg();
}
layoutEditorCanvas();
}
resizeCanvas();
window.addEventListener('resize', () => {
resizeCanvas();
initToolSlider();
});
window.addEventListener('orientationchange', () => layoutEditorCanvas());
(function watchScreenRatio() {
if (!window.matchMedia) return;
const mq = window.matchMedia('(resolution: ' + (window.devicePixelRatio || 1) + 'dppx)');
const on = () => {
if (mq.removeEventListener) mq.removeEventListener('change', on); else if (mq.removeListener) mq.removeListener(on);
layoutEditorCanvas();
watchScreenRatio();
};
if (mq.addEventListener) mq.addEventListener('change', on); else if (mq.addListener) mq.addListener(on);
})();
let drawing = false;
let ZoomView = null;
let pinching = false;
let _autoArmedThisStroke = false;
let recording = false;
let playing = false;
let scrubbing = false, lastTargetMs = 0;
let playSeek = null;
let playPaused = false;
let frameIndex = 0;
let recorded = false;
let hasContent = false;
let finishedRecording = false;
let color = '#7c5cff';
let size = 5;
let tool = 'pen';
const canvasEmptyHint = document.getElementById('canvasEmptyHint');
const addTakePill = _authoringCtl('addTakePill');
function updateEmptyHint() {
if (canvasEmptyHint) canvasEmptyHint.classList.toggle('hidden', hasContent);
syncRecordBtn();
}
function syncRecordBtn() {
recordBtn.hidden = !recording && !(hasContent && !recorded);
}
function syncStateAfterHistoryChange(restoredHasContent) {
if (typeof padWaterKick === 'function') padWaterKick();
hasContent = restoredHasContent;
recorded = strokes.length > 0;
if (!recording) finishedRecording = recorded;
const showTakeControls = recorded && !recording;
playWrap.hidden = !showTakeControls;
postBtn.hidden = recording;
postBtn.disabled = !showTakeControls;
if (recorded) {
updateDrawingTimeLabels();
durationBadge.hidden = !showTakeControls;
} else {
durationBadge.hidden = true;
}
document.querySelector('.header').classList.toggle('compact', recording || recorded);
updateEmptyHint();
updateClearVisibility();
updateCanvasLockCue();
}
function updateClearVisibility() {
const clearItem = document.getElementById('clearMenuItem');
if (clearItem) clearItem.disabled = recording;
}
function updateCanvasLockCue() {
const locked = finishedRecording && !recording;
canvasWrap.classList.toggle('locked', locked);
addTakePill.hidden = !locked;
if (locked) {
canvas.style.cursor = 'not-allowed';
eraserCursor.style.display = 'none';
} else {
canvas.style.cursor = tool === 'eraser' ? 'none' : '';
}
}
let strokes = [];
let currentStroke = [];
let strokeGroups = [];
let recolors = [];
let takes = [];
let madeOverMs = 0;
let sittingFracs = null;
let startTime = null;
let lastPos = null;
let preRecordSnapshot = null;
let undoStack = [];
let redoStack = [];
let clearBackup = null;
let strokeOpacity = 1;
let smoothingAlpha = 1;
let smoothPt = null;
let lastRawPos = null;
let pickingColor = false;
let recentColors = [];
function _authoringCtl(id, tag) {
return document.getElementById(id) || document.createElement(tag || 'button');
}
const undoBtn = _authoringCtl('undoBtn');
const redoBtn = _authoringCtl('redoBtn');
undoBtn.disabled = true;
redoBtn.disabled = true;
let unrecordedInk = false;
function makeHistoryState() {
const state = {
image: null,
base: preRecordSnapshot,
strokes: strokes.slice(),
strokeGroups: strokeGroups.slice(),
recolors: recolors.slice(),
hasContent: hasContent
};
if (unrecordedInk) {
const snap = document.createElement('canvas');
snap.width = Math.max(1, canvas.width);
snap.height = Math.max(1, canvas.height);
if (canvas.width > 0 && canvas.height > 0) {
snap.getContext('2d').drawImage(canvas, 0, 0);
}
state.image = snap;
}
return state;
}
let _histRestoreSeq = 0;
function restoreHistoryState(state) {
const { width: cw, height: ch } = getCanvasLogicalSize();
const seq = ++_histRestoreSeq;
const paintOver = (baseImg) => {
ctx.save();
ctx.globalCompositeOperation = 'source-over';
ctx.globalAlpha = 1;
ctx.clearRect(0, 0, cw, ch);
if (baseImg) ctx.drawImage(baseImg, 0, 0, cw, ch);
ctx.restore();
};
unrecordedInk = !!state.image;
if (state.image) { paintOver(state.image); return; }
if (!state.base) {
paintOver(null);
paintStrokesStatic(state.strokes);
return;
}
if (_baseImgCache && _baseImgCache.src === state.base && _baseImgCache.img.complete) {
paintOver(_baseImgCache.img);
paintStrokesStatic(state.strokes);
return;
}
const img = new Image();
img.onload = () => {
_baseImgCache = { src: state.base, img };
if (seq !== _histRestoreSeq) return;
paintOver(img);
paintStrokesStatic(state.strokes);
};
img.src = state.base;
}
function getPos(e) {
const rect = canvas.getBoundingClientRect();
const src = SkriblEventPoint.at(e);
const lg = getCanvasLogicalSize();
const sx = rect.width ? lg.width / rect.width : 1;
const sy = rect.height ? lg.height / rect.height : 1;
return {
x: (src.clientX - rect.left) * sx,
y: (src.clientY - rect.top) * sy,
};
}
function penOn(c2, pen, color, s, x1, y1, x2, y2) {
if (!pen || !bgGrain || !window.SkriblGrain) return false;
const lg = getCanvasLogicalSize();
return SkriblGrain.pen(c2, bgGrain, lg.width, lg.height, pen, color, s, x1, y1, x2, y2);
}
function penTooth(pen) { return pen === 'pencil' && !!bgGrain && !!window.SkriblGrain; }
function penRun(c2, seg) {
const lg = getCanvasLogicalSize();
return SkriblGrain.pencilRun(c2, bgGrain, lg.width, lg.height, seg);
}
function toothOn(c2, dpr, src, clip) {
const lg = getCanvasLogicalSize();
return SkriblGrain.toothLayer(c2, dpr, bgGrain, lg.width, lg.height, src, clip);
}
function drawDot(x, y, c, s, erase, pen) {
if (!erase && penOn(ctx, pen, c, s, x, y)) return;
ctx.globalCompositeOperation = erase ? 'destination-out' : 'source-over';
ctx.beginPath();
ctx.arc(x, y, s / 2, 0, Math.PI * 2);
ctx.fillStyle = erase ? 'rgba(0,0,0,1)' : c;
ctx.fill();
ctx.globalCompositeOperation = 'source-over';
}
let _mirrorPainting = false;
function drawLine(x1, y1, x2, y2, c, s, erase, pen) {
if (window.SkriblMirror && SkriblMirror.active() && !_mirrorPainting) {
_mirrorPainting = true;
try {
const _sz = getCanvasLogicalSize();
const _a = SkriblMirror.reflect({ x: x1, y: y1 }, _sz.width, _sz.height);
const _b = SkriblMirror.reflect({ x: x2, y: y2 }, _sz.width, _sz.height);
for (let _i = 0; _i < _a.length; _i++) {
drawLine(_a[_i].x, _a[_i].y, _b[_i].x, _b[_i].y, c, s, erase, pen);
}
} finally { _mirrorPainting = false; }
}
if (!erase && penOn(ctx, pen, c, s, x1, y1, x2, y2)) return;
ctx.globalCompositeOperation = erase ? 'destination-out' : 'source-over';
ctx.beginPath();
ctx.moveTo(x1, y1);
ctx.lineTo(x2, y2);
ctx.strokeStyle = erase ? 'rgba(0,0,0,1)' : c;
ctx.lineWidth = s;
ctx.lineCap = 'round';
ctx.lineJoin = 'round';
ctx.stroke();
ctx.globalCompositeOperation = 'source-over';
}
function strokeLayersOn() {
return typeof window === 'undefined' ? false : window.SKRIBL_STROKE_LAYERS !== false;
}
function parseStrokeAlpha(c) {
if (typeof c !== 'string') return 1;
const m = c.match(/^rgba\(\s*[\d.]+\s*,\s*[\d.]+\s*,\s*[\d.]+\s*,\s*([\d.]+)\s*\)$/i);
return m ? Math.max(0, Math.min(1, parseFloat(m[1]))) : 1;
}
function anyStrokeAlpha(c) {
const h = typeof c === 'string' && /^#[0-9a-f]{6}([0-9a-f]{2})$/i.exec(c.trim());
return h ? parseInt(h[1], 16) / 255 : parseStrokeAlpha(c);
}
function solidStrokeColor(c) {
if (typeof c !== 'string') return c;
const m = c.match(/^rgba\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*[\d.]+\s*\)$/i);
if (m) return `rgb(${m[1]}, ${m[2]}, ${m[3]})`;
const h = c.trim().match(/^#([0-9a-f]{6})[0-9a-f]{2}$/i);
return h ? '#' + h[1] : c;
}
let _dryCanvas = null, _wetCanvas = null, _dryCtx = null, _wetCtx = null;
let _wetAlpha = 1, _slActive = false, _wetTooth = false;
function ensureStrokeLayers() {
const dpr = canvasRatio();
if (!_dryCanvas) { _dryCanvas = document.createElement('canvas'); _dryCtx = _dryCanvas.getContext('2d'); }
if (!_wetCanvas) { _wetCanvas = document.createElement('canvas'); _wetCtx = _wetCanvas.getContext('2d'); }
if (_dryCanvas.width !== canvas.width || _dryCanvas.height !== canvas.height) {
_dryCanvas.width = canvas.width; _dryCanvas.height = canvas.height;
_dryCtx.setTransform(1, 0, 0, 1, 0, 0);
}
if (_wetCanvas.width !== canvas.width || _wetCanvas.height !== canvas.height) {
_wetCanvas.width = canvas.width; _wetCanvas.height = canvas.height;
_wetCtx.setTransform(1, 0, 0, 1, 0, 0); _wetCtx.scale(dpr, dpr);
}
}
function drawDotOn(c2, x, y, color, s) {
c2.globalCompositeOperation = 'source-over';
c2.beginPath(); c2.arc(x, y, s / 2, 0, Math.PI * 2);
c2.fillStyle = color; c2.fill();
}
function drawLineOn(c2, x1, y1, x2, y2, color, s) {
c2.globalCompositeOperation = 'source-over';
c2.beginPath(); c2.moveTo(x1, y1); c2.lineTo(x2, y2);
c2.strokeStyle = color; c2.lineWidth = s; c2.lineCap = 'round'; c2.lineJoin = 'round'; c2.stroke();
}
function presentWet() {
ctx.save();
ctx.setTransform(1, 0, 0, 1, 0, 0);
ctx.globalAlpha = 1;
ctx.clearRect(0, 0, canvas.width, canvas.height);
ctx.drawImage(_dryCanvas, 0, 0);
ctx.globalAlpha = _wetAlpha;
ctx.drawImage(_wetTooth ? toothOn(null, canvasRatio(), _wetCanvas) : _wetCanvas, 0, 0);
ctx.restore();
}
function makeStrokeCompositor(visCtx, visCanvas, ratio, toothOnly) {
const dpr = ratio || (visCanvas === canvas ? canvasRatio() : (window.devicePixelRatio || 1));
const dry = document.createElement('canvas');
const wet = document.createElement('canvas');
dry.width = wet.width = visCanvas.width;
dry.height = wet.height = visCanvas.height;
const dctx = dry.getContext('2d');
const wctx = wet.getContext('2d');
dctx.setTransform(1, 0, 0, 1, 0, 0);
dctx.drawImage(visCanvas, 0, 0);
dctx.scale(dpr, dpr);
wctx.setTransform(1, 0, 0, 1, 0, 0); wctx.scale(dpr, dpr);
const lgW = visCanvas.width / dpr, lgH = visCanvas.height / dpr;
let wetActive = false, wetAlpha = 1;
let bx = 1e9, by = 1e9, bX = -1e9, bY = -1e9;
const mark = (x, y, s) => { const r = s / 2 + 2; if (x - r < bx) bx = x - r; if (y - r < by) by = y - r;
if (x + r > bX) bX = x + r; if (y + r > bY) bY = y + r; };
let wetTooth = false;
function bakeWet() {
if (wetTooth) toothOn(wctx, dpr);
dctx.save();
dctx.setTransform(1, 0, 0, 1, 0, 0);
dctx.globalAlpha = wetAlpha;
dctx.drawImage(wet, 0, 0);
dctx.restore();
wctx.clearRect(0, 0, lgW, lgH);
wetActive = false; wetAlpha = 1; wetTooth = false;
}
function dryDot(x, y, color, size, erase) {
dctx.globalCompositeOperation = erase ? 'destination-out' : 'source-over';
dctx.beginPath(); dctx.arc(x, y, size / 2, 0, Math.PI * 2);
dctx.fillStyle = erase ? 'rgba(0,0,0,1)' : color; dctx.fill();
dctx.globalCompositeOperation = 'source-over';
}
function dryLine(x1, y1, x2, y2, color, size, erase) {
dctx.globalCompositeOperation = erase ? 'destination-out' : 'source-over';
dctx.beginPath(); dctx.moveTo(x1, y1); dctx.lineTo(x2, y2);
dctx.strokeStyle = erase ? 'rgba(0,0,0,1)' : color;
dctx.lineWidth = size; dctx.lineCap = 'round'; dctx.lineJoin = 'round'; dctx.stroke();
dctx.globalCompositeOperation = 'source-over';
}
return {
dotFn(x, y, color, size, erase, pen) {
mark(x, y, pen === 'ink' ? size * 2.2 + 2 : size);
if (wetActive) bakeWet();
if (!erase && pen === 'ink') penOn(dctx, pen, color, size, x, y);
const a = erase ? 1 : parseStrokeAlpha(color), t = !erase && penTooth(pen);
if (!erase && ((a < 1 && !toothOnly) || t)) {
wetActive = true; wetAlpha = a; wetTooth = t;
wctx.clearRect(0, 0, lgW, lgH);
drawDotOn(wctx, x, y, solidStrokeColor(color), size);
} else {
dryDot(x, y, color, size, erase);
}
},
lineFn(x1, y1, x2, y2, color, size, erase, pen) {
mark(x1, y1, size); mark(x2, y2, pen === 'ink' ? size * 2.2 + 2 : size);
if (!erase && pen === 'ink') penOn(dctx, pen, color, size, x1, y1, x2, y2);
if (wetActive) drawLineOn(wctx, x1, y1, x2, y2, solidStrokeColor(color), size);
else dryLine(x1, y1, x2, y2, color, size, erase);
},
pathFn(seg) {
if (wetActive) bakeWet();
const p = seg[0];
dctx.strokeStyle = p.color; dctx.lineWidth = p.size;
dctx.lineCap = 'round'; dctx.lineJoin = 'round';
dctx.beginPath(); dctx.moveTo(p.x, p.y);
for (let i = 0; i < seg.length; i++) { mark(seg[i].x, seg[i].y, p.size); if (i) dctx.lineTo(seg[i].x, seg[i].y); }
dctx.stroke();
},
penRunFn(seg) {
if (wetActive) bakeWet();
if (!penRun(dctx, seg)) return false;
for (let i = 0; i < seg.length; i++) mark(seg[i].x, seg[i].y, seg[i].size);
return true;
},
wetRunFn(seg, a) {
if (wetActive) bakeWet();
wetActive = true; wetAlpha = a;
const p = seg[0];
drawDotOn(wctx, p.x, p.y, solidStrokeColor(p.color), p.size); mark(p.x, p.y, p.size);
for (let i = 1; i < seg.length; i++) {
const q = seg[i], v = seg[i - 1];
drawLineOn(wctx, v.x, v.y, q.x, q.y, solidStrokeColor(q.color), q.size); mark(q.x, q.y, q.size);
}
bakeWet();
},
present() {
if (bX < bx) return;
const X = Math.floor(bx * dpr), Y = Math.floor(by * dpr), W = Math.ceil(bX * dpr) - X, H = Math.ceil(bY * dpr) - Y;
bx = by = 1e9; bX = bY = -1e9;
visCtx.save();
visCtx.setTransform(1, 0, 0, 1, 0, 0);
visCtx.beginPath(); visCtx.rect(X, Y, W, H); visCtx.clip();
visCtx.globalAlpha = 1;
visCtx.clearRect(X, Y, W, H);
visCtx.drawImage(dry, 0, 0);
if (wetActive) { visCtx.globalAlpha = wetAlpha; visCtx.drawImage(wetTooth ? toothOn(null, dpr, wet, [X / dpr, Y / dpr, W / dpr, H / dpr]) : wet, 0, 0); }
visCtx.restore();
},
finish() { if (wetActive) bakeWet(); },
layers: !toothOnly,
reseed() {
bx = by = 1e9; bX = bY = -1e9;
wctx.clearRect(0, 0, lgW, lgH); wetActive = false; wetAlpha = 1; wetTooth = false;
dctx.save(); dctx.setTransform(1, 0, 0, 1, 0, 0);
dctx.clearRect(0, 0, dry.width, dry.height); dctx.drawImage(visCanvas, 0, 0);
dctx.restore();
}
};
}
function strokeCompositor(visCtx, visCanvas, ratio) {
return strokeLayersOn() || penTooth('pencil') ? makeStrokeCompositor(visCtx, visCanvas, ratio, !strokeLayersOn()) : null;
}
let inkWhole = null;
function paintStrokesStatic(strokeArr, whole) {
const _sl = (typeof window !== 'undefined') ? window.SkriblStrokeLayers : null;
const _over = !!(_sl && _sl.overBudget && _sl.overBudget(strokeArr, parseStrokeAlpha, anyStrokeAlpha));
const comp = (strokeLayersOn() && !_over) ? makeStrokeCompositor(ctx, canvas) : null;
const _uni = _sl && _sl.uniformRun;
const _uniA = _sl && _sl.uniformAlpha;
const seq = restoreSeq;
let i = 0, _ra = 0;
const run = (until) => {
while (i < strokeArr.length) {
if (performance.now() > until) return false;
let j = i + 1;
while (j < strokeArr.length && !strokeArr[j].start) j++;
if (strokeArr[i].pen === 'water' && window.SkriblWatercolor) { i = j; continue; }
const seg = strokeArr.slice(i, j), pen = bgGrain && window.SkriblGrain ? seg[0].pen : null;
if (penTooth(pen) && !seg[0].erase && (comp ? comp.penRunFn(seg) : penRun(ctx, seg))) {
} else if (!pen && _uni && _uni(seg, anyStrokeAlpha)) {
if (comp) comp.pathFn(seg);
else {
const p = seg[0];
ctx.strokeStyle = p.color; ctx.lineWidth = p.size;
ctx.lineCap = 'round'; ctx.lineJoin = 'round';
ctx.beginPath(); ctx.moveTo(p.x, p.y);
for (let k = 1; k < seg.length; k++) ctx.lineTo(seg[k].x, seg[k].y);
ctx.stroke();
}
} else if (!pen && comp && _uniA && (_ra = _uniA(seg, anyStrokeAlpha)) > 0) {
comp.wetRunFn(seg, _ra);
} else for (let k = i; k < j; k++) {
const p = strokeArr[k], prev = strokeArr[k - 1];
if (p.start || k === 0) {
if (comp) comp.dotFn(p.x, p.y, p.color, p.size, p.erase, pen);
else drawDot(p.x, p.y, p.color, p.size, p.erase, pen);
} else if (comp) comp.lineFn(prev.x, prev.y, p.x, p.y, p.color, p.size, p.erase, pen);
else {
const _pm = _mirrorPainting; _mirrorPainting = true;
try { drawLine(prev.x, prev.y, p.x, p.y, p.color, p.size, p.erase, pen); }
finally { _mirrorPainting = _pm; }
}
}
i = j;
}
if (comp) { comp.finish(); comp.present(); }
return true;
};
if (!whole) { run(Infinity); return; }
let budget = 2, last = 0;
const end = () => { const w = whole; whole = null; if (w) w(); };
(function next(now) {
if (!whole) return;
if (seq !== restoreSeq) return end();
if (last) budget = Math.max(0.5, Math.min(16, budget * Math.min(1.5, 20 / Math.max(1, now - last - 14))));
last = now || 0;
if (run(performance.now() + budget)) return end();
if (comp) comp.present();
requestAnimationFrame(next);
})();
return () => { if (whole && seq === restoreSeq) run(Infinity); end(); };
}
function replayTimelineToCanvas(timeline, startIndex, elapsedMs, dotFn, lineFn, comp) {
let i = startIndex;
while (i < timeline.length && timeline[i].playT <= elapsedMs) {
const p = timeline[i];
if (p.rest) { if (p.fresh) (timeline.wipe || inkOff)(comp); } else if (p.rc) {
if (timeline.rc) timeline.rc.on(p, comp);
} else if (p.pen === 'water' && timeline.water) {
} else if (p.start || i === 0) {
dotFn(p.x, p.y, p.color, p.size, p.erase, p.pen);
} else {
const prev = timeline[i - 1];
lineFn(prev.x, prev.y, p.x, p.y, p.color, p.size, p.erase, p.pen);
}
i++;
}
return i;
}
function seekDrawRange(cache, timeline, from, to, comp) {
const dot = comp ? comp.dotFn : drawDot, line = comp ? comp.lineFn : drawLine;
return cache.draw(from, to, (i) => {
const p = timeline[i];
if (p.rest) { if (p.fresh) inkOff(comp); } else if (p.rc) { if (timeline.rc) timeline.rc.on(p, comp); }
else if (p.pen === 'water' && timeline.water) {   }
else if (p.start || i === 0) dot(p.x, p.y, p.color, p.size, p.erase, p.pen);
else { const q = timeline[i - 1]; line(q.x, q.y, p.x, p.y, p.color, p.size, p.erase, p.pen); }
}, comp ? () => comp.present() : null);
}
function replayStep(cache, timeline, from, ms, comp) {
const i = cache ? seekDrawRange(cache, timeline, from, cache.indexAt(ms), comp)
: replayTimelineToCanvas(timeline, from, ms, comp ? comp.dotFn : drawDot, comp ? comp.lineFn : drawLine, comp);
if (comp) comp.present();
if (timeline.rc) timeline.rc.tick(ms);
waterStep(timeline, i, ms);
if (timeline.turns) inkShown(SkriblHold.ink(timeline, ms));
return i;
}
let _race = null;
function seekRacing() { return !!_race; }
function seekStop() { if (_race) _race.stop(); _race = null; }
function seekCanvas(cache, timeline, ms, at, comp, done, step) {
const layers = strokeLayersOn() || penTooth('pencil');
seekStop();
const go = (from, comp) => {
const to = cache ? cache.indexAt(ms) : 0;
if (!step || !cache || !cache.far(from, to)) return done(replayStep(cache, timeline, from, ms, comp), comp);
step(from, comp);
_race = SkriblSeekCache.race(from, to, (i, j) => {
seekDrawRange(cache, timeline, i, j, comp);
if (comp) comp.present();
return j;
}, (i) => step(i, comp), (i) => { _race = null; done(i, comp); });
};
if (cache && baseReadyNow()) {
const target = cache.indexAt(ms), s = cache.start(target, (!!comp === layers) ? at : null, ctx);
if (s) {
restoreSeq++;
if (s.restored) comp = strokeCompositor(ctx, canvas);
if (timeline.rc) timeline.rc.from(s.index);
return go(s.index, comp);
}
}
clearAndRestore(() => {
comp = strokeCompositor(ctx, canvas);
go(SkriblHold.turnAt(timeline, cache ? cache.indexAt(ms) : 0), comp);
});
}
let lockToastShown = false;
let _brushLastPt = null;
function _brushWidth(base, pos, erase) {
if (erase || !window.SkriblBrush || SkriblBrush.name() === 'pen') return base;
const d = (_brushLastPt && pos)
? Math.hypot(pos.x - _brushLastPt.x, pos.y - _brushLastPt.y) : null;
return SkriblBrush.shape(base, d);
}
function _eraserSize(size, erase) {
return (typeof SkriblEraser !== 'undefined' && SkriblEraser)
? SkriblEraser.sizeFor(size, erase)
: (erase ? size * 3 : size);
}
function bindEl(id, ev, fn, opts) {
const el = document.getElementById(id);
if (!el) {
if (!document.body.classList.contains('player-mode')) console.warn('[skribl] missing element for binding:', id, ev);
return null;
}
el.addEventListener(ev, fn, opts);
return el;
}
const toolGroupEl = document.getElementById('toolGroup');
const SHELF_MAX = 3;
const toolMoreBtn = document.getElementById('toolMoreBtn');
const toolTray = document.getElementById('toolTray');
const toolShelf = (typeof window !== 'undefined' && window.SkriblToolShelf && toolGroupEl)
? window.SkriblToolShelf.create({
group: toolGroupEl,
moreBtn: toolMoreBtn,
tray: toolTray,
shelfMax: SHELF_MAX,
tools: [
{ id: 'pen',    label: 'Pen',    btn: 'penToolBtn' },
{ id: 'eraser', label: 'Eraser', btn: 'eraserToolBtn' },
{ id: 'shape',  label: 'Shape',  btn: 'shapeToolBtn' },
],
currentTool: () => tool,
slider: toolSlider,
setTool: (id) => setTool(id),
closeTray: () => { if (_padDrawerCtl) _padDrawerCtl.open(null); },
})
: null;
if (typeof window !== 'undefined') window.SkriblPadTools = toolShelf;
function setTool(nextTool) {
tool = nextTool;
if (pickingColor) stopPicking();
const penBtn = document.getElementById('penToolBtn');
const activeBtn = (toolShelf && toolShelf.btnFor(nextTool)) || penBtn;
if (nextTool !== 'select' && window.SkriblSelectTool) window.SkriblSelectTool.clear();
if (toolShelf) toolShelf.noteUse(nextTool);
document.querySelectorAll('.tool-btn').forEach(btn => {
btn.classList.toggle('active', btn === activeBtn);
});
canvasWrap.classList.toggle('eraser', nextTool === 'eraser');
if (finishedRecording && !recording) {
canvas.style.cursor = 'not-allowed';
} else {
canvas.style.cursor = nextTool === 'eraser' ? 'none' : '';
}
if (nextTool !== 'eraser') eraserCursor.style.display = 'none';
if (nextTool !== 'shape' && typeof shapeCursor !== 'undefined') shapeCursor.style.display = 'none';
if (toolShelf) toolShelf.placeSlider(activeBtn);
}
function initToolSlider() {
setTool(tool || 'pen');
}
setTimeout(initToolSlider, 50);
document.querySelectorAll('.tool-btn').forEach(btn => {
btn.addEventListener('click', () => {
if (!btn.dataset.tool) return;
if (btn.dataset.shelfBound) return;
const again = tool === btn.dataset.tool;
setTool(btn.dataset.tool);
if (again && (btn.dataset.tool === 'pen' || btn.dataset.tool === 'eraser') && _padDrawerCtl) {
_padDrawerCtl.toggle('draw');
}
const pop = document.getElementById('shapePop');
if (pop) pop.hidden = (btn.dataset.tool !== 'shape') ? true : !pop.hidden;
});
});
(function(){
const g = document.getElementById('colorGroup');
if (g && window.SkriblPalette) window.SkriblPalette.mount(g, { selectFirst: true });
})();
bindEl('colorGroup', 'click', (e) => {
const btn = e.target.closest('.color-dot');
if (!btn || btn.id === 'customColorBtn') return;
color = btn.dataset.color;
document.querySelectorAll('.color-dot').forEach(b => b.classList.toggle('active', b === btn));
setTool('pen');
updateCurrentColorChip();
});
function updateCurrentColorChip() { if (typeof paintPenSwoosh === 'function') paintPenSwoosh(); }
(function initBrushSize() {
const range = document.getElementById('brushSizeRange');
const val = document.getElementById('brushSizeVal');
if (!range) return;
if (typeof addSliderNudgers === 'function') addSliderNudgers(range, { step: 1 });
const apply = () => {
size = parseInt(range.value, 10) || 1;
if (val) val.textContent = size + 'px';
const dot = document.getElementById('brushSizeDot');
if (dot) { const d = Math.min(size, 22); dot.style.width = d + 'px'; dot.style.height = d + 'px'; }
if (typeof updateSliderFill === 'function') updateSliderFill(range);
};
range.addEventListener('input', apply);
apply();
})();
bindEl('bgGroup', 'click', (e) => {
const btn = e.target.closest('.bg-swatch');
if (!btn || btn.id === 'customBgBtn') return;
bgColor = btn.dataset.bg;
document.querySelectorAll('.bg-swatch').forEach(b => b.classList.toggle('active', b === btn));
canvasWrap.style.backgroundColor = bgColor;
markGround();
});
const customBgBtn = document.getElementById('customBgBtn');
const customBgInput = _authoringCtl('customBgInput', 'input');
customBgInput.addEventListener('input', (e) => {
const newColor = e.target.value;
customBgBtn.style.setProperty('--custom-color', newColor);
customBgBtn.classList.add('has-color');
bgColor = newColor;
document.querySelectorAll('.bg-swatch').forEach(b => b.classList.toggle('active', b === customBgBtn));
canvasWrap.style.backgroundColor = bgColor;
markGround();
});
if (window.SkriblHeaderGlass) window.SkriblHeaderGlass.wire(document.querySelector('.header'), canvas);
function markGround() {
const hex = (bgColor || '#0d0f14').replace('#', '');
if (hex.length < 6) return;
const r = parseInt(hex.slice(0, 2), 16), g = parseInt(hex.slice(2, 4), 16), b = parseInt(hex.slice(4, 6), 16);
const lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255;
canvasWrap.classList.toggle('light-bg', lum > 0.6);
if (typeof window._skriblSyncPadGrid === 'function') window._skriblSyncPadGrid();
layGrain();
}
markGround();
const customColorBtn = document.getElementById('customColorBtn');
const customColorInput = _authoringCtl('customColorInput', 'input');
customColorInput.addEventListener('input', (e) => {
const newColor = e.target.value;
customColorBtn.style.setProperty('--custom-color', newColor);
customColorBtn.classList.add('has-color');
color = newColor;
document.querySelectorAll('.color-dot').forEach(b => b.classList.toggle('active', b === customColorBtn));
setTool('pen');
updateCurrentColorChip();
});
customColorInput.addEventListener('change', (e) => { addRecent(e.target.value); });
function penColorFor(hex) {
if (window.SkriblBrush && SkriblBrush.name() !== 'pen') {
return SkriblBrush.colorFor(hex, strokeOpacity);
}
if (strokeOpacity >= 1) return hex;
const h = (hex || '#ffffff').replace('#', '');
const r = parseInt(h.slice(0, 2), 16), g = parseInt(h.slice(2, 4), 16), b = parseInt(h.slice(4, 6), 16);
return `rgba(${r}, ${g}, ${b}, ${strokeOpacity})`;
}
function nibRGB(color) {
if (typeof color === 'string') {
const hex = color.match(/^#([0-9a-fA-F]{6})(?:[0-9a-fA-F]{2})?$/);
if (hex) {
const h = hex[1];
return parseInt(h.slice(0, 2), 16) + ',' + parseInt(h.slice(2, 4), 16) + ',' + parseInt(h.slice(4, 6), 16);
}
const rgb = color.match(/rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)/i);
if (rgb) return rgb[1] + ',' + rgb[2] + ',' + rgb[3];
}
return '255,255,255';
}
function setPenColor(hex) {
const sel = window.SkriblColorSelect
&& window.SkriblColorSelect.apply(document.getElementById('colorGroup'), hex);
if (!sel) return;
hex = sel.hex;
const matched = sel.matched;
color = hex;
setTool('pen');
if (!matched) {
customColorBtn.style.setProperty('--custom-color', hex);
customColorBtn.classList.add('has-color');
if (customColorInput) customColorInput.value = hex;
customColorBtn.classList.add('active');
addRecent(hex);
}
updateCurrentColorChip();
}
let _recent = null;
function _initRecent() {
if (_recent || !window.SkriblRecentColors) return;
_recent = window.SkriblRecentColors.create({
wrap: document.getElementById('recentColors'),
row: document.getElementById('recentRow'),
onPick: hex => setPenColor(hex),
onChange: list => { recentColors = list; },
});
}
function addRecent(hex) { _initRecent(); if (_recent) _recent.add(hex); }
function renderRecent() { _initRecent(); if (_recent) _recent.render(); }
let _eyedropper = null;
function stopPicking() {
if (_eyedropper) _eyedropper.disarm();
pickingColor = false;
updateCanvasLockCue();
}
const _padDrawerCtl = (typeof skriblDrawers === 'function') ? skriblDrawers({
panels: {
draw:  { panel: 'drawPanel',  button: 'penToolBtn',   openClass: 'drawer-open' },
photo: { panel: 'photoPanel', button: 'mediaOpenBtn', openClass: 'open', aria: true, onOpen: () => _mediaSync('photo'), onClose: () => _mediaSync(null) },
music: { panel: 'musicPanel', button: 'mediaOpenBtn', openClass: 'open', aria: true, onOpen: () => _mediaSync('music'), onClose: () => _mediaSync(null) },
tools: { panel: 'toolTray', button: 'toolMoreBtn', openClass: 'open', aria: true }
},
reveal(panel, name) {
if (name === 'tools') { if (toolShelf) { toolShelf.buildTray(); toolShelf.sync(); } return; }
if (name !== 'photo' && typeof exitReposition === 'function') exitReposition();
if (typeof pickingColor !== 'undefined' && pickingColor) stopPicking();
if (name === 'photo' && typeof updateRepositionUI === 'function') updateRepositionUI();
if (name === 'music') updateDrawingTimeLabels();
const b = (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) ? 'auto' : 'smooth';
if (panel) {
if (window.SkriblDrawerDetent) window.SkriblDrawerDetent.revealPanelEnd(panel, b, document.getElementById('toolBar'));
else requestAnimationFrame(() => panel.scrollIntoView({ behavior: b, block: 'end' }));
}
else window.scrollTo({ top: 0, behavior: b });
}
}) : null;
function _mediaSync(n) { if (typeof syncMediaTabs === 'function') syncMediaTabs(n); }
function openDrawer(name) {
if (_padDrawerCtl) _padDrawerCtl.open(name);
}
if (window.SkriblDrawerDetent) {
window.SkriblDrawerDetent.attach(document.getElementById('drawPanel'),
{ close: () => openDrawer(null), dock: document.getElementById('toolBar') });
}
const toolBarEl = document.getElementById('toolBar');
if (toolBarEl) toolBarEl.addEventListener('click', (e) => {
const btn = e.target.closest('.tool-open');
if (btn && btn.id !== 'mediaOpenBtn' && _padDrawerCtl) _padDrawerCtl.toggle(btn.dataset.drawer);
});
if (toolMoreBtn && _padDrawerCtl) {
toolMoreBtn.addEventListener('click', (e) => { e.stopPropagation(); _padDrawerCtl.toggle('tools'); });
}
function hideToolTray() { if (_padDrawerCtl && _padDrawerCtl.isOpen('tools')) _padDrawerCtl.open(null); }
document.addEventListener('click', (e) => {
if (!toolTray || toolTray.hidden) return;
if (e.target.closest('#toolTray') || e.target.closest('#toolMoreBtn')) return;
hideToolTray();
});
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') hideToolTray(); });
if (toolShelf) toolShelf.sync();
const recordBtn = _authoringCtl('recordBtn');
const playBtn = document.getElementById('playBtn');
const playWrap = document.getElementById('playWrap');
const postBtn = _authoringCtl('postBtn');
const recIndicator = document.getElementById('recIndicator');
const recTimer = document.getElementById('recTimer');
const recPlays = document.getElementById('recPlays');
const durationBadge = document.getElementById('durationBadge');
const ICON_STOP = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><rect x="5" y="5" width="14" height="14" rx="3.5"/></svg>';
const ICON_RECORD = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><circle cx="12" cy="12" r="8"/></svg>';
const ICON_PLAY = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><path d="M6 4l14 8-14 8z"/></svg>';
const LABEL_STOP = '<span class="btn-label"> Done</span>';
const LABEL_RECORD = '<span class="btn-label"> Record</span>';
const LABEL_PLAY = '<span class="btn-label"> Play</span>';
const setPlayBtn = (on) => {
playBtn.innerHTML = on ? '<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="6" width="12" height="12" rx="1"/></svg><span class="btn-label">Stop</span>' : ICON_PLAY + LABEL_PLAY;
playBtn.classList.toggle('playing', on);
playBtn.setAttribute('aria-label', playBtn.title = on ? 'Stop' : 'Play');
};
function formatDuration(ms) {
const totalSec = Math.floor(ms / 1000);
const m = Math.floor(totalSec / 60);
const s = totalSec % 60;
return m + ':' + String(s).padStart(2, '0');
}
const PAUSE_CAPS = { keep: Infinity, trim: 250, tight: 50 };
let pauseMode = 'tight';
function pauseCapMs() {
return Object.prototype.hasOwnProperty.call(PAUSE_CAPS, pauseMode)
? PAUSE_CAPS[pauseMode] : PAUSE_CAPS.tight;
}
const LET_DRY_MS = 1000;
function pauseAfter(list, i) { const q = list[i - 1];
return q && q.start && q.pen === 'water' && q.wc && q.wc.do === 'done' ? Math.max(pauseCapMs(), LET_DRY_MS) : pauseCapMs(); }
function setPauseMode(m) {
if (!Object.prototype.hasOwnProperty.call(PAUSE_CAPS, m)) return pauseMode;
pauseMode = m;
return pauseMode;
}
function buildPlaybackTimeline(own) {
if (!strokes.length) return [];
let playT = 0;
let pen = strokes[0].pen;
const timeline = [{ x: strokes[0].x, y: strokes[0].y, color: strokes[0].color, size: strokes[0].size, erase: strokes[0].erase, start: strokes[0].start, pen: pen, playT: 0, i: 0 }];
for (let i = 1; i < strokes.length; i++) {
const gap = strokes[i].t - strokes[i - 1].t;
if (gap > 0) playT += Math.min(gap, pauseAfter(strokes, i));
const s = strokes[i];
if (s.start) pen = s.pen;
timeline.push({ x: s.x, y: s.y, color: s.color, size: s.size, erase: s.erase, start: s.start, pen: pen, playT: playT, i: i });
}
if (window.SkriblHold) SkriblHold.untie(timeline);
const R = window.SkriblRecolorPlay, out = R ? R.place(timeline, strokes, strokeGroups, recolors) : timeline;
if (out !== timeline) out.rc = _rcLive || (_rcLive = R.player({ canvas: canvas, repaint: recolorRepaint,
unit: () => canvas.width / (getCanvasLogicalSize().width || 1) }));
const f = own ? null : window.padFollow ? padFollow(out) : musicFollow;
if (f) SkriblHold.lay(out, f);
return out;
}
let _rcLive = null;
function recolorRepaint(pts, comp) {
if (comp) comp.finish();
const { width: cw, height: ch } = getCanvasLogicalSize();
ctx.clearRect(0, 0, cw, ch);
if (preRecordSnapshot && _baseImgCache && _baseImgCache.src === preRecordSnapshot && _baseImgCache.img.complete) {
ctx.drawImage(_baseImgCache.img, 0, 0, cw, ch);
}
paintStrokesStatic(pts);
if (comp) comp.reseed();
}
function inkOff(comp) { recolorRepaint([], comp); }
let _ink = 1;
function inkShown(a) { if (a !== _ink) for (const c of [canvas, canvas.__water]) if (c) c.style.opacity = (_ink = a) < 1 && !matchMedia('(prefers-reduced-motion: reduce)').matches ? a : ''; }
function getPlaybackDuration(own) {
if (strokes.length < 2) return 0;
let total = 0;
for (let i = 1; i < strokes.length; i++) {
const gap = strokes[i].t - strokes[i - 1].t;
if (gap > 0) total += Math.min(gap, pauseAfter(strokes, i));
}
if (window.SkriblRecolorPlay) total += SkriblRecolorPlay.extra(strokes, recolors);
return (!own && window.padFollowMs?.(total)) || total;
}
function updateDrawingTimeLabels() {
const playMs = getPlaybackDuration();
if (durationBadge) {
durationBadge.textContent = formatDuration(playMs);
}
if (typeof syncMusicDrawer === 'function') syncMusicDrawer();
}
let recTimerInterval = null;
function _recordBtnHome() {
const actions = document.getElementById('actions');
if (recordBtn && actions && recordBtn.parentElement !== actions) actions.insertBefore(recordBtn, actions.firstElementChild);
}
function beginRecording(continueTake) {
window._skriblClosePadTune?.();
if (!continueTake) {
preRecordSnapshot = drawingPixels().toDataURL();
unrecordedInk = false;
strokes = []; strokeGroups = []; recolors = [];
if (musicFollow) musicFollow = { ...musicFollow, marks: null };
}
startTime = Date.now();
takes = continueTake ? takes.concat([{ at: startTime, from: strokes.length }]) : [{ at: startTime, from: 0 }];
recording = true;
recorded = false;
finishedRecording = false;
updateCanvasLockCue();
if (typeof exitReposition === 'function') { exitReposition(); updateRepositionUI(); }
if (typeof pickingColor !== 'undefined' && pickingColor) stopPicking();
recordBtn.innerHTML = window.SKRIBL_PAPER ? postBtn.innerHTML : ICON_STOP + LABEL_STOP;
recordBtn.title = window.SKRIBL_PAPER ? postBtn.title : 'Finish this take';
recordBtn.classList.add('active');
syncRecordBtn();
canvasWrap.classList.add('recording');
document.body.classList.add('recording');
document.querySelector('.header').classList.add('compact');
recIndicator.hidden = false;
if (recordBtn.parentElement !== recIndicator) recIndicator.appendChild(recordBtn);
playWrap.hidden = true;
postBtn.hidden = true;
durationBadge.hidden = true;
recTimer.textContent = '0:00';
if (recPlays) recPlays.textContent = 'plays 0:00';
clearInterval(recTimerInterval);
recTimerInterval = setInterval(() => {
const wall = formatDuration(Date.now() - startTime);
const play = formatDuration(getPlaybackDuration());
if (recTimer.textContent !== wall) recTimer.textContent = wall;
if (recPlays && recPlays.textContent !== 'plays ' + play) recPlays.textContent = 'plays ' + play;
}, 200);
}
function endRecordingTake(quiet) {
if (window.SkriblCapture) window.SkriblCapture.commitActiveStroke();
if (typeof padWaterDone === 'function') padWaterDone();
recording = false;
recorded = strokes.length > 0;
finishedRecording = recorded;
updateCanvasLockCue();
if (typeof updateRepositionUI === 'function') updateRepositionUI();
recordBtn.innerHTML = ICON_RECORD + LABEL_RECORD;
recordBtn.classList.remove('active');
recordBtn.title = 'Start recording';
_recordBtnHome();
syncRecordBtn();
canvasWrap.classList.remove('recording');
document.body.classList.remove('recording');
recIndicator.hidden = true;
playWrap.hidden = !recorded;
postBtn.hidden = false;
postBtn.disabled = !recorded;
if (!recorded) document.querySelector('.header').classList.remove('compact');
clearInterval(recTimerInterval);
if (recorded) {
updateDrawingTimeLabels();
durationBadge.hidden = false;
if (!quiet) showToast('Saved. Play to watch it, or Keep drawing to add more', recordBtn);
if (!quiet && window.SkriblSavedDrafts && window.SkriblSavedDrafts.keepSelf) window.SkriblSavedDrafts.keepSelf();
}
updateClearVisibility();
}
recordBtn.addEventListener('click', () => {
if (recording && window.SKRIBL_PAPER) {
if (window.SkriblCapture) window.SkriblCapture.commitActiveStroke();
postBtn.disabled = !strokes.length;
postBtn.click();
return;
}
if (recording) { endRecordingTake(); return; }
if (playing) stopPlayback();
beginRecording(strokes.length > 0);
});
addTakePill.addEventListener('click', () => {
if (recording) return;
if (playing) stopPlayback();
beginRecording(strokes.length > 0);
});
function clearCanvas() {
stopPlayback();
restoreSeq++;
if (typeof stopLoopPreview === 'function') stopLoopPreview();
const { width: cw, height: ch } = getCanvasLogicalSize(); ctx.clearRect(0, 0, cw, ch);
canvasWrap.style.backgroundColor = bgColor;
strokes = []; strokeGroups = []; recolors = []; wrapAt = 0;
if (window.SkriblPadRecolor) SkriblPadRecolor.disarm();
recorded = false;
hasContent = false;
finishedRecording = false;
updateCanvasLockCue();
updateEmptyHint();
preRecordSnapshot = null;
unrecordedInk = false;
undoStack = [];
redoStack = [];
undoBtn.disabled = true;
redoBtn.disabled = true;
durationBadge.hidden = true;
playWrap.hidden = true;
postBtn.hidden = false;
postBtn.disabled = true;
document.querySelector('.header').classList.remove('compact');
updateClearVisibility();
if (ZoomView) ZoomView.fit();
clearBackup = null;
if (typeof updateClearUndoBtn === 'function') updateClearUndoBtn();
}
function updateClearUndoBtn() { const b = document.getElementById('clearUndoBtn'); if (b) b.disabled = !clearBackup; }
function restoreClear() {
if (!clearBackup) return;
restoreHistoryState(clearBackup);
preRecordSnapshot = clearBackup.base || null;
strokes = clearBackup.strokes.slice();
strokeGroups = clearBackup.strokeGroups.slice();
recolors = (clearBackup.recolors || []).slice();
syncStateAfterHistoryChange(clearBackup.hasContent);
clearBackup = null; updateClearUndoBtn();
if (typeof showToast === 'function') showToast('Drawing restored', null);
}
(function () { const b = document.getElementById('clearUndoBtn'); if (b) b.addEventListener('click', restoreClear); })();
function stopPlayback() {
playing = false;
scrubbing = false;
playSeek = null;
playPaused = false;
inkShown(1);
document.body.classList.remove('playback-paused');
setPlayBtn(false);
if (audioEl) audioEl.pause();
if (typeof stopWebAudioLoop === 'function') stopWebAudioLoop();
if (!previewingLoop && window.SkriblAudioSession) window.SkriblAudioSession.release();
hideEditorNib();
hideScrub();
document.body.classList.remove('replaying');
if (strokes.length) clearAndRestore(() => paintStrokesStatic(strokes));
if (water && water.seek) { water.sleep && water.sleep(); water = window._skriblPadWater ? window._skriblPadWater() : null; layWater(); }
updateDrawingTimeLabels();
}
let editorNib = null;
function ensureEditorNib() {
if (!editorNib) {
editorNib = document.createElement('div');
editorNib.className = 'player-nib';
editorNib.hidden = true;
canvasWrap.appendChild(editorNib);
}
return editorNib;
}
function positionEditorNib(p) {
const nib = ensureEditorNib();
if (!p) { nib.hidden = true; return; }
const rect = canvas.getBoundingClientRect();
const lg = getCanvasLogicalSize();
const sx = lg.width > 0 && rect.width > 0 ? rect.width / lg.width : 1;
const sy = lg.height > 0 && rect.height > 0 ? rect.height / lg.height : 1;
const wr = canvasWrap.getBoundingClientRect();
nib.style.left = (rect.left - wr.left + p.x * sx) + 'px';
nib.style.top = (rect.top - wr.top + p.y * sy) + 'px';
nib.classList.toggle('erase', !!p.erase);
if (!p.erase) nib.style.setProperty('--nib-rgb', nibRGB(p.color));
nib.hidden = false;
}
function hideEditorNib() { if (editorNib) editorNib.hidden = true; }
let _baseImgCache = null;
let restoreSeq = 0;
function baseReadyNow() {
return !preRecordSnapshot
|| !!(_baseImgCache && _baseImgCache.src === preRecordSnapshot && _baseImgCache.img.complete);
}
function clearAndRestore(callback) {
seekStop();
if (window.SkriblRecolorPlay) SkriblRecolorPlay.stopAll();
const seq = ++restoreSeq;
const { width: cw, height: ch } = getCanvasLogicalSize();
ctx.clearRect(0, 0, cw, ch);
if (preRecordSnapshot) {
if (_baseImgCache && _baseImgCache.src === preRecordSnapshot && _baseImgCache.img.complete) {
ctx.drawImage(_baseImgCache.img, 0, 0, cw, ch);
callback();
return;
}
const img = new Image(), src = preRecordSnapshot;
img.onload = () => {
_baseImgCache = { src, img };
if (seq !== restoreSeq) return;
ctx.clearRect(0, 0, cw, ch);
ctx.drawImage(img, 0, 0, cw, ch);
callback();
};
img.src = preRecordSnapshot;
} else {
callback();
}
}
let replayChoice = 1, replayRate = 1;
function setReplayRate(c, playMs) {
replayChoice = c;
return (replayRate = window.SkriblReplayLine ? SkriblReplayLine.rate(c, playMs) : 1);
}
function musicRate() { return SkriblReplayLine.songRate(replayRate, songPick); }
let songPick = null;
let authorSpeed;
let authorLoop;
let wrapAt = 0;
function wrapPoints() {
const n = wrapAt | 0;
return n > 0 && n < strokes.length && strokes[n] && strokes[n].start ? n : 0;
}
let playTimeline = null, playTotal = 0, playStart = 0, playIndex = 0, playComp = null;
const playScrub = document.getElementById('playScrub');
const playScrubFill = document.getElementById('playScrubFill');
let padStrip = null;
function setScrubProgress(frac) {
if (playScrubFill) playScrubFill.style.width = Math.max(0, Math.min(1, frac)) * 100 + '%';
if (padStrip) padStrip.paint(frac);
if (playScrub && window.SkriblScrub) window.SkriblScrub.sync(playScrub, frac);
}
function positionScrub() {
if (!playScrub || playScrub.hidden || !canvasArea) return;
const a = canvasArea.getBoundingClientRect();
const w = canvasWrap.getBoundingClientRect();
const t = document.getElementById('toolBar').getBoundingClientRect();
const inBar = innerWidth <= 640 && t.height > 0;
playScrub.classList.toggle('in-bar', inBar);
if (inBar) {
playScrub.style.left = (t.left - a.left + 16) + 'px';
playScrub.style.width = (t.width - 32) + 'px';
playScrub.style.top = (t.top + t.height / 2 - a.top - playScrub.offsetHeight / 2) + 'px';
return;
}
const _r = parseFloat(getComputedStyle(document.documentElement)
.getPropertyValue('--r-frame')) || 14;
const _inset = Math.min(_r, w.width / 4);
playScrub.style.left = (w.left - a.left + _inset) + 'px';
playScrub.style.width = Math.max(0, w.width - _inset * 2) + 'px';
playScrub.style.top = (w.bottom - a.top) + 'px';
}
function showScrub() {
if (!playScrub) return;
playScrub.hidden = false;
setScrubProgress(0);
positionScrub();
requestAnimationFrame(() => playScrub.classList.add('show'));
}
function hideScrub() {
if (!playScrub) return;
playScrub.classList.remove('show');
playScrub.hidden = true;
}
function nibOf(tl, i) { return i > 0 && !(tl[i] && tl[i].rest) ? tl[i - 1] : null; }
function editorReplayFrame() {
if (!playing || playPaused) return;
if (scrubbing || seekRacing()) { requestAnimationFrame(editorReplayFrame); return; }
let elapsed = (performance.now() - playStart) * replayRate;
if (playTimeline.thru) elapsed = padInTime(elapsed);
if (playTimeline.water && !(audioEl && musicEnabled)) elapsed = waterHold(playTimeline, elapsed, d => playStart += d);
if (durationBadge && !durationBadge.hidden) {
const t = formatDuration(Math.min(elapsed, playTotal));
if (durationBadge.textContent !== t) durationBadge.textContent = t;
}
setScrubProgress(playTotal ? elapsed / playTotal : 1);
playIndex = replayStep(playSeek, playTimeline, playIndex, elapsed, playComp);
positionEditorNib(nibOf(playTimeline, playIndex));
if (playIndex < playTimeline.length) {
requestAnimationFrame(editorReplayFrame);
} else {
if (!waterEnd(playTimeline)) { requestAnimationFrame(editorReplayFrame); return; }
if (playComp) { playComp.finish(); playComp.present(); }
if (window.replayAgain?.()) return;
stopPlayback();
}
}
function editorSeek(frac) {
if (!playing || !playTimeline) return;
frac = Math.max(0, Math.min(1, frac));
lastTargetMs = playTotal * frac;
setScrubProgress(frac);
if (durationBadge && !durationBadge.hidden) {
const t = formatDuration(Math.min(lastTargetMs, playTotal));
if (durationBadge.textContent !== t) durationBadge.textContent = t;
}
const at = (i, comp) => {
playIndex = i; playComp = comp;
playStart = performance.now() - lastTargetMs / replayRate;
positionEditorNib(nibOf(playTimeline, playIndex));
};
seekCanvas(playSeek, playTimeline, lastTargetMs, playIndex, playComp, at, at);
}
playBtn.addEventListener('click', () => {
if (recording) return;
if (pickingColor) stopPicking();
if (typeof stopLoopPreview === 'function') stopLoopPreview();
if (playing) { stopPlayback(); return; }
playTimeline = buildPlaybackTimeline();
if (!playTimeline.length) return;
playSeek = window.SkriblSeekCache ? SkriblSeekCache.make(canvas, playTimeline) : null;
playTimeline.water = waterFor(strokes, playTimeline);
if (playTimeline.water) { water = playTimeline.water; layWater(); }
if (audioEl && window.SkriblAudioSession) window.SkriblAudioSession.claim();
unlockWebAudio();
playing = true;
setPlayBtn(true);
document.body.classList.add('replaying');
playTotal = playTimeline[playTimeline.length - 1].playT;
setReplayRate(replayChoice, playTotal);
showScrub();
clearAndRestore(() => {
playIndex = 0;
const beginFrames = () => {
playComp = strokeCompositor(ctx, canvas);
playStart = performance.now();
requestAnimationFrame(editorReplayFrame);
};
if (audioEl && musicEnabled && typeof playMusicLooped === 'function') {
playMusicLooped(playTotal, beginFrames);
} else {
beginFrames();
}
});
});
if (playScrub) {
window.addEventListener('resize', () => { if (playing) positionScrub(); });
if (window.SkriblScrub) {
window.SkriblScrub.attach(playScrub, {
seek: editorSeek,
frac: () => (playTotal ? lastTargetMs / playTotal : 0),
});
}
}
(function initBrandFit() {
const brand = document.querySelector('.brand, .side-pill');
const actions = document.getElementById('actions');
const header = document.querySelector('.header');
if (!brand || !actions || !header) return;
const MIN_GAP = 8;
function firstControlLeft() {
let left = Infinity;
for (const el of actions.querySelectorAll('button, a')) {
if (el.hidden || el.closest('[hidden]')) continue;
const r = el.getBoundingClientRect();
if (r.width > 0) left = Math.min(left, r.left);
}
return left;
}
const collides = () => {
const b = brand.getBoundingClientRect();
const first = firstControlLeft();
return first < b.right + MIN_GAP
|| header.scrollWidth > header.clientWidth + 1;
};
function fit() {
brand.classList.remove('brand-collapsed');
header.classList.remove('rec-collapsed');
header.classList.remove('gap-collapsed');
header.classList.remove('post-collapsed');
actions.style.paddingRight = '';
const first = firstControlLeft();
const frac = Number.isFinite(first) ? first % 1 : 0;
if (frac) actions.style.paddingRight = (parseFloat(getComputedStyle(actions).paddingRight) || 0) + frac + 'px';
const pb = document.getElementById('postBtn');
const keepPost = !!window.SKRIBL_PAPER;
const steps = (pb && pb.disabled && !keepPost)
? ['post-collapsed', 'rec-collapsed', 'gap-collapsed']
: ['rec-collapsed', 'gap-collapsed', 'post-collapsed'];
for (const s of steps) if (collides() && !(keepPost && s === 'post-collapsed')) header.classList.add(s);
if (collides()) {
header.classList.remove('rec-collapsed');
header.classList.remove('gap-collapsed');
header.classList.remove('post-collapsed');
brand.classList.add('brand-collapsed');
for (const s of steps) if (collides()) header.classList.add(s);
}
if (mo) mo.takeRecords();
}
let mo = null;
const refit = () => requestAnimationFrame(fit);
if (typeof ResizeObserver !== 'undefined') {
const ro = new ResizeObserver(refit);
ro.observe(actions);
ro.observe(header);
} else {
window.addEventListener('resize', refit);
}
if (typeof MutationObserver !== 'undefined') {
mo = new MutationObserver(refit);
mo.observe(actions, {
subtree: true, childList: true, attributes: true,
attributeFilter: ['hidden', 'class', 'style', 'disabled'],
});
}
requestAnimationFrame(fit);
})();
const musicInput = _authoringCtl('musicInput', 'input');
let musicSelectionSeq = 0;
let photoSelectionSeq = 0;
const musicPanel = document.getElementById('musicPanel');
const musicRemove = _authoringCtl('musicRemove');
let audioEl = null;
let audioDuration = 0;
let trimStart = 0;
let trimEnd = 0;
function clampTrim() {
if (!Number.isFinite(audioDuration) || audioDuration <= 0) return false;
if (!Number.isFinite(trimStart)) trimStart = 0;
if (!Number.isFinite(trimEnd)) trimEnd = Math.min(audioDuration, trimStart + Math.min(20, audioDuration));
const minLoop = 0.01;
trimStart = Math.max(0, Math.min(trimStart, Math.max(0, audioDuration - minLoop)));
trimEnd = Math.max(trimStart + minLoop, Math.min(trimEnd, audioDuration));
const _maxLoop = window.SkriblLoopTrim.MAX_LOOP_SECONDS;
if (trimEnd - trimStart > _maxLoop) trimEnd = trimStart + _maxLoop;
return true;
}
function updateTrimUI() {
if (!clampTrim()) return;
if (typeof syncMusicDrawer === 'function') syncMusicDrawer();
}
function attachSegSlider(group){ if(window.SkriblSegSlider) window.SkriblSegSlider.attach(group); }
let audioCtx = null;
let currentAudioBuffer = null;
let loopCrossfadeMs = 0;
let musicFollow = null;
let musicTempo = null;
let loopCutOnSilence = false;
const musicUploadBtn = _authoringCtl('musicUploadBtn');
const musicDetail = document.getElementById('musicDetail');
const musicTabDot = document.getElementById('musicTabDot');
const toast = document.getElementById('toast');
let toastTimer = null;
let toastHideTimer = null;
function showToast(msg, anchorEl, action) {
clearTimeout(toastHideTimer);
toast.hidden = false;
toast.textContent = msg;
let holdMs = 2800;
if (action && action.label && typeof action.onClick === 'function') {
const btn = document.createElement('button');
btn.type = 'button';
btn.className = 'toast-action';
btn.textContent = action.label;
btn.addEventListener('click', () => {
clearTimeout(toastTimer);
toast.classList.remove('show');
toastHideTimer = setTimeout(() => { toast.hidden = true; }, 200);
action.onClick();
});
toast.appendChild(btn);
holdMs = 7000;
}
toast.style.bottom = 'auto';
toast.style.top = '';
const box = (el) => {
if (!el) return null;
const r = el.getBoundingClientRect();
return (r.width || r.height) ? r : null;
};
const anchorRect = box(anchorEl), head = document.querySelector('.header');
const belowHeader = () => {
const h = box(head), d = box(toolBarEl);
let y = h && h.bottom > 0 ? h.bottom : 0;
if (y && d && d.top < y + 8 + toast.offsetHeight) y = Math.max(y, d.bottom);
toast.style.position = 'fixed';
toast.style.top = y ? Math.round(y + 8) + 'px' : 'calc(16px + env(safe-area-inset-top))';
};
if (anchorRect) {
toast.style.position = 'absolute';
const appRect = document.querySelector('.app').getBoundingClientRect();
const rect = anchorRect;
const mid = rect.top - appRect.top + rect.height / 2;
toast.style.top = (mid > appRect.height / 2 ? rect.top - appRect.top - 50 : rect.bottom - appRect.top + 10) + 'px';
const t = toast.getBoundingClientRect();
const hits = (el) => {
const r = box(el);
return r && t.top < r.bottom && t.bottom > r.top && t.left < r.right && t.right > r.left;
};
if (hits(head) || hits(toolBarEl)) belowHeader();
} else {
belowHeader();
}
requestAnimationFrame(() => toast.classList.add('show'));
clearTimeout(toastTimer);
toastTimer = setTimeout(() => {
toast.classList.remove('show');
toastHideTimer = setTimeout(() => { toast.hidden = true; }, 200);
}, holdMs);
}
function isImageFile(file) {
if (skriblHasUsableMime(file)) return SKRIBL_IMAGE_MIMES.has(file.type.toLowerCase());
return SKRIBL_IMAGE_EXTENSIONS.test(file.name || '');
}
let previewingLoop = false;
function updateEraserCursor(x, y) {
const rect = canvas.getBoundingClientRect();
const lg = getCanvasLogicalSize();
const scale = lg.width > 0 && rect.width > 0 ? rect.width / lg.width : 1;
const cursorSize = _eraserSize(size, true) * scale;
eraserCursor.style.width = cursorSize + 'px';
eraserCursor.style.height = cursorSize + 'px';
eraserCursor.style.left = x + 'px';
eraserCursor.style.top = y + 'px';
}
const photoUploadBtn = _authoringCtl('photoUploadBtn');
const photoBgImg = document.getElementById('photoBgImg');
const photoInput = _authoringCtl('photoInput', 'input');
function normalPhotoFit(f) {
return window.SkriblPhotoFit ? window.SkriblPhotoFit.normalise(f) : (f || 'cover');
}
const PHOTO_MAX_EDGE = 2048;
const PHOTO_JPEG_QUALITY = 0.85;
const PHOTO_WEBP_QUALITY = 0.85;
const PHOTO_WEBP_ALPHA_QUALITY = 0.92;
let _webpEncodeSupported = null;
function canEncodeWebP() {
if (_webpEncodeSupported !== null) return _webpEncodeSupported;
try {
const c = document.createElement('canvas');
c.width = 1; c.height = 1;
_webpEncodeSupported = c.toDataURL('image/webp').indexOf('data:image/webp') === 0;
} catch (e) {
_webpEncodeSupported = false;
}
return _webpEncodeSupported;
}
function photoTargetDims(w, h, maxEdge) {
if (!w || !h) return { w: w || 0, h: h || 0 };
const longest = Math.max(w, h);
if (longest <= maxEdge) return { w: w, h: h };
const scale = maxEdge / longest;
return { w: Math.round(w * scale), h: Math.round(h * scale) };
}
function applyPhotoPosition() {
if (!photoBgImg) return;
const cover = photoFit === 'cover';
const ox = cover ? photoOffsetX : 0.5;
const oy = cover ? photoOffsetY : 0.5;
const z = cover ? photoZoom : 1;
photoBgImg.style.objectPosition = (ox * 100) + '% ' + (oy * 100) + '%';
photoBgImg.style.transformOrigin = (ox * 100) + '% ' + (oy * 100) + '%';
photoBgImg.style.transform = z !== 1 ? 'scale(' + z + ')' : '';
}
function enterReposition() {
if (recording) { showToast('Tap Done, then move the photo', document.getElementById('repositionBtn')); return; }
repositioning = true;
const btn = document.getElementById('repositionBtn');
if (btn) { btn.classList.add('active'); btn.setAttribute('aria-pressed', 'true'); }
canvasWrap.classList.add('repositioning');
canvas.style.cursor = 'grab';
showToast('Drag the photo to choose what shows', document.getElementById('repositionBtn'));
}
function exitReposition() {
repositioning = false;
const btn = document.getElementById('repositionBtn');
if (btn) { btn.classList.remove('active'); btn.setAttribute('aria-pressed', 'false'); }
canvasWrap.classList.remove('repositioning');
updateCanvasLockCue();
}
function updateRepositionUI() {
const btn = document.getElementById('repositionBtn');
if (!btn) return;
const loaded = photoBgImg && photoBgImg.style.display !== 'none' && photoBgImg.src;
const available = !!loaded && photoFit === 'cover';
const enabled = available && !recording;
btn.hidden = !available;
btn.disabled = !enabled;
const zoomRow = document.getElementById('photoZoomRow');
if (zoomRow) zoomRow.hidden = !available;
const zoom = document.getElementById('photoZoom');
if (zoom) zoom.disabled = !enabled;
const hint = document.getElementById('repositionHint');
if (hint) {
hint.hidden = !available;
hint.textContent = enabled
? 'In Fill, parts of your image may be cropped. Drag the image to choose which part shows behind your drawing.'
: 'Tap Done, then move the image.';
}
if (!enabled && repositioning) exitReposition();
}
function clampPhotoZoom(v) {
v = Number(v);
return Number.isFinite(v) ? Math.max(1, Math.min(3, v)) : 1;
}
function setZoomSliderUI() {
const z = document.getElementById('photoZoom');
if (!z) return;
const pct = Math.round(photoZoom * 100);
z.value = pct;
const v = document.getElementById('photoZoomVal');
if (v) v.textContent = pct + '%';
if (typeof updateSliderFill === 'function') updateSliderFill(z);
}
function updateSliderFill(input) {
const min = parseFloat(input.min) || 0;
const max = parseFloat(input.max) || 100;
const pct = ((parseFloat(input.value) - min) / (max - min)) * 100;
input.style.setProperty('--slider-fill', pct + '%');
}
function applyPhotoFilter() {
const b = photoBlur_ > 0 ? photoBlur_ : 0, PB = window.SkriblPhotoBlur, own = () => authoredW || canvas.width / devicePixelRatio;
photoBgImg.style.filter = b ? `blur(${b * photoBgImg.clientWidth / own() / (photoFit === 'cover' && photoZoom || 1)}px)` : '';
if (PB) PB.screen(photoBgImg, own, b);
}
const photoOpacityEl = _authoringCtl('photoOpacity', 'input');
const photoBlurEl = _authoringCtl('photoBlur', 'input');
const photoBlurValEl = document.getElementById('photoBlurVal');
function currentSkriblTitle() {
return (window.SkriblName && window.SkriblName.get()) || 'Untitled Skribl';
}
let pendingMusicMeta = null;
let pendingPhotoMeta = null;
function applyPendingMusicSettings(meta) {
if (!meta || !audioEl || !Number.isFinite(audioDuration) || audioDuration <= 0) return;
if (meta.trimStart != null) trimStart = Math.min(meta.trimStart, audioDuration);
if (meta.trimEnd != null) trimEnd = Math.min(meta.trimEnd, audioDuration);
trimEnd = Math.max(trimStart + 0.5, Math.min(trimEnd, audioDuration));
if (meta.crossfadeMs != null) { loopCrossfadeMs = meta.crossfadeMs; if (typeof setCrossfadeUI === 'function') setCrossfadeUI(); }
if (meta.tempo !== undefined) musicTempo = (window.SkriblMusicDrawer ? window.SkriblMusicDrawer.tempoFrom(meta.tempo) : null);
if (meta.follow) musicFollow = SkriblMusicFit.from(meta.follow);
loopCutOnSilence = meta.cut === true;
updateTrimUI();
}
function refreshPendingCards() {
if (!window.SkriblPendingCards) return;
const photoShown = !!(photoBgImg && photoBgImg.style.display !== 'none');
window.SkriblPendingCards.render({
music: { meta: pendingMusicMeta, loaded: !!audioEl, has: !!(audioEl && audioEl._fileName) },
photo: { meta: pendingPhotoMeta, loaded: photoShown, has: !!(photoShown && photoBgImg._fileName) },
});
}
function normalizeSkribl(payload) {
if (!payload || typeof payload !== 'object') return payload;
let frames, playbackMode, fps;
if (Array.isArray(payload.frames) && payload.frames.length) {
frames = payload.frames;
playbackMode = payload.playbackMode || (frames.length > 1 ? 'flip' : 'replay');
fps = payload.fps || 12;
} else {
frames = [{
strokes: payload.strokes || [],
strokeGroups: payload.strokeGroups || [],
baseSnapshot: payload.baseSnapshot || null,
background: payload.background || { color: bgColor },
photo: payload.photo || null,
music: payload.music || null
}];
playbackMode = 'replay';
fps = payload.fps || 12;
}
const f0 = frames[Math.min(frameIndex, frames.length - 1)] || frames[0];
return Object.assign({}, payload, {
schemaVersion: payload.schemaVersion || 2,
playbackMode: playbackMode,
fps: fps,
frames: (window.SkriblPointWrite ? SkriblPointWrite.frames(frames) : frames),
strokes: f0.strokes || [],
strokeGroups: f0.strokeGroups || [],
baseSnapshot: f0.baseSnapshot != null ? f0.baseSnapshot : (payload.baseSnapshot || null),
background: f0.background || payload.background || { color: bgColor },
photo: f0.photo != null ? f0.photo : (payload.photo || null),
music: f0.music != null ? f0.music : (payload.music || null)
});
}
function currentFrameMedia(payload) {
const frames = payload && payload.frames;
const f0 = (Array.isArray(frames) && frames.length) ? frames[0] : null;
return {
music: f0 && f0.music != null ? f0.music : ((payload && payload.music) || null),
photo: f0 && f0.photo != null ? f0.photo : ((payload && payload.photo) || null),
setMusic(value) {
if (f0) f0.music = value; else payload.music = value;
}
};
}
window.SkriblPayload = { currentFrameMedia };
function audioBufferToWavDataURL(buffer, startFrame, frames) { return window.SkriblAudioLoop.audioBufferToWavDataURL(buffer, startFrame, frames); }
function buildLoopChannels(buffer, startFrame, frames, xfadeFrames) { return window.SkriblAudioLoop.buildLoopChannels(buffer, startFrame, frames, xfadeFrames); }
function encodeWavFromChannels(channels, sampleRate) { return window.SkriblAudioLoop.encodeWavFromChannels(channels, sampleRate); }
function buildTrimmedLoopWav() { return window.SkriblAudioLoop.buildTrimmedLoopWav(_loopNow()); }
const _loopNow = () => ({ currentAudioBuffer, audioCtx, trimStart, trimEnd, loopCrossfadeMs, cut: loopCutOnSilence });
function buildLoopAudioBuffer() { return window.SkriblAudioLoop.buildLoopAudioBuffer(_loopNow()); }
const _waLoop = window.SkriblAudioLoop.engine({
ctx: () => audioCtx,
build: () => window.SkriblAudioLoop.loopSource(_loopNow()),
rate: () => previewingLoop ? 1 : musicRate(),
});
function stopWebAudioLoop() { _waLoop.stop(); }
function unlockWebAudio() { return _waLoop.unlock(); }
function startWebAudioLoop(onFail, offset) {
if (!audioCtx || !currentAudioBuffer) return false;
return _waLoop.start(onFail, offset);
}
function webAudioLoopSongTime() { return (trimStart || 0) + _waLoop.elapsed(); }
let mediaBusy = 0;
function beginMediaRead() {
mediaBusy++;
const item = document.getElementById('saveDraftItem');
if (item) { item.disabled = true; item.classList.add('busy'); }
}
function endMediaRead() {
mediaBusy = Math.max(0, mediaBusy - 1);
if (mediaBusy === 0) {
const item = document.getElementById('saveDraftItem');
if (item) { item.disabled = false; item.classList.remove('busy'); }
}
}
function resetMediaForLoad() {
if (typeof stopLoopPreview === 'function') stopLoopPreview();
if (typeof exitReposition === 'function') exitReposition();
if (audioEl) {
audioEl.pause();
if (audioEl._objectUrl) URL.revokeObjectURL(audioEl._objectUrl);
audioEl = null;
}
audioDuration = 0;
trimStart = 0;
trimEnd = 0;
currentAudioBuffer = null;
loopCrossfadeMs = 0;
musicTempo = null; musicFollow = null;
loopCutOnSilence = false;
if (!document.body.classList.contains('player-mode')) {
if (typeof setCrossfadeUI === 'function') setCrossfadeUI();
if (typeof resetMusicView === 'function') resetMusicView();
if (musicDetail) musicDetail.hidden = true;
if (musicInput) musicInput.value = '';
if (musicUploadBtn) musicUploadBtn.classList.remove('loaded');
if (typeof resetMusicToggle === 'function') resetMusicToggle();
if (typeof padMusicRow === 'function') padMusicRow();
if (musicTabDot) musicTabDot.hidden = true;
if (musicRemove) musicRemove.hidden = true;
}
photoBg = null;
if (photoBgImg._objectUrl) { URL.revokeObjectURL(photoBgImg._objectUrl); photoBgImg._objectUrl = null; }
photoBgImg._draftData = null;
photoBgImg._fileName = null;
photoBgImg.src = '';
photoBgImg.style.display = 'none';
photoBgImg.style.filter = '';
photoInput.value = '';
photoFit = 'cover';
photoOpacityVal_ = 1;
photoBlur_ = 0;
if (!document.body.classList.contains('player-mode')) {
photoUploadBtn.classList.remove('loaded');
if (typeof resetPhotoToggle === 'function') resetPhotoToggle();
if (typeof padPhotoRow === 'function') padPhotoRow();
for (const _id of ['photoDetail', 'photoTabDot', 'photoRemove']) {
const _e = document.getElementById(_id);
if (_e) _e.hidden = true;
}
const _opEl = document.getElementById('photoOpacity');
if (_opEl) _opEl.value = 100;
const _opVal = document.getElementById('photoOpacityVal');
if (_opVal) _opVal.textContent = '100%';
const _blEl = document.getElementById('photoBlur');
if (_blEl) {
_blEl.value = 0;
const _blVal = document.getElementById('photoBlurVal');
if (_blVal) _blVal.textContent = '0px';
updateSliderFill(_blEl);
}
}
photoOffsetX = 0.5;
photoOffsetY = 0.5;
photoZoom = 1; setZoomSliderUI();
if (typeof updateRepositionUI === 'function') updateRepositionUI();
}
let skriblLoadSeq = 0;
function loadSkribl(data, said) {
if (!data || (data.version == null && data.schemaVersion == null && !data.frames)) { showToast('That file isn\'t a valid draft', menuBtn); return; }
const loadSeq = ++skriblLoadSeq;
data = normalizeSkribl(data);
if (data.pauseMode) setPauseMode(data.pauseMode);
authorSpeed = data.playSpeed; authorLoop = !!data.playLoop;
takes = data.takes || [];
if (window.SkriblName && data.title && !/^Untitled Skribl$/.test(data.title)) window.SkriblName.set(data.title);
clearCanvas();
resetMediaForLoad();
if (!document.body.classList.contains('player-mode') && data.canvasSize
&& data.canvasSize.cssWidth && data.canvasSize.cssHeight) {
establishEditorCanvas(data.canvasSize.cssWidth, data.canvasSize.cssHeight);
layoutEditorCanvas();
if (window.growBeforePaint) growBeforePaint();
if (window.syncCanvasSeg) window.syncCanvasSeg();
}
if (data.background && data.background.color) {
bgColor = data.background.color;
canvasWrap.style.backgroundColor = bgColor;
if (typeof markBgSwatch === 'function') markBgSwatch(bgColor);
}
bgGrain = grainOf(data.background);
if (window._skriblGrainRow) _skriblGrainRow.show(bgGrain);
markGround();
strokes = (data.strokes || []).slice();
strokeGroups = (data.strokeGroups || []).slice();
wrapAt = (data.wrap && data.wrap.at) | 0; wrapAt = wrapPoints();
{ const f0 = data.frames && data.frames[0]; recolors = (f0 && Array.isArray(f0.recolors)) ? f0.recolors.slice() : []; }
const renderStrokes = () => (window.padPaint || paintStrokesStatic)(
document.body.classList.contains('player-mode') && wrapPoints() ? strokes.slice(0, wrapPoints()) : strokes, inkWhole);
const { width: cw, height: ch } = getCanvasLogicalSize();
unrecordedInk = !!data.baseSnapshot && !strokes.length;
if (data.baseSnapshot) {
preRecordSnapshot = strokes.length ? data.baseSnapshot : null;
const baseImg = new Image();
baseImg.onload = () => {
if (loadSeq !== skriblLoadSeq) return;
ctx.drawImage(baseImg, 0, 0, cw, ch);
renderStrokes();
};
baseImg.src = data.baseSnapshot;
hasContent = true;
} else if (strokes.length) {
renderStrokes();
}
if (strokes.length) {
hasContent = true;
recorded = true;
finishedRecording = true;
playWrap.hidden = false;
postBtn.hidden = false;
postBtn.disabled = false;
updateDrawingTimeLabels();
durationBadge.hidden = false;
} else if (data.baseSnapshot) {
hasContent = true;
if (typeof forgetBlankBase === 'function') forgetBlankBase(data.baseSnapshot);
}
if (data.photo && data.photo.data) {
photoBgImg.src = data.photo.data;
photoBgImg._draftData = data.photo.data;
photoBgImg._fileName = data.photo.name || 'Photo from draft';
photoBgImg.style.display = 'block';
photoFit = normalPhotoFit(data.photo.fit);
const fitMap = { cover: 'cover', contain: 'contain', stretch: 'fill' };
photoBgImg.style.objectFit = fitMap[photoFit] || 'cover';
photoOpacityVal_ = data.photo.opacity != null ? data.photo.opacity : 1;
photoBgImg.style.opacity = photoOpacityVal_;
photoBlur_ = data.photo.blur != null ? data.photo.blur : 0;
const _off = data.photo.offset || {};
photoOffsetX = _off.x != null ? _off.x : 0.5;
photoOffsetY = _off.y != null ? _off.y : 0.5;
photoZoom = clampPhotoZoom(data.photo.zoom);
applyPhotoPosition();
applyPhotoFilter();
if (!document.body.classList.contains('player-mode')) {
if (typeof markPhotoFit === 'function') markPhotoFit(photoFit);
setZoomSliderUI();
if (typeof updateRepositionUI === 'function') updateRepositionUI();
const _pd = document.getElementById('photoDetail');
if (_pd) _pd.hidden = false;
if (photoUploadBtn) photoUploadBtn.classList.add('loaded');
if (typeof padPhotoRow === 'function') padPhotoRow();
const _ptd = document.getElementById('photoTabDot');
if (_ptd) _ptd.hidden = false;
const _prm = document.getElementById('photoRemove');
if (_prm) _prm.hidden = false;
const opEl2 = document.getElementById('photoOpacity');
if (opEl2) {
opEl2.value = Math.round(photoOpacityVal_ * 100);
const _ov = document.getElementById('photoOpacityVal');
if (_ov) _ov.textContent = Math.round(photoOpacityVal_ * 100) + '%';
updateSliderFill(opEl2);
}
const blEl2 = document.getElementById('photoBlur');
if (blEl2) {
blEl2.value = photoBlur_;
const _bv = document.getElementById('photoBlurVal');
if (_bv) _bv.textContent = photoBlur_ + 'px';
updateSliderFill(blEl2);
}
}
}
if (data.music && data.music.data) {
trimStart = data.music.trimStart != null ? data.music.trimStart : 0;
trimEnd = data.music.trimEnd != null ? data.music.trimEnd : null;
loopCrossfadeMs = data.music.crossfadeMs != null ? data.music.crossfadeMs : 0;
musicTempo = (window.SkriblMusicDrawer ? window.SkriblMusicDrawer.tempoFrom(data.music.tempo) : null);
musicFollow = window.SkriblMusicFit ? SkriblMusicFit.from(data.music.follow) : data.music.follow || null;
loopCutOnSilence = data.music.cut === true;
if (data.music.enabled === false) { musicEnabled = false; syncLayerToggle(document.getElementById('musicToggle'), false); }
if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
fetch(data.music.data).then(r => r.arrayBuffer()).then(buf => {
if (loadSeq !== skriblLoadSeq) return;
if (audioEl && audioEl._objectUrl) URL.revokeObjectURL(audioEl._objectUrl);
const blob = new Blob([buf]);
const url = URL.createObjectURL(blob);
audioEl = new Audio(url);
audioEl._objectUrl = url;
audioEl._draftData = data.music.data;
audioEl._fileName = data.music.name || 'Music from draft';
audioEl.addEventListener('loadedmetadata', (e) => {
if (e.target !== audioEl) return;
if (!(audioDuration > 0 && audioDuration < Infinity)) audioDuration = audioEl.duration;
if (trimEnd == null && audioEl.duration < Infinity) trimEnd = Math.min(audioEl.duration, 20);
clampTrim();
if (!document.body.classList.contains('player-mode')) {
if (typeof setCrossfadeUI === 'function') setCrossfadeUI();
if (musicDetail) musicDetail.hidden = false;
if (musicUploadBtn) musicUploadBtn.classList.add('loaded');
if (typeof padMusicRow === 'function') padMusicRow();
if (musicTabDot) musicTabDot.hidden = false;
const _mr = document.getElementById('musicRemove');
if (_mr) _mr.hidden = false;
updateTrimUI();
}
});
audioCtx.decodeAudioData(buf.slice(0)).then(audioBuffer => {
if (loadSeq !== skriblLoadSeq) return;
const PA = window.SkriblPostedAudio, at = PA ? 0 : SkriblHold.songAt(audioBuffer);
currentAudioBuffer = PA ? PA.opened(audioBuffer, data.music) : audioBuffer;
audioDuration = currentAudioBuffer.duration;
if (trimEnd == null) trimEnd = Math.min(audioDuration, 20);
trimStart += at; trimEnd += at;
clampTrim();
if (window._skriblLateAudio) window._skriblLateAudio();
if (!document.body.classList.contains('player-mode') && typeof syncMusicDrawer === 'function') {
setTimeout(syncMusicDrawer, 60);
}
}).catch(e => console.warn('skribl: music decode failed', e));
}).catch(e => console.warn('skribl: music fetch failed', e));
}
updateEmptyHint();
updateCanvasLockCue();
if (!document.body.classList.contains('player-mode')) {
if (said !== false) showToast(said || 'Draft loaded', menuBtn);
setTimeout(() => {
if (loadSeq !== skriblLoadSeq) return;
if (typeof writeAutosave === 'function') writeAutosave();
}, 300);
}
}
function showPlayerError(msg, canRetry) {
document.body.classList.add('player-mode');
const shell = document.getElementById('playerShell');
if (shell) shell.hidden = true;
const err = document.getElementById('playerError');
if (!err) { showToast(msg, null); return; }
canvasWrap.hidden = true;
if (window.SKRIBL_WORDS) msg = msg.replace('Skribl', SKRIBL_WORDS.piece);
const m = document.getElementById('playerErrorMsg');
if (m && msg) m.textContent = msg;
err.hidden = false;
const retry = document.getElementById('playerRetryBtn');
if (retry) retry.hidden = canRetry === false;
if (retry && !retry._wired) {
retry._wired = true;
retry.addEventListener('click', () => location.reload());
}
}
(async function initPlayer() {
const mode = (typeof window !== 'undefined' && window.SKRIBL_MODE) || null;
const hashMatch = (location.hash || '').match(/^#skribl=(.+)$/);
let authorW = 0, authorH = 0, fsFull = false;
let post;
if (mode === 'player' && window.SKRIBL_PLAYER_ID) {
document.body.classList.add('player-mode');
if (window.SKRIBL_PLAYER_PRE) playerPre(window.SKRIBL_PLAYER_PRE);
const apiBase = window.SKRIBL_API_BASE;
const pid = window.SKRIBL_PLAYER_ID;
try {
const res = await fetch(apiBase + '/' + encodeURIComponent(pid));
if (!res.ok) {
showPlayerError(res.status === 404 ? "This Skribl couldn't be found." : "Couldn't load this Skribl.", res.status !== 404);
return;
}
post = await res.json();
} catch (e) { showPlayerError("Couldn't load this Skribl."); return; }
} else if (hashMatch) {
const id = decodeURIComponent(hashMatch[1]);
try {
const raw = localStorage.getItem('skribl_post_' + id);
if (!raw) { showPlayerError("This Skribl isn't saved on this device."); return; }
post = JSON.parse(raw);
} catch (e) { showPlayerError("Couldn't load this Skribl."); return; }
} else {
return;
}
const raw = post && post.skribl ? post.skribl : post;
if (!raw || (raw.version == null && raw.schemaVersion == null && !raw.frames)) { showPlayerError('This Skribl looks invalid.'); return; }
const data = normalizeSkribl(raw);
if (!data || (data.version == null && data.schemaVersion == null && !data.frames)) { showPlayerError('This Skribl looks invalid.'); return; }
document.body.classList.add('player-mode');
const shell = document.getElementById('playerShell');
if (shell) shell.hidden = false;
const titleEl = document.getElementById('playerTitle');
const capEl = document.getElementById('playerCaption');
const named = post.title || data.title;
if (titleEl && named && named !== 'Untitled Skribl') titleEl.textContent = named;
if (capEl) {
const c = post.caption || '';
capEl.textContent = c;
capEl.hidden = !c;
capWire();
}
{
const cta = document.querySelector('.player-cta'), flip = data.playbackMode === 'flip';
const pid = (mode === 'player' && window.SKRIBL_PLAYER_ID) || '';
let mine = !!hashMatch;
try { mine = mine || JSON.parse(localStorage.getItem('skribl_posted_v1') || '[]').some(e => e && e.id === pid); } catch (e) {}
if (cta && mine) {
const to = new URL(flip ? cta.dataset.flip : cta.dataset.pad, location.href);
cta.href = to.href;
cta.innerHTML = '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M15 18l-6-6 6-6"/></svg>Back to ' + (flip ? 'Flip' : 'Pad');
cta.addEventListener('click', (e) => {
let r = null;
try { r = new URL(document.referrer); } catch (_) {}
if (r && history.length > 1 && r.origin === to.origin && r.pathname === to.pathname) { e.preventDefault(); history.back(); }
});
}
}
const cs = data.canvasSize || {};
authorW = Math.round(cs.cssWidth || canvas.getBoundingClientRect().width || 320);
authorH = Math.round(cs.cssHeight || canvas.getBoundingClientRect().height || 320);
function playerReservedV() {
const shellEl = document.getElementById('playerShell');
const appEl = document.querySelector('.app');
if (!shellEl || shellEl.hidden || !appEl) return 300;
const cs = getComputedStyle(appEl);
const padV = (parseFloat(cs.paddingTop) || 0) + (parseFloat(cs.paddingBottom) || 0);
const gap = (parseFloat(cs.rowGap) || parseFloat(cs.gap) || 0);
const tc = document.getElementById('playerCaption');
const open = tc && tc._shut ? Math.max(0, tc.getBoundingClientRect().height - tc._shut) : 0;
return shellEl.getBoundingClientRect().height + padV + gap - open;
}
function playerFitScale() {
if (fsFull) return Math.min(canvasWrap.clientWidth / authorW, canvasWrap.clientHeight / authorH);
const appEl = document.querySelector('.app');
let availW = Math.max(120, window.innerWidth - 40);
if (appEl) {
const r = appEl.getBoundingClientRect();
if (r.width > 0) {
const cs = getComputedStyle(appEl);
const insetX = (parseFloat(cs.paddingLeft) || 0) + (parseFloat(cs.paddingRight) || 0)
+ (parseFloat(cs.borderLeftWidth) || 0) + (parseFloat(cs.borderRightWidth) || 0);
availW = Math.max(120, r.width - insetX);
}
}
const availH = Math.max(96, window.innerHeight - playerReservedV());
return Math.min(1, availW / authorW, availH / authorH);
}
function layoutPlayerCanvas() {
const scale = playerFitScale();
const dispW = Math.round(authorW * scale);
const dispH = Math.round(authorH * scale);
canvasWrap.style.width = dispW + 'px';
canvasWrap.style.height = dispH + 'px';
canvas.style.width = dispW + 'px';
canvas.style.height = dispH + 'px';
canvasWrap.style.setProperty('--dw', dispW + 'px');
canvasWrap.style.setProperty('--dh', dispH + 'px');
layGrain();
}
function capWire() {
const tc = document.getElementById('playerCaption'), btn = document.getElementById('playerCapMore');
if (!tc || !btn || !window.SkriblCapMore) return;
SkriblCapMore.attach(tc, btn);
SkriblCapMore.sync(tc);
if (!tc._watch && (tc._watch = SkriblCapMore.watcher(layoutPlayerCanvas))) tc._watch.observe(tc);
}
function playerPre(pre) {
const shell = document.getElementById('playerShell'), box = document.getElementById('playerPoster');
if (shell) shell.hidden = false;
document.body.classList.add('player-pending');
authorW = pre.w; authorH = pre.h;
const track = document.getElementById('playerProgress'), line = pre.line;
if (track) track.classList.add('rl-scrub');
madeOverMs = (line && line.over) || 0;
sittingFracs = line && line.begins && line.play ? line.begins.map(v => v / line.play) : null;
if (line && window.SkriblReplayLine) SkriblReplayLine.attach(document.getElementById('playerLine'), {
choice: () => SkriblReplayLine.fromPost(line.speed, line.drawn, line.intime), playMs: () => line.play, drawnMs: () => line.drawn, inTime: () => !!line.intime,
madeMs: () => madeOverMs });
capWire();
layoutPlayerCanvas();
addEventListener('resize', layoutPlayerCanvas);
if (!box) return;
const img = box.firstChild;
const k = Math.min(1092 / authorW, 492 / authorH), dw = Math.round(authorW * k), dh = Math.round(authorH * k);
const dx = Math.round((1200 - dw) / 2), dy = Math.round((546 - dh) / 2), p = (n, of) => n / of * 100 + '%';
Object.assign(img.style, { width: p(1200, dw), height: p(630, dh), left: p(-dx, dw), top: p(-dy, dh),
clipPath: `inset(${p(dy + 2, 630)} ${p(1202 - dx - dw, 1200)} ${p(632 - dy - dh, 630)} ${p(dx + 2, 1200)} round ${p(16, 1200)}/${p(16, 630)})` });
inkWhole = () => {
inkWhole = null;
if (box.hidden) return box.remove();
box.classList.add('gone');
setTimeout(() => box.remove(), 400);
};
const show = () => { if (inkWhole) box.hidden = false; };
if (img.complete && img.naturalWidth) show(); else img.addEventListener('load', show, { once: true });
}
let lastFlipDrawn = -1;
let lastShown = null;
let flipBitmaps = null;
let flipUnderCv = null;
function sizePlayerCanvas() {
const dpr = window.devicePixelRatio || 1;
layoutPlayerCanvas();
canvas.width = Math.round(authorW * dpr);
canvas.height = Math.round(authorH * dpr);
ctx.setTransform(1, 0, 0, 1, 0, 0);
ctx.scale(dpr, dpr);
lastFlipDrawn = -1;
lastShown = null;
flipBitmaps = null;
flipUnderCv = null;
}
sizePlayerCanvas();
window.addEventListener('resize', layoutPlayerCanvas);
window.addEventListener('orientationchange', layoutPlayerCanvas);
if (window.ResizeObserver) {
const shellEl = document.getElementById('playerShell');
if (shellEl) new ResizeObserver(() => layoutPlayerCanvas()).observe(shellEl);
}
const fetchJs = src => new Promise(r => { const s = document.createElement('script'); s.src = src; s.onload = s.onerror = r; document.head.appendChild(s); });
if (!window.SkriblGrain && window.SKRIBL_GRAIN && grainOf(data.background)
&& [data].concat(data.frames || []).some(f => (f.strokes || []).some(q => q.pen))) await fetchJs(window.SKRIBL_GRAIN);
if (!window.SkriblWatercolor && window.SKRIBL_WATERCOLOR
&& [data].concat(data.frames || []).some(f => (f.strokes || []).some((q, k) => (q.start || !k) && q.pen === 'water'))) await fetchJs(window.SKRIBL_WATERCOLOR);
let paintIn;
const many = data.playbackMode === 'flip' && (data.frames || []).length > 1;
if (inkWhole && window.SkriblWatercolor && SkriblWatercolor.has(data.strokes) && !many) {
const go = inkWhole; let n = 0;
inkWhole = () => { if (++n > 1 && inkWhole) go(); };
paintIn = () => { paintIn = null; if (inkWhole) inkWhole(); };
}
loadSkribl(data);
if (inkWhole && !strokes.length && !data.baseSnapshot) inkWhole();
if (recolors.length && !window.SkriblRecolorPlay && window.SKRIBL_RECOLORPLAY) await fetchJs(window.SKRIBL_RECOLORPLAY);
if (photoBlur_ > 0 && window.SKRIBL_PHOTOBLUR) { await Promise.all(window.SKRIBL_PHOTOBLUR.map(fetchJs)); applyPhotoFilter(); }
if (bgGrain && !window.SkriblGrain && window.SKRIBL_GRAIN) { await fetchJs(window.SKRIBL_GRAIN); layGrain(); }
const timeline = buildPlaybackTimeline();
timeline.water = many ? null : waterFor(strokes, timeline);
if (timeline.water) {
water = timeline.water; layWater();
const rest = () => {
if (paintIn && (timeline.water.played || timeline.water.laid())) paintIn();
if (timeline.water.played) return;
const w = timeline.water, until = performance.now() + 12;
const done = wrapPoints() ? w.reach(wrapPoints(), until) : w.end(until);
drawWater();
if (!done) requestAnimationFrame(rest);
};
requestAnimationFrame(rest);
}
const isFlip = data.playbackMode === 'flip' && Array.isArray(data.frames) && data.frames.length > 1;
const flipFrames = isFlip ? data.frames : null;
const flipFps = data.fps || 12;
const _hold = (typeof window !== 'undefined' && window.SkriblHold) ? window.SkriblHold : null;
const songClk = _hold ? _hold.songClock() : null;
const _drawOf = f => !!(f && f.draw === true);
const flipMs = isFlip
? (flipFrames.map(f => {
const h = Math.round(Number(f && f.hold));
return (1000 / flipFps) * ((isFinite(h) && h >= 1) ? Math.min(h, 8) : 1);
}))
: null;
const flipPlan = (isFlip && _hold && _hold.plan) ? _hold.plan(flipFrames, flipFps, data.loop) : null;
const flipDurMs = isFlip
? (flipPlan ? flipPlan.cycle : Math.max(1, flipMs.reduce((a, b) => a + b, 0)))
: 0;
const flipUnder = (isFlip && _hold && _hold.underOf) ? _hold.underOf(data.under, flipFrames.length) : null;
const flipUnderAt = i => !!flipUnder && i >= flipUnder.from && i <= flipUnder.to;
function flipUnderReady() {
if (!flipUnder || flipUnderCv) return;
const s = getCanvasLogicalSize(), fu = flipFrames[flipUnder.page];
ctx.clearRect(0, 0, s.width, s.height);
if (fu && Array.isArray(fu.strokes) && fu.strokes.length) { if (window.SkriblWatercolor) SkriblWatercolor.pageWater(ctx, fu.strokes, pageWo()); paintStrokesStatic(fu.strokes); }
flipUnderCv = document.createElement('canvas');
flipUnderCv.width = canvas.width; flipUnderCv.height = canvas.height;
flipUnderCv.getContext('2d').drawImage(canvas, 0, 0);
lastFlipDrawn = -1;
}
function flipUnderPaint(i) {
if (!flipUnderAt(i) || !flipUnderCv) return;
const s = getCanvasLogicalSize();
ctx.save();
ctx.globalCompositeOperation = 'destination-over';
ctx.drawImage(flipUnderCv, 0, 0, s.width, s.height);
ctx.restore();
}
function flipIndexAt(cycT) {
let e = Number(cycT); if (!(e >= 0)) e = 0;
let acc = 0;
for (let i = 0; i < flipMs.length; i++) {
acc += flipMs[i];
if (e < acc) return i;
}
return flipMs.length - 1;
}
let nibUp = null;
function flipNibAt(p) { if (nibUp) nibUp(running ? p : null); }
function drawFlipFrame(fi, prog) {
const at = Math.max(0, Math.min(flipFrames.length - 1, fi));
lastShown = { index: at, progress: prog };
const fr0 = flipFrames[at];
if (flipUnderAt(at)) flipUnderReady();
if (_hold && _drawOf(fr0)) {
const s0 = getCanvasLogicalSize();
ctx.clearRect(0, 0, s0.width, s0.height);
const pts = (fr0 && Array.isArray(fr0.strokes)) ? fr0.strokes : [];
let n = 0, dry = true;
if (pts.length) {
n = _hold.dueCount(fr0, prog);
if (window.SkriblWatercolor) dry = SkriblWatercolor.pageDraws(ctx, pts, n, pageWo());
if (n) paintStrokesStatic(pts.slice(0, n));
}
if (!dry) requestAnimationFrame(() => { if (!running && lastShown && lastShown.index === at && lastShown.progress === prog) drawFlipFrame(at, prog); });
flipUnderPaint(at);
flipNibAt(n > 0 && n < pts.length ? pts[n - 1] : null);
lastFlipDrawn = -1;
return;
}
flipNibAt(null);
if (at === lastFlipDrawn) return;
const s = getCanvasLogicalSize();
const FB = window.SkriblFrameBitmap;
if (FB && !flipBitmaps) flipBitmaps = FB.store();
const hit = FB ? FB.get(flipBitmaps, at) : null;
ctx.clearRect(0, 0, s.width, s.height);
if (hit) { ctx.drawImage(hit, 0, 0, s.width, s.height); lastFlipDrawn = at; return; }
const fr = flipFrames[at];
if (fr && Array.isArray(fr.strokes) && fr.strokes.length) {
if (window.SkriblWatercolor) SkriblWatercolor.pageWater(ctx, fr.strokes, pageWo());
paintStrokesStatic(fr.strokes);
flipUnderPaint(at);
if (FB) {
const dpr = window.devicePixelRatio || 1;
const rect = canvas.getBoundingClientRect();
const sz = FB.captureSize(canvas.width, canvas.height,
rect.width * dpr, rect.height * dpr);
if (FB.wants(flipBitmaps, fr.strokes.length, sz.w, sz.h))
FB.capture(flipBitmaps, at, canvas, sz.w, sz.h);
}
} else flipUnderPaint(at);
lastFlipDrawn = at;
}
if (isFlip && _hold && _hold.posterOf) {
const w = data.wrap && data.wrap.page;
restoreSeq++; drawFlipFrame(Number.isInteger(w) && w >= 0 && w < flipFrames.length ? w : _hold.posterOf(flipFrames, data.under), 1);
}
const totalMs = isFlip ? flipDurMs : (timeline.length ? timeline[timeline.length - 1].playT : 0);
const songMs = isFlip ? musicFollow && musicFollow.ms || 0 : timeline.thru ? totalMs : 0;
const flipEndMs = flipDurMs * Math.max(1, Math.ceil(songMs / flipDurMs - 0.01));
const G = window.SKRIBL_PAPER_GROUND;
let paper = window.SKRIBL_PLAYER_ID && data.wrap && data.wrap.paper && (G ? document.createElement('canvas') : new Image());
if (paper) {
paper.alt = '';
paper.className = 'wrap-paper';
paper.style.cssText = 'position:absolute;inset:0;margin:auto;width:var(--dw,100%);height:var(--dh,100%);pointer-events:none;z-index:2;opacity:' + (1 - (data.wrap.paper.see | 0) / 100);
if (G) paper.style.background = G;
else paper.src = window.SKRIBL_PLAYER_BASE + '/' + encodeURIComponent(window.SKRIBL_PLAYER_ID) + '/paper';
canvasWrap.appendChild(paper);
}
let opener = null;
if (paper && window.SKRIBL_WRAPOPEN) fetchJs(window.SKRIBL_WRAPOPEN).then(() => { if (paper && window.SkriblWrapOpen) opener = SkriblWrapOpen.cover(paper, data.wrap.paper, () => play(), pPlay, nib); });
const giftTune = !!(paper && data.wrap.paper.tune === true && window.SKRIBL_GIFTTUNE);
const giftSrc = window.SKRIBL_PLAYER_BASE + '/' + encodeURIComponent(window.SKRIBL_PLAYER_ID) + '/paper/tune';
if (giftTune) fetchJs(window.SKRIBL_GIFTTUNE).then(() => { if (!muted && window.SkriblGiftTune) SkriblGiftTune.ask(giftSrc); });
let gift = null, musicAt = 0, musicXf = 0;
const unwrap = (quick) => {
let lead = 0, took = 0;
if (opener) { lead = opener.open(quick); took = opener.took; }
else if (paper) paper.remove();
if (paper && !quick && giftTune && !muted && window.SkriblGiftTune) {
gift = SkriblGiftTune.start({
ctx: audioCtx, on: !muted, music: !!(audioCtx && post.hasAudio),
src: giftSrc, fade: data.wrap.paper.fade,
ms: took,
ended: () => syncAudioSession() });
if (gift && gift.at) { musicAt = gift.at; musicXf = gift.xf; }
}
paper = opener = null;
return lead;
};
const giftOff = () => {
if (gift) gift.stop();
gift = null;
musicAt = musicXf = 0;
};
let lapping = false;
const pPlay = document.getElementById('playerPlayBtn');
const pRestart = document.getElementById('playerRestartBtn');
const pLoop = document.getElementById('playerLoopBtn');
const pMute = document.getElementById('playerMuteBtn');
const pFull = document.getElementById('playerFullBtn');
const pCopy = document.getElementById('playerCopyBtn');
const pFill = document.getElementById('playerProgressFill');
const pTrack = document.getElementById('playerProgress');
const pAt = document.getElementById('playerAt');
const pDur = document.getElementById('playerDur');
const clock = SkriblReplayLine.clock;
const _map = isFlip ? null : SkriblReplayLine.clockMap(timeline, strokes);
const atMs = ms => _map ? _map(ms) : ms;
if (pDur) pDur.textContent = clock(atMs(totalMs));
const pSit = !isFlip && sittingFracs && pDur ? pDur.parentNode.insertBefore(document.createElement('span'), pDur) : null;
let strip = null;
const ICON_PLAY_P = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>';
const ICON_PAUSE_P = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/></svg>';
const ICON_SOUND_P = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 5 6 9H2v6h4l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M19 5a9 9 0 0 1 0 14"/></svg>';
const ICON_MUTED_P = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 5 6 9H2v6h4l5 4z"/><path d="m16 9 5 6"/><path d="m21 9-5 6"/></svg>';
let running = false;
let queued = false, flipWarm = null;
let rafId = null;
let elapsedBase = 0;
let segStart = 0;
let waitAudio = false;
let idx = 0;
let loop = !!data.playLoop;
let strokeComp = null;
let muted = false;
let _fade = null;
let _smart = null, _smartWas = null;
let barAt = 0;
const seekCache = (!isFlip && timeline.length && window.SkriblSeekCache)
? SkriblSeekCache.make(canvas, timeline) : null;
function setPlayIcon() {
if (!pPlay) return;
pPlay.innerHTML = running || queued ? ICON_PAUSE_P : ICON_PLAY_P;
pPlay.setAttribute('aria-label', running || queued ? 'Pause' : 'Play');
if (_fade && !running) _fade.poke();
const now = running || queued;
if (_smart && now !== _smartWas) { _smartWas = now; _smart.read(); }
}
function setProgress(frac) {
barAt = frac;
if (pFill) pFill.style.width = Math.max(0, Math.min(1, frac)) * 100 + '%';
if (pAt) pAt.textContent = clock(atMs(Math.max(0, Math.min(1, frac)) * totalMs));
if (pSit) pSit.textContent = SkriblReplayLine.sitting(sittingFracs, frac);
if (strip) strip.paint(frac);
if (pTrack && window.SkriblScrub) window.SkriblScrub.sync(pTrack, frac);
}
const nib = document.createElement('div');
nib.className = 'player-nib';
nib.hidden = true;
if (canvasWrap) canvasWrap.appendChild(nib);
function nibGeom() {
const cr = canvas.getBoundingClientRect();
const wr = canvasWrap.getBoundingClientRect();
return { s: (authorW && cr.width) ? cr.width / authorW : 1,
ox: cr.left - wr.left, oy: cr.top - wr.top };
}
function showNibAtIndex(nextIdx) { showNibAt(nibOf(timeline, nextIdx)); }
function showNibAt(p) {
if (!p) { nib.hidden = true; return; }
const g = nibGeom();
const s = g.s;
nib.style.setProperty('--nb',
Math.max(5, Math.min(90, 1.9 * (p.size || 8) * s)) + 'px');
nib.style.left = (g.ox + p.x * s) + 'px';
nib.style.top = (g.oy + p.y * s) + 'px';
nib.classList.toggle('erase', !!p.erase);
if (!p.erase) nib.style.setProperty('--nib-rgb', nibRGB(p.color));
nib.hidden = false;
}
function hideNib() { nib.hidden = true; }
nibUp = showNibAt;
window.addEventListener('resize', () => { if (!nib.hidden) showNibAtIndex(idx); });
let paSource = null, paFade = null, paGain = null, paBuffer = null, paGen = 0;
function paLoopBuffer() {
if (!paBuffer) {
try { paBuffer = SkriblAudioLoop.loopSource(_loopNow()); } catch (e) {
console.warn('skribl: loop buffer build failed', e);
paBuffer = null;
}
}
return paBuffer;
}
function paStop() {
paGen++;
if (audioEl && !audioEl.paused) { try { audioEl.pause(); } catch (e) {} }
if (paSource) { SkriblAudioLoop.fadeOut(paSource, paFade); paSource = paFade = null; }
if (songClk) songClk.ended();
}
function paStartAtElapsed(drawAt) {
if (!audioCtx || waitAudio) return false;
let elapsedMs = drawAt / replayRate * musicRate();
const buf = paLoopBuffer();
if (!buf) return false;
paStop();
const gen = ++paGen;
const mk = () => {
if (gen !== paGen || !audioCtx || audioCtx.state !== 'running') return false;
if (running) elapsedMs = (drawAt = elapsedBase + segElapsed()) / replayRate * musicRate();
if (!paGain) { paGain = audioCtx.createGain(); paGain.gain.value = muted ? 0 : 1; paGain.connect(audioCtx.destination); }
const dur = buf.to - buf.from;
const offset = dur > 0 ? (((elapsedMs / 1000) % dur) + dur) % dur : 0;
const src = audioCtx.createBufferSource();
src.buffer = buf.buffer; src.loop = true; src.loopStart = buf.from; src.loopEnd = buf.to;
try { src.playbackRate.value = musicRate(); } catch (e) {}
const fade = SkriblAudioLoop.fadeIn(audioCtx, src, paGain);
if (musicXf && window.SkriblGiftTune) { SkriblGiftTune.rise(fade, musicXf); musicXf = 0; }
try { src.start(fade.at, buf.from + (dur > 0 ? (offset + SkriblAudioLoop.LEAD * musicRate()) % dur : 0)); } catch (e) { fade.disconnect(); return false; }
paSource = src; paFade = fade;
if (songClk && musicRate() === replayRate) songClk.began(audioCtx, drawAt, replayRate, fade.at - SkriblAudioLoop.LEAD);
return true;
};
if (audioCtx.state === 'running') return mk();
const nativeFallback = (why) => {
if (gen !== paGen) return;
paGen++;
console.warn('skribl: player web audio unavailable — ' + why + ' — using native audio');
if (!audioEl) return;
try {
const dur = buf.to - buf.from;
const off = dur > 0 ? (((elapsedMs / 1000) % dur) + dur) % dur : 0;
audioEl.currentTime = trimStart + off;
audioEl.loop = true;
const pp = audioEl.play();
if (pp && pp.catch) pp.catch((e) => console.warn('skribl: native audio failed too', e));
} catch (e) { console.warn('skribl: native audio failed too', e); }
};
let p = null;
try { p = audioCtx.resume(); } catch (e) { nativeFallback('resume threw'); return false; }
if (p && p.then) {
let settled = false;
p.then(() => { settled = true; if (!mk()) nativeFallback('context not running after resume'); },
(e) => { settled = true; nativeFallback('resume rejected: ' + ((e && e.message) || e)); });
setTimeout(() => { if (!settled && !paSource) nativeFallback('resume never settled'); }, 600);
} else if (!mk()) {
nativeFallback('synchronous resume did not reach running');
}
return false;
}
function audioStart() { paStartAtElapsed(elapsedBase); }
function audioPause() { paStop(); }
let wasRunning = false;
function seekTo(frac) {
unwrap(true);
giftOff();
frac = Math.max(0, Math.min(1, frac));
const targetMs = totalMs * frac;
cancelAnimationFrame(rafId);
running = false;
setPlayIcon();
if (isFlip) {
const cycT = flipDurMs ? (targetMs % flipDurMs) : 0;
const end = frac === 1 && flipEnds();
if (end) flipLast();
else if (flipPlan) {
const _s = _hold.displayAt(flipPlan, flipFrames, targetMs, null);
drawFlipFrame(_s.index, _s.progress); lastShown.slot = _s.slot;
} else drawFlipFrame(flipIndexAt(cycT), 0);
elapsedBase = end ? 0 : targetMs; setProgress(frac); hideNib();
return;
}
elapsedBase = targetMs;
setProgress(frac);
seekCanvas(seekCache, timeline, targetMs, idx, strokeComp, (i, comp) => {
idx = i; strokeComp = comp;
showNibAtIndex(idx);
if (queued) { queued = false; play(); }
}, (i, comp) => { idx = i; strokeComp = comp; showNibAtIndex(idx); });
}
window.__skriblPlayerSeek = (f) => {
seekTo(f);
return new Promise((res) => { const t = () => seekRacing() ? requestAnimationFrame(t) : res({ idx, ms: elapsedBase,
held: seekCache ? seekCache.held() : null, drawn: seekCache ? seekCache.drawn() : null, gap: seekCache ? seekCache.gap() : null }); t(); });
};
window.__skriblPlayerPage = () => lastFlipDrawn;
if (isFlip && window.SkriblWatercolor && SkriblWatercolor.ahead) {
const w = data.wrap && data.wrap.page, rest = Number.isInteger(w) && w >= 0 && w < flipFrames.length ? w
: (_hold && _hold.posterOf ? _hold.posterOf(flipFrames, data.under) : 0);
flipWarm = SkriblWatercolor.ahead(flipFrames, [rest].concat(flipUnder ? [flipUnder.page] : []), pageWo, () => {
flipWarm = null;
if (queued && !seekRacing()) { queued = false; play(); }
});
}
if (pTrack && window.SkriblScrub) {
window.SkriblScrub.attach(pTrack, {
seek: (f) => seekTo(f),
frac: () => isFlip ? barAt : totalMs ? Math.min(1, elapsedBase / totalMs) : 0,
});
}
function segElapsed() {
return (performance.now() - segStart) * replayRate;
}
function flipEnds() { return !(flipPlan && flipPlan.forever); }
function flipLast() { drawFlipFrame(flipPlan ? flipPlan.slots[flipPlan.slots.length - 1] : flipFrames.length - 1, 1); }
function frame() {
let elapsed = elapsedBase + segElapsed();
if (elapsed < 0) { rafId = requestAnimationFrame(frame); return; }
if (waitAudio && performance.now() >= musicAt) { waitAudio = false; audioStart(); }
if (songClk) { const t = songClk.at(elapsed); elapsedBase += t - elapsed; elapsed = t; }
if (songMs && !(isFlip && loop) && paSource && !paSource.over && songMs - elapsed < 500 * replayRate && musicRate() === replayRate) paSource.over = !SkriblAudioLoop.fadeOut(paSource, paFade, songClk.when(songMs));
if (isFlip) {
const cycT = flipDurMs ? (elapsed % flipDurMs) : 0;
const _d = flipPlan ? _hold.displayAt(flipPlan, flipFrames, elapsed, lastShown)
: { index: flipIndexAt(cycT), progress: 0 };
drawFlipFrame(_d.index, _d.progress);
if (flipPlan) lastShown.slot = _d.slot;
setProgress(flipDurMs ? (flipPlan ? _hold.wrapMs(flipPlan, elapsed) : cycT) / flipDurMs : 1);
if (!loop && flipEnds() && elapsed >= flipEndMs) { flipLast(); onEnded(); return; }
rafId = requestAnimationFrame(frame);
return;
}
if (timeline.water && !(paSource && musicRate() === replayRate)) elapsed = waterHold(timeline, elapsed, d => segStart += d);
idx = replayStep(seekCache, timeline, idx, elapsed, strokeComp);
setProgress(totalMs ? elapsed / totalMs : 1);
showNibAtIndex(idx);
if (idx < timeline.length) rafId = requestAnimationFrame(frame);
else if (!waterEnd(timeline)) rafId = requestAnimationFrame(frame);
else { if (strokeComp) { strokeComp.finish(); strokeComp.present(); showNibAtIndex(idx); } onEnded(); }
}
window._skriblLateAudio = () => { if (running) paStartAtElapsed(elapsedBase + segElapsed()); };
function play() {
if (running || (!timeline.length && !isFlip)) return;
if (!lapping) giftOff();
const lead = unwrap();
document.body.classList.remove('playback-paused');
if (audioCtx && audioCtx.state === 'suspended') {
try { audioCtx.resume(); } catch (e) { console.warn('skribl: resume threw', e); }
}
const fresh = !(isFlip ? elapsedBase : idx);
const begin = () => {
running = true;
if (fresh) strokeComp = strokeCompositor(ctx, canvas);
segStart = performance.now() + lead;
waitAudio = elapsedBase + segElapsed() < 0 || performance.now() < musicAt;
audioStart();
rafId = requestAnimationFrame(frame);
setPlayIcon();
};
syncAudioSession(true);
if (seekRacing() || flipWarm) { queued = true; setPlayIcon(); return; }
if (fresh) {
elapsedBase = 0;
setProgress(0);
hideNib();
clearAndRestore(begin);
} else {
begin();
}
}
const audibleNow = (willRun) =>
((post.hasAudio && (willRun === undefined ? running : willRun)) || !!(gift && gift.playing())) && !muted;
function syncAudioSession(willRun) {
const s = window.SkriblAudioSession;
if (!s) return;
if (audibleNow(willRun)) s.claim(); else s.release();
}
function pause() {
if (queued) { queued = false; setPlayIcon(); syncAudioSession(); }
if (!running) return;
running = false;
cancelAnimationFrame(rafId);
elapsedBase = Math.max(0, elapsedBase + segElapsed());
giftOff();
audioPause();
setPlayIcon();
syncAudioSession();
}
function restart() {
cancelAnimationFrame(rafId);
running = false;
queued = false;
seekStop();
audioPause();
elapsedBase = 0;
idx = 0;
play();
}
function onEnded() {
running = false;
document.body.classList.remove('playback-paused');
audioPause();
setProgress(1);
hideNib();
elapsedBase = 0;
idx = 0;
if (loop) { lapping = true; restart(); lapping = false; } else { setPlayIcon(); syncAudioSession(); }
}
if (pPlay) pPlay.addEventListener('click', () => {
running || queued ? pause() : play();
});
if (pRestart) pRestart.addEventListener('click', restart);
const _fsExit = document.getElementById('playerFullExit');
if (pFull && _fsExit && window.SkriblImmersive) {
pFull.hidden = false;
const _bar = document.getElementById('playerBar');
let _barHome = null;
_fade = window.SkriblChromeFade && SkriblChromeFade.attach(canvasWrap, { tapWakes: true,
awake: () => !(running || queued) && barAt < 1 || !!(_bar && _bar.querySelector('[aria-expanded="true"]')) });
_smart = _bar && window.SkriblSmartFade ? SkriblSmartFade.full(_bar, {
canvas: () => canvas,
photo: () => !!(photoBgImg && photoBgImg.src && photoBgImg.style.display !== 'none'),
glass: '.player-btn:not(.primary), .rl-speed',
words: '.player-time > span, .rl-drawn, .rl-m, .rl-skip',
also: [_fsExit]
}) : null;
const _syncFull = on => {
fsFull = on;
pFull.setAttribute('aria-pressed', '' + on);
pFull.setAttribute('aria-label', on ? 'Leave full screen' : 'Full screen');
if (_bar) {
if (on) {
if (!_barHome) _barHome = _bar.nextSibling;
canvasWrap.appendChild(_bar);
} else {
const shell = document.getElementById('playerShell');
if (shell) shell.insertBefore(_bar, _barHome);
}
}
if (_fade) _fade[on ? 'start' : 'stop']();
layoutPlayerCanvas();
if (_smart) _smart[on ? 'start' : 'stop']();
};
const _full = SkriblImmersive.attach(canvasWrap, { onChange: _syncFull });
pFull.addEventListener('click', _full.toggle);
_fsExit.addEventListener('click', _full.close);
}
const syncLoop = () => { pLoop.classList.toggle('active', loop); pLoop.setAttribute('aria-pressed', loop); };
if (pLoop) { syncLoop(); pLoop.addEventListener('click', () => { loop = !loop; syncLoop(); }); }
if (pMute) {
if (post.hasAudio || giftTune) {
pMute.hidden = false;
pMute.addEventListener('click', () => {
muted = !muted;
if (paGain) SkriblAudioLoop.glide(audioCtx, paGain.gain, muted ? 0 : 1);
if (gift) gift.mute(muted);
syncAudioSession();
pMute.innerHTML = muted ? ICON_MUTED_P : ICON_SOUND_P;
pMute.setAttribute('aria-label', muted ? 'Unmute' : 'Mute');
pMute.setAttribute('aria-pressed', muted ? 'true' : 'false');
});
} else {
pMute.hidden = true;
}
}
strip = pTrack && SkriblReplayLine.scrub(pTrack, {
points: () => isFlip ? [] : timeline, total: () => totalMs, map: () => _map,
sittings: () => isFlip ? null : sittingFracs,
frac: () => isFlip ? barAt : totalMs ? Math.min(1, elapsedBase / totalMs) : 0,
seek: seekTo,
start: () => { wasRunning = running || queued; pause(); },
end: () => { if (wasRunning && (isFlip ? idx < timeline.length : elapsedBase < totalMs)) play(); },
});
if (strip) strip.drag(canvas, () => true);
if (window.SkriblTapPause) SkriblTapPause.attach({ surface: canvas, host: canvasWrap,
playing: () => running || elapsedBase > 0, paused: () => !running && !queued,
pause: () => { pause(); document.body.classList.add('playback-paused'); }, resume: play });
const _drawn = isFlip ? 0 : SkriblReplayLine.drawnMs(strokes);
setReplayRate(isFlip ? 1 : SkriblReplayLine.fromPost(authorSpeed, _drawn, timeline.thru), totalMs);
SkriblReplayLine.attach(document.getElementById('playerLine'), {
choice: () => replayChoice, playMs: () => totalMs, drawnMs: () => _drawn, madeMs: () => madeOverMs, fit: !isFlip, inTime: () => !!timeline.follows,
song: () => !!post.hasAudio, songPick: () => songPick,
pickSong: (p) => { songPick = p; if (running) paStartAtElapsed(elapsedBase + segElapsed()); },
pick: (c) => {
const at = running ? elapsedBase + segElapsed() : elapsedBase;
setReplayRate(c, totalMs);
if (running && at >= 0) {
elapsedBase = at;
segStart = performance.now();
paStartAtElapsed(at);
}
},
});
const pMore = document.getElementById('playerMoreBtn');
const pMenu = document.getElementById('playerMenu');
const placeMenu = () => {
pMenu.style.removeProperty('--menu-shift');
const r = pMenu.getBoundingClientRect();
const s = Math.min(0, r.left - 8) || Math.max(0, r.right + 8 - innerWidth);
if (s) pMenu.style.setProperty('--menu-shift', s + 'px');
};
const setMenu = (open, refocus) => {
pMenu.hidden = !open;
pMore.setAttribute('aria-expanded', '' + open);
if (open) { placeMenu(); pMenu.querySelector('.menu-item').focus(); }
else if (refocus) pMore.focus();
};
if (pMore && pMenu) {
window.addEventListener('resize', () => { if (!pMenu.hidden) placeMenu(); });
pMore.addEventListener('click', () => setMenu(pMenu.hidden));
document.addEventListener('pointerdown', e => {
if (!pMenu.hidden && !pMore.parentNode.contains(e.target)) setMenu(false);
});
pMenu.addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false, true); });
}
async function copyLink() {
if (pMenu) setMenu(false, true);
try {
await navigator.clipboard.writeText(location.href);
showToast('Link copied', null);
} catch (e) {
showToast('Couldn\u2019t copy — long-press the address bar', null);
}
}
if (pCopy) pCopy.addEventListener('click', copyLink);
const pShare = document.getElementById('playerShareBtn');
if (pShare) pShare.addEventListener('click', () => {
if (!navigator.share) return copyLink();
setMenu(false, true);
navigator.share({ title: document.title, url: location.href }).catch(() => {});
});
setPlayIcon();
setProgress(0);
if (document.body.classList.replace('player-pending', 'player-ready')) {
setTimeout(() => document.body.classList.remove('player-ready'), 400);
}
})();
function syncLayerToggle(el, on) {
if (!el) return;
el.classList.toggle('on', on);
el.setAttribute('aria-checked', String(on));
}
function resetPhotoToggle() { photoEnabled = true; syncLayerToggle(document.getElementById('photoToggle'), true); }
function resetMusicToggle() { musicEnabled = true; syncLayerToggle(document.getElementById('musicToggle'), true); }
(function initLayerToggles() {
const pt = document.getElementById('photoToggle');
if (pt) pt.addEventListener('click', (e) => {
e.stopPropagation();
photoEnabled = !photoEnabled;
syncLayerToggle(pt, photoEnabled);
if (photoBgImg) photoBgImg.style.display = (photoEnabled && photoBgImg.src) ? 'block' : 'none';
if (typeof updateRepositionUI === 'function') updateRepositionUI();
});
})();
function abortStrokeForPinch() {
if (window.SkriblInkPool) window.SkriblInkPool.end();
const wasAutoArmed = _autoArmedThisStroke;
if (drawing) {
const snap = undoStack.pop();
if (snap) {
restoreHistoryState(snap);
strokes = snap.strokes.slice();
strokeGroups = snap.strokeGroups.slice();
hasContent = snap.hasContent;
}
drawing = false;
_slActive = false; _wetTooth = false;
currentStroke = [];
document.body.classList.remove('stroking');
if (undoStack.length === 0) undoBtn.disabled = true;
updateClearVisibility();
updateEmptyHint();
}
if (wasAutoArmed && recording && strokes.length === 0) unwindEmptyTake();
_autoArmedThisStroke = false;
}
(function initCanvasZoom() {
if (document.body.classList.contains('player-mode')) return;
if (!window.SkriblCanvasZoom) return;
ZoomView = window.SkriblCanvasZoom.create({
wrap: canvasWrap, panToast: true,
pinch: {
surface: canvas,
canStart: function () { return !(typeof repositioning !== 'undefined' && repositioning); },
onStart: abortStrokeForPinch,
set: function (on) { pinching = on; }
}
});
})();
(function () {
const seg = document.getElementById('canvasSeg');
const note = document.getElementById('canvasSegNote');
const table = window.SkriblCanvasSizes;
if (!seg || !table) return;
[...seg.querySelectorAll('button')].forEach(b => {
const preset = table.byId(b.dataset.size);
if (preset) b.textContent = preset.label;
else b.remove();
});
function locked() {
return hasContent || recording || finishedRecording;
}
function sync() {
const id = table.idFor(authoredW, authoredH);
[...seg.querySelectorAll('button')].forEach(b => {
b.classList.toggle('on', b.dataset.size === id);
b.setAttribute('aria-pressed', String(b.dataset.size === id));
});
if (note) {
const size = Math.round(authoredW) + ' \u00d7 ' + Math.round(authoredH);
if (id === 'custom') {
note.textContent = size + ' \u00b7 custom size';
} else if (locked()) {
note.textContent = size + ' \u00b7 locked once you start drawing';
} else {
note.textContent = size;
}
}
}
seg.addEventListener('click', e => {
const b = e.target.closest('button');
if (!b) return;
const preset = table.byId(b.dataset.size);
if (!preset) return;
if (locked()) {
if (typeof showToast === 'function') {
showToast('Canvas is locked once you have drawn — start a New ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl') + ' to change it');
}
sync();
return;
}
establishEditorCanvas(preset.w, preset.h);
layoutEditorCanvas();
sync();
if (typeof scheduleAutosave === 'function') scheduleAutosave();
});
window.syncCanvasSeg = sync;
sync();
})();
window._skriblPostedUI = null;
if (window.SkriblReport) window.SkriblReport.init();
(function(){
const seg = document.getElementById('hintSeg');
if (!seg || !window.SkriblHints) return;
function sync() {
const on = window.SkriblHints.isEnabled();
seg.querySelectorAll('button').forEach(b =>
b.classList.toggle('on', (b.dataset.hints === 'on') === on));
}
seg.addEventListener('click', e => {
const b = e.target.closest('button');
if (!b) return;
if (b.dataset.hints === 'on') window.SkriblHints.reset();
else window.SkriblHints.setEnabled(false);
sync();
});
window._skriblSyncHintToggle = sync;
sync();
})();
(function(){
const seg = document.getElementById('themeSeg');
if (!seg || !window.SkriblTheme) return;
function sync() {
const mode = window.SkriblTheme.mode();
seg.querySelectorAll('button').forEach(b =>
b.classList.toggle('on', b.dataset.theme === mode));
}
seg.addEventListener('click', e => {
const b = e.target.closest('button');
if (!b || !b.dataset.theme) return;
window.SkriblTheme.set(b.dataset.theme);
});
window.SkriblTheme.onChange(sync);
window._skriblSyncThemeToggle = sync;
sync();
})();
if (window.SkriblTooltip) window.SkriblTooltip.init();
function currentPaintTarget() {
const on = document.querySelector('#paintTargetSeg button.active');
return on ? on.dataset.target : 'stroke';
}
(function shapePopDismiss() {
const pop = document.getElementById('shapePop');
if (!pop) return;
document.addEventListener('click', (e) => {
if (pop.hidden) return;
if (e.target.closest('#shapePop') || e.target.closest('#shapeToolBtn')) return;
pop.hidden = true;
});
document.addEventListener('keydown', (e) => {
if (e.key === 'Escape' && !pop.hidden) { pop.hidden = true; }
});
if (window.SkriblShapeCard) window.SkriblShapeCard.attach(pop);
})();
window.__skriblBoot = Object.assign(window.__skriblBoot || {}, { pad: true });
