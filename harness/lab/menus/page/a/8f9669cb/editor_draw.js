
const PRESSURE_MIN = 0.35;
function pressureSize(e, base, erase) {
if (erase || !e) return base;
let raw = 0;
if (e.pointerType === 'pen' && typeof e.pressure === 'number') {
raw = e.pressure;
} else if (e.targetTouches || e.touches) {
const list = (e.targetTouches && e.targetTouches.length) ? e.targetTouches : e.touches;
if (list && list.length === 1) {
const t = list[0];
if (t && t.touchType === 'stylus' && typeof t.force === 'number') raw = t.force;
}
}
return (typeof SkriblPressure !== 'undefined' && SkriblPressure)
? SkriblPressure.sizeFrom(base, raw)
: (raw > 0 ? base * (PRESSURE_MIN + (1 - PRESSURE_MIN) * Math.min(1, raw)) : base);
}
window.__skriblPressureSize = pressureSize;
let _strokePen = '';
function _penDry(color, s, x1, y1, x2, y2) {
if (_strokePen !== 'ink' || !_dryCtx) return;
const r = canvasRatio();
_dryCtx.save(); _dryCtx.setTransform(r, 0, 0, r, 0, 0);
penOn(_dryCtx, 'ink', color, s, x1, y1, x2, y2);
_dryCtx.restore();
}
function beginWetStroke(x, y, drawColor, drawSize) {
ensureStrokeLayers();
_wetAlpha = parseStrokeAlpha(drawColor);
_dryCtx.clearRect(0, 0, _dryCanvas.width, _dryCanvas.height);
_dryCtx.drawImage(canvas, 0, 0);
const lg = getCanvasLogicalSize();
_wetCtx.clearRect(0, 0, lg.width, lg.height);
drawDotOn(_wetCtx, x, y, solidStrokeColor(drawColor), drawSize);
_penDry(drawColor, drawSize, x, y);
presentWet();
}
const artCv = document.createElement('canvas');
function padArtwork() {
const dpr = canvasRatio();
const showing = photoBgImg && photoBgImg.src && photoBgImg.complete
&& photoBgImg.naturalWidth && photoBgImg.style.display !== 'none';
return window.SkriblArtwork.stage({
canvas: artCv, w: canvas.width / dpr, h: canvas.height / dpr, dpr: dpr,
bg: bgColor,
photo: showing ? { img: photoBgImg, fit: photoFit, offX: photoOffsetX,
offY: photoOffsetY, zoom: photoZoom,
opacity: photoOpacityVal_, blur: photoBlur_ } : null,
under: (water && window.SkriblWatercolor) ? c => {
const lg = getCanvasLogicalSize();
c.setTransform(artCv.width / lg.width, 0, 0, artCv.height / lg.height, 0, 0);
water.draw(c);
} : null,
strokes: canvas
});
}
function sampleColorAt(x, y) {
try {
const dpr = canvasRatio();
const art = padArtwork();
const d = art.getContext('2d').getImageData(Math.round(x * dpr), Math.round(y * dpr), 1, 1).data;
let hex = d[3] < 10 ? bgColor
: '#' + [d[0], d[1], d[2]].map(v => v.toString(16).padStart(2, '0')).join('');
setPenColor(hex);
} catch (err) {}
stopPicking();
}
function unwindEmptyTake() {
clearInterval(recTimerInterval);
recording = false;
recorded = false;
finishedRecording = false;
startTime = null;
preRecordSnapshot = null;
recordBtn.innerHTML = ICON_RECORD + LABEL_RECORD;
recordBtn.classList.remove('active');
recordBtn.title = 'Start recording';
_recordBtnHome();
canvasWrap.classList.remove('recording');
document.body.classList.remove('recording');
recIndicator.hidden = true;
document.querySelector('.header').classList.remove('compact');
updateCanvasLockCue();
updateClearVisibility();
syncRecordBtn();
}
let selGroups = [], selOrigin = null, selBase = null;
let selMarqueeFrom = null, selMoveFrom = null, selDx = 0, selDy = 0, selPushed = false;
function selCaptureBase() {
const sz = getCanvasLogicalSize();
const c = document.createElement('canvas');
c.width = sz.width; c.height = sz.height;
c.getContext('2d').drawImage(canvas, 0, 0, sz.width, sz.height);
selBase = c;
}
function selRestoreBase() {
if (!selBase) return;
const sz = getCanvasLogicalSize();
ctx.save();
ctx.globalCompositeOperation = 'source-over';
ctx.globalAlpha = 1;
ctx.clearRect(0, 0, sz.width, sz.height);
ctx.drawImage(selBase, 0, 0, sz.width, sz.height);
ctx.restore();
}
function selOutline(r, dashed) {
if (!r) return;
ctx.save();
ctx.globalCompositeOperation = 'source-over';
ctx.setLineDash(dashed ? [6, 5] : []);
ctx.strokeStyle = 'rgba(124,92,255,0.95)';
ctx.lineWidth = 1.5;
ctx.strokeRect(r.x, r.y, r.w, r.h);
ctx.restore();
}
function selRepaint() {
clearAndRestore(() => {
const tl = buildPlaybackTimeline();
const comp = strokeCompositor(ctx, canvas);
if (comp) {
replayTimelineToCanvas(tl, 0, Infinity, comp.dotFn, comp.lineFn);
comp.finish();
comp.present();
} else {
replayTimelineToCanvas(tl, 0, Infinity, drawDot, drawLine);
}
selCaptureBase();
const b = window.SkriblSelect && SkriblSelect.bounds(strokes, selOrigin);
if (b) selOutline({ x: b.x - 6, y: b.y - 6, w: b.w + 12, h: b.h + 12 }, true);
});
}
function selClear() {
const had = selGroups.length > 0 || selOrigin;
selGroups = []; selOrigin = null; selDx = selDy = 0; selPushed = false;
if (had) selRepaint();
}
window.SkriblSelectTool = {
hasSelection: () => selGroups.length > 0,
clear: selClear,
begin(pos) {
selCaptureBase();
const b = selOrigin && window.SkriblSelect && SkriblSelect.bounds(strokes, selOrigin);
if (b && pos.x >= b.x - 8 && pos.x <= b.x + b.w + 8 &&
pos.y >= b.y - 8 && pos.y <= b.y + b.h + 8) {
selMoveFrom = { x: pos.x, y: pos.y };
selMarqueeFrom = null;
} else {
selMarqueeFrom = { x: pos.x, y: pos.y };
selMoveFrom = null;
selGroups = []; selOrigin = null; selDx = selDy = 0;
}
},
drag(pos) {
if (!window.SkriblSelect) return;
if (selMarqueeFrom) {
selRestoreBase();
selOutline(SkriblSelect.rect(selMarqueeFrom, pos), true);
return;
}
if (selMoveFrom && selOrigin) {
if (!selPushed) {
undoStack.push(makeHistoryState());
SkriblSelect.spans(strokeGroups, selGroups).forEach(([a, b]) => {
for (let i = a; i < b && i < strokes.length; i++) {
strokes[i] = Object.assign({}, strokes[i]);
}
});
selOrigin = SkriblSelect.captureOrigin(
strokes, SkriblSelect.spans(strokeGroups, selGroups));
if (undoStack.length > 30) undoStack.shift();
undoBtn.disabled = false;
selPushed = true;
}
selDx = pos.x - selMoveFrom.x;
selDy = pos.y - selMoveFrom.y;
SkriblSelect.applyOffset(strokes, selOrigin, selDx, selDy);
selRepaint();
}
},
end(pos) {
if (!window.SkriblSelect) return;
if (selMarqueeFrom) {
const r = SkriblSelect.rect(selMarqueeFrom, pos);
selGroups = SkriblSelect.groupsIn(strokes, strokeGroups, r);
selOrigin = selGroups.length
? SkriblSelect.captureOrigin(strokes, SkriblSelect.spans(strokeGroups, selGroups))
: null;
selMarqueeFrom = null;
selRepaint();
return;
}
if (selMoveFrom) {
selMoveFrom = null;
selOrigin = selGroups.length
? SkriblSelect.captureOrigin(strokes, SkriblSelect.spans(strokeGroups, selGroups))
: null;
selDx = selDy = 0; selPushed = false;
}
},
};
document.addEventListener('keydown', (e) => {
if (e.key === 'Escape' && selGroups.length) { selClear(); }
});
const PW = { wc: null, key: '', laid: [], snaps: [], raf: 0, sumList: null, sumN: 0, sum: 0, sumT: null, busy: false, lapse: null, sign: null };
const PW_SNAPS = 6;
function padWaterKey() { const lg = getCanvasLogicalSize(); return Math.round(lg.width) + 'x' + Math.round(lg.height) + ':' + (bgGrain || ''); }
function padWaterSum() {
if (PW.sumList !== strokes || PW.sumN > strokes.length) { PW.sumList = strokes; PW.sumN = 0; PW.sum = 0; PW.sumT = null; }
for (; PW.sumN < strokes.length; PW.sumN++) {
const q = strokes[PW.sumN], t = typeof q.t === 'number' && isFinite(q.t) ? q.t : 0;
if (PW.sumT != null && t > PW.sumT) PW.sum += t - PW.sumT;
PW.sumT = t;
}
return PW.sum;
}
function padTakeHasPoint() {
const k = takes.length ? takes[takes.length - 1] : null;
return currentStroke.length > 0 || (k ? strokes.length > k.from : strokes.length > 0);
}
function padWaterExt(t) {
let sum = padWaterSum(), prev = PW.sumT;
for (const q of currentStroke) { const u = +q.t || 0; if (prev != null && u > prev) sum += u - prev; prev = u; }
if (t != null && recording && padTakeHasPoint() && prev != null && t > prev) sum += t - prev;
return sum;
}
function padWaterT(t) {
if (!PW.wc || !padTakeHasPoint()) return t;
const last = currentStroke.length ? currentStroke[currentStroke.length - 1] : strokes[strokes.length - 1];
if (last && typeof last.t === 'number' && t < last.t) t = last.t;
const ext = padWaterExt(t), early = PW.wc.earliest();
return ext < early ? t + (early - ext) : t;
}
function padWaterReach(ms) { for (let i = 0; i < 1e5 && !PW.wc.to(ms); i++); }
function padWaterCatchUp(until) {
if (!window.SkriblWatercolor) return true;
const key = padWaterKey();
if (!PW.wc || PW.key !== key) {
if (!PW.wc && !SkriblWatercolor.has(strokes) && !currentStroke.length) return true;
const lg = getCanvasLogicalSize();
PW.wc = SkriblWatercolor.create(Math.round(lg.width), Math.round(lg.height), { paper: bgGrain || '', ground: bgColor });
PW.key = key; PW.laid = []; PW.snaps = [];
}
PW.wc.ground(bgColor);
const L = PW.laid;
let same = 0;
const n = Math.min(L.length, strokes.length);
while (same < n && L[same] === strokes[same]) same++;
if (same < L.length) {
let best = null;
for (const sp of PW.snaps) if (sp.n <= same && sp.pre.length === sp.n && sp.pre.every((q, j) => strokes[j] === q)) if (!best || sp.n > best.n) best = sp;
if (best) { PW.wc.restore(best.s); PW.laid = strokes.slice(0, best.n); }
else { PW.wc.reset(); PW.laid = []; }
PW.snaps = PW.snaps.filter(sp => !best || sp.n <= best.n || sp.pre.every((q, j) => strokes[j] === q));
} else if (L.length < strokes.length) {
const tr = SkriblWatercolor.track(strokes, { wc: PW.wc, from: L.length });
for (let k = L.length; k < strokes.length; k++) {
if (!(tr.flags[k] & 3) || tr.time(k) >= PW.wc.ms()) continue;
let best = null;
for (const sp of PW.snaps) if (sp.n <= k && sp.n >= 0 && sp.pre.every((q, j) => strokes[j] === q)) if (!best || sp.n > best.n) best = sp;
if (best) { PW.wc.restore(best.s); PW.laid = strokes.slice(0, best.n); }
else { PW.wc.reset(); PW.laid = []; }
break;
}
}
if (PW.laid.length < strokes.length) {
const from = PW.laid.length, tr = SkriblWatercolor.track(strokes, { wc: PW.wc, from });
const done = tr.reach(strokes.length, until);
PW.laid = strokes.slice(0, tr.at());
if (!done) return false;
}
return true;
}
function padWaterKeep() {
PW.snaps.push({ n: PW.laid.length, pre: PW.laid.slice(), s: PW.wc.snapshot() });
if (PW.snaps.length > PW_SNAPS) PW.snaps.shift();
}
function padWaterBegin(point) {
if (!window.SkriblWatercolor || !window.SkriblBrush || !recording) return false;
padWaterCatchUp();
if (!PW.wc) { const lg = getCanvasLogicalSize(); PW.wc = SkriblWatercolor.create(Math.round(lg.width), Math.round(lg.height), { paper: bgGrain || '', ground: bgColor }); PW.key = padWaterKey(); }
padWaterSettleNow();
padWaterKeep();
const brush = SkriblBrush.water(), hex = brush.p.length ? SkriblWatercolor.hex(brush.p, 0.55) : '#dfe8f5';
const r = parseInt(hex.slice(1, 3), 16), g = parseInt(hex.slice(3, 5), 16), b = parseInt(hex.slice(5, 7), 16);
point.pen = 'water'; point.wc = brush; point.color = 'rgba(' + r + ', ' + g + ', ' + b + ', 0.55)';
point.x = padWaterR(point.x); point.y = padWaterR(point.y); point.size = padWaterR(point.size);
point.t = padWaterT(point.t);
padWaterLay(0);
water = PW.wc; layWater();
padWaterKick();
return true;
}
function padWaterLay(i) {
const q = currentStroke[i], at = padWaterExt(null);
padWaterReach(at);
PW.wc.line(currentStroke, i, currentStroke[0].wc, at, 0);
PW.laid.push(q);
}
function padWaterR(v) { return Math.round(v * 100) / 100; }
function padWaterAdd(x, y, sz, t) {
const q = { x: padWaterR(x), y: padWaterR(y), color: currentStroke[0].color, size: padWaterR(sz), t: 0, erase: false };
currentStroke.push(q);
q.t = padWaterT(t);
padWaterLay(currentStroke.length - 1);
}
function padWaterLift() {
if (!PW.wc || _strokePen !== 'water' || !currentStroke.length) return;
const last = currentStroke[currentStroke.length - 1], t = recording ? Date.now() - startTime : 0;
if (Math.max(padWaterExt(t), PW.wc.earliest()) > padWaterExt(null)) padWaterAdd(last.x, last.y, last.size, t);
PW.wc.lift();
}
function padWaterMoment(what, deg, lapse) {
if (!window.SkriblWatercolor || drawing || playing) return false;
if (!recording) {
if (finishedRecording || hasContent) return false;
beginRecording(false);
}
padWaterCatchUp();
if (!PW.wc) { const lg = getCanvasLogicalSize(); PW.wc = SkriblWatercolor.create(Math.round(lg.width), Math.round(lg.height), { paper: bgGrain || '', ground: bgColor }); PW.key = padWaterKey(); }
padWaterSettleNow();
if (what !== 'done' || lapse) {
undoStack.push(makeHistoryState());
if (undoStack.length > 30) undoStack.shift();
redoStack = []; undoBtn.disabled = false; redoBtn.disabled = true;
}
padWaterKeep();
const d = what === 'tilt' ? { do: 'tilt', a: Math.max(0, Math.min(60, Math.round(deg) || 0)) } : { do: what };
const t = padWaterT(Date.now() - startTime);
const q = { x: 0, y: 0, size: 0.01, t, color: 'rgba(0, 0, 0, 0)', start: true, pen: 'water', wc: d };
const at = padWaterExt(t);
strokes = strokes.concat([q]); strokeGroups.push(1);
padWaterReach(at);
if (what === 'wet') PW.wc.wet(); else if (what === 'dry') PW.wc.dry(); else if (what === 'tilt') PW.wc.tilt(d.a);
PW.laid.push(q);
if (what === 'done' && lapse && window.SkriblWetSign) PW.lapse = { q, k: PW.laid.length - 1, go: SkriblWetSign.lapse(PW.wc) };
else if (what === 'done') PW.busy = true;
hasContent = true;
water = PW.wc; layWater();
padWaterKick();
if (typeof scheduleAutosave === 'function') scheduleAutosave();
if (what === 'wet') { padWetSign(); if (PW.sign) PW.sign.tip(); }
return true;
}
function padWaterSettleNow() {
if (!PW.wc || !(PW.busy || PW.lapse)) return;
for (let i = 0; i < 1e5 && !PW.wc.settle(); i++);
PW.busy = false; PW.lapse = null;
}
function padWaterDone() { if (PW.wc && recording) padWaterMoment('done'); }
function padWaterTick() {
PW.raf = 0;
if (!PW.wc && !(window.SkriblWatercolor && SkriblWatercolor.has(strokes))) { padWetSign(); return; }
if (!PW.wc && (playing || drawing || !padWaterCatchUp(performance.now() + 6))) { PW.raf = requestAnimationFrame(padWaterTick); return; }
const until = performance.now() + 6;
let more = false;
if (!playing && !drawing) more = !padWaterCatchUp(until);
if (PW.lapse && PW.laid[PW.lapse.k] !== PW.lapse.q) PW.lapse = null;
if (PW.lapse) { if (!more && PW.lapse.go.run(until)) PW.lapse = null; else more = true; }
else if (PW.busy) { if (PW.wc.settle(until)) PW.busy = false; else more = true; }
else if (!more) PW.wc.to(padWaterExt(recording ? Date.now() - startTime : null), until);
if (!playing) { if (water !== PW.wc) { water = PW.wc; layWater(); } else drawWater(); }
padWetSign();
if (more || drawing || PW.wc.busy() || (recording && padTakeHasPoint())) PW.raf = requestAnimationFrame(padWaterTick);
}
PW.sign = window.SkriblWetSign ? SkriblWetSign.create({
button: document.getElementById('wetDrop'), letDry: document.getElementById('wcLetDry'),
panel: document.getElementById('drawPanel'), open: () => openDrawer('draw')
}) : null;
function padWetSign() {
if (!PW.sign) return;
PW.sign.update(!PW.wc || !recording || playing ? '' : PW.wc.moving() ? 'moving' : PW.wc.busy() ? 'damp' : '');
}
function padWaterKick() {
if (PW.raf || !window.SkriblWatercolor) return;
if (PW.wc || SkriblWatercolor.has(strokes)) PW.raf = requestAnimationFrame(padWaterTick);
}
function padWaterPicture(octx, w, h, upto) {
if (!window.SkriblWatercolor || !SkriblWatercolor.has(strokes)) return;
const lg = getCanvasLogicalSize();
octx.save();
octx.setTransform(w / lg.width, 0, 0, h / lg.height, 0, 0);
if (upto) {
const tr = SkriblWatercolor.track(strokes, { w: Math.round(lg.width), h: Math.round(lg.height), paper: bgGrain || '', ground: bgColor });
for (let g = 0; g < 1e5 && !tr.reach(upto); g++);
tr.draw(octx);
} else {
padWaterCatchUp();
if (PW.wc) {
const kept = PW.wc.snapshot();
for (let i = 0; i < 1e4 && !PW.wc.settle(); i++);
PW.wc.draw(octx);
PW.wc.restore(kept);
}
}
octx.restore();
}
window._skriblPadWater = () => { padWaterKick(); return PW.wc; };
(function () {
const on = (id, fn) => { const b = document.getElementById(id); if (b) b.addEventListener('click', fn); };
on('wcWet', () => padWaterMoment('wet'));
on('wcDry', () => padWaterMoment('dry'));
on('wcLetDry', () => { if (PW.wc && recording && PW.wc.busy()) padWaterMoment('done', 0, true); });
on('wcWetness', (e) => {
const b = e.currentTarget, v = b.getAttribute('aria-pressed') !== 'true';
b.setAttribute('aria-pressed', String(v));
if (PW.wc) { PW.wc.wetness(v); drawWater(); }
});
const tilt = document.getElementById('wcTilt'), tv = document.getElementById('wcTiltVal');
if (tilt) {
const say = () => { if (tv) tv.textContent = +tilt.value ? tilt.value + '°' : 'flat'; };
tilt.addEventListener('input', () => { say(); tilt.style.setProperty('--slider-fill', (+tilt.value / 60 * 100) + '%'); });
tilt.addEventListener('change', () => { padWaterMoment('tilt', +tilt.value); });
say(); tilt.style.setProperty('--slider-fill', (+tilt.value / 60 * 100) + '%');
}
})();
function startDraw(e) {
if (document.body.classList.contains('player-mode')) return;
if (window._skriblSpaceHeld && window._skriblSpaceHeld()) return;
const _canvasTouches = e.targetTouches || e.touches;
if (ZoomView && _canvasTouches && _canvasTouches.length >= 2) { ZoomView.beginPinch(e); return; }
e.preventDefault();
_autoArmedThisStroke = false;
if (e.button != null && e.button !== 0) return;
if (playing) return;
if (pickingColor) {
if (_eyedropper && _eyedropper.beginPick && _eyedropper.beginPick(e)) return;
const p = getPos(e); sampleColorAt(p.x, p.y); return;
}
if (repositioning && !recording) { beginPhotoDrag(e); return; }
if (window.SkriblPadRecolor && SkriblPadRecolor.isArmed() && SkriblPadRecolor.press(e)) return;
if (window.SkriblTextTool && window.SkriblTextTool.wants()) {
const _sp = document.getElementById('shapePop');
if (_sp && !_sp.hidden) _sp.hidden = true;
window.SkriblText.press(e, getPos(e));
return;
}
if (window.padLinePress && padLinePress(e)) return;
if (finishedRecording && !recording) {
const pill = document.getElementById('addTakePill');
if (pill && !pill.hidden) {
pill.classList.remove('nudge');
void pill.offsetWidth;
pill.classList.add('nudge');
}
if (!lockToastShown) {
showToast('Saved. Tap Keep drawing to add more, or New ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl') + ' to start over', recordBtn);
lockToastShown = true;
setTimeout(() => { lockToastShown = false; }, 3000);
}
return;
}
{
const _shapePop = document.getElementById('shapePop');
if (_shapePop && !_shapePop.hidden) _shapePop.hidden = true;
}
if (!recording && !finishedRecording && !hasContent) {
beginRecording(false);
_autoArmedThisStroke = true;
}
const pos = getPos(e);
drawing = true;
document.body.classList.add('stroking');
lastPos = pos;
smoothPt = { x: pos.x, y: pos.y };
lastRawPos = { x: pos.x, y: pos.y };
currentStroke = [];
undoStack.push(makeHistoryState());
if (undoStack.length > 30) undoStack.shift();
padFloorKeep();
undoBtn.disabled = false;
redoStack = [];
redoBtn.disabled = true;
const t = recording ? Date.now() - startTime : 0;
const erase = tool === 'eraser';
const drawColor = erase ? bgColor : penColorFor(color);
_brushLastPt = null;
const drawSize = _brushWidth(pressureSize(e, _eraserSize(size, erase), erase), pos, erase);
_brushLastPt = { x: pos.x, y: pos.y };
const point = { x: pos.x, y: pos.y, color: drawColor, size: drawSize, t, start: true, erase };
_strokePen = (!erase && tool === 'pen' && window.SkriblBrush && SkriblBrush.penNote) ? SkriblBrush.penNote() : '';
if (_strokePen) point.pen = _strokePen;
currentStroke.push(point);
if (tool === 'select' && window.SkriblSelectTool) {
window.SkriblSelectTool.begin(pos);
currentStroke = [];
return;
}
if (tool === 'shape' && window.SkriblShapeTool) {
window.SkriblShapeTool.begin(pos, t);
currentStroke = [];
hasContent = true;
updateClearVisibility();
updateEmptyHint();
return;
}
if (_strokePen === 'water') {
if (!padWaterBegin(point)) { currentStroke = []; drawing = false; document.body.classList.remove('stroking'); undoStack.pop(); return; }
hasContent = true;
updateClearVisibility();
updateEmptyHint();
return;
}
_wetTooth = !erase && penTooth(_strokePen);
_slActive = !erase && ((strokeLayersOn() && parseStrokeAlpha(drawColor) < 1) || _wetTooth);
if (_slActive) {
beginWetStroke(pos.x, pos.y, drawColor, drawSize);
} else {
drawDot(pos.x, pos.y, drawColor, drawSize, erase, _strokePen);
}
if (window.SkriblInkPool && !erase) window.SkriblInkPool.begin({
live: () => drawing && tool !== 'eraser',
last: () => currentStroke[currentStroke.length - 1],
count: () => currentStroke.length,
add: (p) => {
currentStroke.push({ x: p.x, y: p.y, color: p.color, size: p.size, t: recording ? Date.now() - startTime : 0, erase: false });
if (_slActive) { _penDry(p.color, p.size, lastPos.x, lastPos.y, p.x, p.y); drawLineOn(_wetCtx, lastPos.x, lastPos.y, p.x, p.y, solidStrokeColor(p.color), p.size); presentWet(); }
else drawLine(lastPos.x, lastPos.y, p.x, p.y, p.color, p.size, false, _strokePen);
lastPos = { x: p.x, y: p.y };
_brushLastPt = { x: p.x, y: p.y };
}
});
hasContent = true;
updateClearVisibility();
updateEmptyHint();
}
let _constrainActive = false;
function continueDraw(e) {
e.preventDefault();
if (pinching) return;
if (!drawing) return;
const pos = getPos(e);
lastRawPos = pos;
if (tool === 'select') {
if (window.SkriblSelectTool) window.SkriblSelectTool.drag(pos);
return;
}
if (tool === 'shape') { _constrainActive = !!(e && e.shiftKey);
if (window.SkriblShapeTool) window.SkriblShapeTool.preview(pos, _constrainActive);
return; }
const S = window.SkriblInputSamples;
const batch = S
? S.thin(S.extract(e).map((ev) => { const q = getPos(ev); return { ev: ev, x: q.x, y: q.y }; }), _brushLastPt, S.MIN_DIST)
: [{ ev: e, x: pos.x, y: pos.y }];
const t = recording ? Date.now() - startTime : 0;
const erase = tool === 'eraser';
const drawColor = erase ? bgColor : penColorFor(color);
_constrainActive = !!(e && e.shiftKey);
for (const s of batch) {
if (!smoothPt) smoothPt = { x: lastPos.x, y: lastPos.y };
smoothPt = {
x: smoothPt.x + (s.x - smoothPt.x) * smoothingAlpha,
y: smoothPt.y + (s.y - smoothPt.y) * smoothingAlpha
};
let dp = smoothingAlpha >= 1 ? { x: s.x, y: s.y } : smoothPt;
if (_constrainActive && typeof SkriblConstrain !== 'undefined' && currentStroke.length) {
dp = SkriblConstrain.apply(currentStroke[0], dp, true);
}
const drawSize = _brushWidth(pressureSize(s.ev, _eraserSize(size, erase), erase), dp, erase);
_brushLastPt = { x: dp.x, y: dp.y };
if (_strokePen === 'water') { padWaterAdd(dp.x, dp.y, drawSize, t); lastPos = dp; continue; }
currentStroke.push({ x: dp.x, y: dp.y, color: drawColor, size: drawSize, t, erase });
if (_slActive) { _penDry(drawColor, drawSize, lastPos.x, lastPos.y, dp.x, dp.y); drawLineOn(_wetCtx, lastPos.x, lastPos.y, dp.x, dp.y, solidStrokeColor(drawColor), drawSize); }
else drawLine(lastPos.x, lastPos.y, dp.x, dp.y, drawColor, drawSize, erase, _strokePen);
lastPos = dp;
}
if (window.SkriblInkPool && batch.length) window.SkriblInkPool.moved();
if (_slActive) presentWet();
if (_strokePen === 'water') drawWater();
}
function snapStrokeToFinal() {
if (!drawing || smoothingAlpha >= 1) return;
if (!currentStroke.length || !lastRawPos || !lastPos) return;
const _final = (_constrainActive && typeof SkriblConstrain !== 'undefined' && currentStroke.length)
? SkriblConstrain.apply(currentStroke[0], lastRawPos, true)
: lastRawPos;
const dx = _final.x - lastPos.x, dy = _final.y - lastPos.y;
if (dx * dx + dy * dy < 0.25) return;
const t = recording ? Date.now() - startTime : 0;
const erase = tool === 'eraser';
const drawColor = erase ? bgColor : penColorFor(color);
const _lastPt = currentStroke[currentStroke.length - 1];
const drawSize = (_lastPt && typeof _lastPt.size === 'number') ? _lastPt.size : (_eraserSize(size, erase));
if (_strokePen === 'water') { padWaterAdd(_final.x, _final.y, drawSize, t); lastPos = lastRawPos; return; }
currentStroke.push({ x: _final.x, y: _final.y, color: drawColor, size: drawSize, t, erase });
if (_slActive) {
_penDry(drawColor, drawSize, lastPos.x, lastPos.y, lastRawPos.x, lastRawPos.y);
drawLineOn(_wetCtx, lastPos.x, lastPos.y, lastRawPos.x, lastRawPos.y, solidStrokeColor(drawColor), drawSize);
presentWet();
} else {
drawLine(lastPos.x, lastPos.y, lastRawPos.x, lastRawPos.y, drawColor, drawSize, erase, _strokePen);
}
lastPos = lastRawPos;
}
function commitStrokeWithMirrors(plain) {
if (!recording || currentStroke.length === 0) {
if (!recording && currentStroke.length > 0) unrecordedInk = true;
currentStroke = [];
return;
}
strokes = strokes.concat(currentStroke);
strokeGroups.push(currentStroke.length);
if (!plain && window.SkriblMirror && SkriblMirror.active()) {
const { width: cw, height: ch } = getCanvasLogicalSize();
const n = SkriblMirror.count();
for (let r = 0; r < n; r++) {
const copy = currentStroke.map(pt => {
const m = SkriblMirror.reflect(pt, cw, ch)[r];
return Object.assign({}, pt, { x: m.x, y: m.y });
});
strokes = strokes.concat(copy);
strokeGroups.push(copy.length);
}
}
currentStroke = [];
padUndoKeep();
}
const _padKept = [];
let _padKeptNext = 0;
const PAD_KEEP_MIN_POINTS = 4000;
function padUndoKeep() {
if (unrecordedInk || !canvas.width || !canvas.height) return;
if (strokes.length < PAD_KEEP_MIN_POINTS) {
for (const k of _padKept) { k.c.width = k.c.height = 0; }
_padKept.length = 0; _padKeptNext = 0;
return;
}
const k = _padKept[_padKeptNext] || (_padKept[_padKeptNext] = { c: document.createElement('canvas') });
_padKeptNext = (_padKeptNext + 1) % 3;
if (k.c.width !== canvas.width || k.c.height !== canvas.height) {
k.c.width = canvas.width; k.c.height = canvas.height;
}
const x = k.c.getContext('2d');
x.clearRect(0, 0, k.c.width, k.c.height);
x.drawImage(canvas, 0, 0);
k.pts = strokes.slice(); k.base = preRecordSnapshot; k.layers = strokeLayersOn(); k.grain = bgGrain;
}
function padUndoRestore(state) {
if (!state || state.image) return false;
const pts = state.strokes;
const k = _padKept.find(k => k.pts && k.pts.length === pts.length && k.base === state.base
&& k.c.width === canvas.width && k.c.height === canvas.height && k.layers === strokeLayersOn()
&& k.grain === bgGrain && k.pts.every((p, i) => p === pts[i]));
if (k) { _padLay(k.c); return true; }
const f = _padFloorUnder(state);
if (!f) return false;
_padLay(f.c);
if (pts.length > f.n) padPaintAbove(pts.slice(f.n), pts);
return true;
}
function padPaintAbove(pts, whole) {
const see = pts.some(p => !p.erase && anyStrokeAlpha(p.color) < 1);
if (see && !_padOverBudget(whole)) paintStrokesStatic(pts);
else padLayersOff(() => paintStrokesStatic(pts));
}
function _padOverBudget(pts) {
const sl = window.SkriblStrokeLayers;
return !!(sl && sl.overBudget && sl.overBudget(pts, parseStrokeAlpha, anyStrokeAlpha));
}
function padLayersOff(fn) {
const was = window.SKRIBL_STROKE_LAYERS;
window.SKRIBL_STROKE_LAYERS = false;
try { fn(); } finally {
if (was === undefined) delete window.SKRIBL_STROKE_LAYERS; else window.SKRIBL_STROKE_LAYERS = was;
}
}
function _padLay(c) {
++_histRestoreSeq;
unrecordedInk = false;
ctx.save();
ctx.setTransform(1, 0, 0, 1, 0, 0);
ctx.globalCompositeOperation = 'source-over';
ctx.globalAlpha = 1;
ctx.clearRect(0, 0, canvas.width, canvas.height);
ctx.drawImage(c, 0, 0);
ctx.restore();
}
const _padFloors = [];
function _padFloorFits(f, state, step) {
const pts = state.strokes;
if (f.base !== state.base || f.layers !== strokeLayersOn() || f.grain !== bgGrain || f.n > pts.length
|| f.c.width !== canvas.width || f.c.height !== canvas.height) return false;
if (f.n && f.pts[f.n - 1] !== pts[f.n - 1]) return false;
for (let i = 0; i < f.n; i += step || 1) if (f.pts[i] !== pts[i]) return false;
return true;
}
function _padFloorUnder(state, step) {
let best = null;
for (const f of _padFloors) if ((!best || f.n > best.n) && _padFloorFits(f, state, step)) best = f;
return best;
}
function _padFloorTake(state, n, c) {
c = c || document.createElement('canvas');
if (c.width !== canvas.width || c.height !== canvas.height) { c.width = canvas.width; c.height = canvas.height; }
const x = c.getContext('2d');
x.clearRect(0, 0, c.width, c.height);
x.drawImage(canvas, 0, 0);
_padFloors.push({ c, pts: state.strokes, n, base: state.base, layers: strokeLayersOn(), grain: bgGrain });
}
function padFloorKeep() {
const s = undoStack[undoStack.length - 1], u = undoStack[0];
if (tool === 'select' || selGroups.length) return;
if (!s || s.image || unrecordedInk || !canvas.width || !canvas.height) return;
let spare = null;
const free = (f) => {
_padFloors.splice(_padFloors.indexOf(f), 1);
if (spare) spare.width = spare.height = 0;
spare = f.c;
};
if (s.strokes.length < PAD_KEEP_MIN_POINTS) {
while (_padFloors.length) free(_padFloors[0]);
} else {
for (const f of _padFloors.slice()) if (!_padFloorFits(f, s, 16)) free(f);
const floor = _padFloorUnder(u, 16);
if (floor) for (const f of _padFloors.slice()) if (f !== floor && f.n <= floor.n) free(f);
if (!_padFloors.some(f => f !== floor)
&& !(floor && (floor.n === s.strokes.length || undoStack.length < 30))) {
_padFloorTake(s, s.strokes.length, spare);
spare = null;
}
}
if (spare) spare.width = spare.height = 0;
}
function padUndoRepaint(state) {
const pts = state.strokes, u = undoStack[0];
if (state.image || pts.length < PAD_KEEP_MIN_POINTS || !canvas.width || !canvas.height
|| (state.base && !(_baseImgCache && _baseImgCache.src === state.base && _baseImgCache.img.complete))) {
restoreHistoryState(state);
return;
}
const at = u && u !== state && u.base === state.base && u.strokes.length < pts.length
&& u.strokes.every((p, i) => p === pts[i]) ? u.strokes.length : pts.length;
const part = Object.assign({}, state, { strokes: pts.slice(0, at) });
if (at < pts.length && _padOverBudget(pts)) padLayersOff(() => restoreHistoryState(part));
else restoreHistoryState(part);
padFloorAt(at === pts.length ? state : u);
if (at < pts.length) padPaintAbove(pts.slice(at), pts);
}
function padFloorAt(state) {
let spare = null;
while (_padFloors.length) {
const f = _padFloors.pop();
if (spare) spare.width = spare.height = 0;
spare = f.c;
}
if (unrecordedInk || !canvas.width || !canvas.height || state.image) {
if (spare) spare.width = spare.height = 0;
return;
}
_padFloorTake(state, state.strokes.length, spare);
}
function endDraw() {
if (!drawing) return;
if (window.SkriblInkPool) window.SkriblInkPool.end();
if (tool === 'select') {
if (window.SkriblSelectTool) window.SkriblSelectTool.end(lastRawPos);
drawing = false;
document.body.classList.remove('stroking');
currentStroke = [];
return;
}
if (tool === 'shape') {
if (window.SkriblShapeTool) window.SkriblShapeTool.commit(lastRawPos, _constrainActive);
if (!currentStroke.length) { abortStrokeForPinch(); return; }
drawing = false;
document.body.classList.remove('stroking');
commitStrokeWithMirrors();
if (typeof showTakeHint === 'function') showTakeHint();
return;
}
snapStrokeToFinal();
padWaterLift();
drawing = false;
document.body.classList.remove('stroking');
_slActive = false; _wetTooth = false;
commitStrokeWithMirrors();
padWaterKick();
if (typeof showTakeHint === 'function') showTakeHint();
if (PW.sign) PW.sign.tip();
}
function commitActiveStroke() {
if (!drawing) return;
if (window.SkriblInkPool) window.SkriblInkPool.end();
snapStrokeToFinal();
padWaterLift();
drawing = false;
document.body.classList.remove('stroking');
_slActive = false; _wetTooth = false;
padWaterKick();
const laid = recording && currentStroke.length > 0;
if (laid) {
strokes = strokes.concat(currentStroke);
strokeGroups.push(currentStroke.length);
} else if (currentStroke.length > 0) {
unrecordedInk = true;
}
currentStroke = [];
if (laid) padUndoKeep();
}
let strokePointerId = null;
function _canvasDown(e) {
if (pinching) return;
if (drawing && strokePointerId !== null && e.pointerId !== strokePointerId) return;
startDraw(e);
if (drawing) {
strokePointerId = e.pointerId;
try { canvas.setPointerCapture(e.pointerId); } catch (_) {   }
}
}
canvas.addEventListener('pointerdown', _canvasDown);
canvas.addEventListener('pointermove', (e) => {
if (drawing && strokePointerId !== null && e.pointerId !== strokePointerId) return;
continueDraw(e);
});
function _endStrokeFor(e) {
if (strokePointerId !== null && e && e.pointerId !== strokePointerId) return;
strokePointerId = null;
if (drawing) endDraw();
}
canvas.addEventListener('pointerup', _endStrokeFor);
canvas.addEventListener('pointercancel', _endStrokeFor);
canvas.addEventListener('touchstart', (e) => {
const t = e.targetTouches || e.touches;
if (t && t.length >= 2) return;
if (e.cancelable) e.preventDefault();
}, { passive: false });
canvas.addEventListener('touchmove', (e) => { if (e.cancelable) e.preventDefault(); }, { passive: false });
function _releaseChrome(e) {
if (drawing && (strokePointerId === null || !e || e.pointerId === undefined || e.pointerId === strokePointerId)) _endStrokeFor(e);
if (!drawing) document.body.classList.remove('stroking');
}
window.addEventListener('pointercancel', _releaseChrome, true);
window.addEventListener('touchend', (e) => { if (!e.touches || e.touches.length === 0) _releaseChrome(null); }, true);
window.addEventListener('touchcancel', () => _releaseChrome(null), true);
canvas.addEventListener('lostpointercapture', (e) => { if (drawing && e.pointerId === strokePointerId) _endStrokeFor(e); });
if (window.SkriblLostLift) {
window.SkriblLostLift.watch(canvas, {
owner: () => (drawing ? strokePointerId : null),
end: () => _endStrokeFor(null),
down: _canvasDown
});
}
if (window.SkriblInputLog) {
window.SkriblInputLog.watch(canvas, {
editor: 'Pad',
state: () => ({ d: drawing, id: strokePointerId, pin: pinching, play: playing, fin: finishedRecording, tool: tool, g: strokeGroups.length })
});
}
canvas.addEventListener('contextmenu', (e) => {
commitActiveStroke();
e.preventDefault();
});
window.addEventListener('pointerup', _endStrokeFor);
window.addEventListener('blur', () => { if (drawing) commitActiveStroke(); });
let pausedMusic = null;
function pausePlayback() {
if (!playing || playPaused) return;
playPaused = true;
if (!scrubbing) lastTargetMs = Math.min(playTotal, (performance.now() - playStart) * replayRate);
if (_waLoop.playing()) { stopWebAudioLoop(); pausedMusic = 'wa'; }
else if (audioEl && !audioEl.paused) { audioEl.pause(); pausedMusic = 'native'; }
document.body.classList.add('playback-paused');
}
function resumePlayback() {
if (!playing || !playPaused) return;
playPaused = false;
document.body.classList.remove('playback-paused');
playStart = performance.now() - lastTargetMs / replayRate;
const clip = _waLoop.duration();
if (pausedMusic === 'wa') startWebAudioLoop(null, clip > 0 ? (lastTargetMs / replayRate * musicRate() / 1000) % clip : 0);
else if (pausedMusic === 'native' && audioEl) audioEl.play().catch(() => {});
pausedMusic = null;
requestAnimationFrame(editorReplayFrame);
}
if (window.SkriblTapPause) {
window.SkriblTapPause.attach({ surface: canvas, host: canvasWrap,
playing: () => playing, paused: () => playPaused, pause: pausePlayback, resume: resumePlayback });
}
playBtn.addEventListener('click', () => {
if (playing && window.SkriblDrawerDetent) SkriblDrawerDetent.revealTop(canvas);
if (playing && window.SkriblPadRecolor) SkriblPadRecolor.disarm();
});
const SPEED_KEY = 'skribl_replay_rate';
const SONG_KEY = 'skribl_replay_song';
function setSongPick(p) {
songPick = p;
try { localStorage.setItem(SONG_KEY, p || ''); } catch (e) {}
if (!playing || playPaused || !_waLoop.playing()) return;
const at = scrubbing ? lastTargetMs : Math.min(playTotal, (performance.now() - playStart) * replayRate);
const clip = _waLoop.duration();
startWebAudioLoop(null, clip > 0 ? (at / replayRate * musicRate() / 1000) % clip : 0);
}
function setPreviewSpeed(c) {
const now = performance.now();
const at = (playPaused || scrubbing) ? lastTargetMs : Math.min(playTotal, (now - playStart) * replayRate);
setReplayRate(c, playTotal || getPlaybackDuration());
try { localStorage.setItem(SPEED_KEY, String(c)); } catch (e) {}
if (!playing) return;
lastTargetMs = at;
playStart = now - at / replayRate;
if (!playPaused && _waLoop.playing()) startWebAudioLoop(null, _waLoop.elapsed());
}
const REPEAT_KEY = 'skribl_replay_repeat';
const REPEAT_SAYS = { true: 'Repeat: on. Play goes round until you stop it.', false: 'Repeat: off. Play shows it once.' };
const REPEAT_ROOM = 42;
let padRepeat = false;
try { padRepeat = localStorage.getItem(REPEAT_KEY) === '1'; } catch (e) {}
const repeatBtns = [];
function syncRepeat(b) {
const w = REPEAT_SAYS[padRepeat];
b.setAttribute('aria-pressed', String(padRepeat));
if (b._skTitle !== w) {
b._skTitle = w;
if (b.hasAttribute('data-tip')) b.setAttribute('data-tip', w); else b.title = w;
}
}
function makeRepeat() {
const b = document.createElement('button');
b.type = 'button';
b.className = 'rl-repeat';
b.setAttribute('aria-label', 'Repeat');
b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 12c-2-2.67-4-4-6-4a4 4 0 1 0 0 8c2 0 4-1.33 6-4Zm0 0c2 2.67 4 4 6 4a4 4 0 0 0 0-8c-2 0-4 1.33-6 4Z"/></svg>';
b.addEventListener('click', () => {
padRepeat = !padRepeat;
try { localStorage.setItem(REPEAT_KEY, padRepeat ? '1' : '0'); } catch (e) {}
repeatBtns.forEach(syncRepeat);
});
repeatBtns.push(b);
syncRepeat(b);
return b;
}
function replayAgain() {
if (!padRepeat || !playing) return false;
lastTargetMs = 0;
clearAndRestore(() => {
playIndex = 0;
const begin = () => {
if (playComp && playComp.layers === strokeLayersOn()) playComp.reseed();
else playComp = strokeCompositor(ctx, canvas);
playStart = performance.now();
requestAnimationFrame(editorReplayFrame);
};
if (audioEl && musicEnabled && typeof playMusicLooped === 'function') playMusicLooped(playTotal, begin);
else begin();
});
return true;
}
const padLine = document.getElementById('padLine');
let padFull = null;
if (window.SkriblReplayLine) {
try {
const v = localStorage.getItem(SPEED_KEY), c = v === 'fit' ? v : parseFloat(v);
if (c === 'fit' || SkriblReplayLine.RATES.indexOf(c) >= 0) setReplayRate(c, getPlaybackDuration());
const s = localStorage.getItem(SONG_KEY);
if (s === 'with' || s === 'own') songPick = s;
} catch (e) {}
}
if (padLine && playScrub && window.SkriblReplayLine) {
const hosts = [];
const all = (c) => { setPreviewSpeed(c); hosts.forEach(h => h.update()); };
const songs = { song: () => !!(audioEl && musicEnabled), songPick: () => songPick,
pickSong: (p) => { setSongPick(p); hosts.forEach(h => h.update()); } };
const line = SkriblReplayLine.attach(padLine, Object.assign({
choice: () => replayChoice,
playMs: () => playTotal || getPlaybackDuration(),
drawnMs: () => SkriblReplayLine.drawnMs(strokes),
inTime: () => typeof padFollowOn === 'function' && padFollowOn(),
pick: all,
}, songs));
hosts.push(line);
const fullBtn = window.SkriblWatchFull ? SkriblWatchFull.makeButton() : null;
if (fullBtn) padLine.querySelector('.rl-speed').after(fullBtn);
padLine.querySelector('.rl-speed').after(makeRepeat());
const barRepeat = makeRepeat();
barRepeat.id = 'padBarRepeat';
barRepeat.classList.add('at-bar');
barRepeat.hidden = true;
playScrub.after(barRepeat);
const speedOnly = (host) => {
if (!host) return null;
const l = SkriblReplayLine.attach(host, Object.assign({
choice: () => replayChoice, playMs: () => playTotal || getPlaybackDuration(), pick: all,
}, songs));
const b = host.querySelector('.rl-speed');
const name = () => b.setAttribute('aria-label', 'Watching speed, ' + b.textContent);
name();
const h = { update() { l.update(); name(); }, close: l.close, button: b };
hosts.push(h);
return h;
};
const desk = speedOnly(document.getElementById('padSpeed'));
if (desk) desk.button.after(makeRepeat());
const row = speedOnly(document.getElementById('tuneSpeed'));
if (desk) document.getElementById('playWrap').addEventListener('pointerenter', () => desk.update());
const tuneBtn = document.getElementById('tuneBtn');
if (row && tuneBtn) tuneBtn.addEventListener('click', () => row.update());
if (desk) desk.button.addEventListener('click', () => {
if (typeof toast !== 'undefined' && toast) toast.classList.remove('show');
});
const place = () => {
const hide = playScrub.hidden;
if (padLine.hidden !== hide) { padLine.hidden = hide; if (!hide) line.update(); else line.close(); }
const up = !hide && playScrub.classList.contains('in-bar');
if (barRepeat.hidden === up) barRepeat.hidden = !up;
if (hide) return;
padLine.classList.toggle('in-bar', up);
padLine.style.left = playScrub.style.left;
padLine.style.width = playScrub.style.width;
let top = parseFloat(playScrub.style.top) || 0;
if (up) {
const a = playScrub.offsetParent.getBoundingClientRect();
const band = document.getElementById('toolBar').getBoundingClientRect();
const want = Math.min(band.bottom, innerHeight - 24) - playScrub.offsetHeight - a.top;
const span = band.width - 32, bar = span - REPEAT_ROOM;
if (Math.abs(want - top) > 0.5 || Math.abs((parseFloat(playScrub.style.width) || 0) - bar) > 0.5) {
playScrub.style.top = want + 'px';
playScrub.style.width = bar + 'px';
return;
}
padLine.style.width = span + 'px';
barRepeat.style.left = ((parseFloat(playScrub.style.left) || 0) + span - barRepeat.offsetWidth) + 'px';
barRepeat.style.top = (top + (playScrub.offsetHeight - barRepeat.offsetHeight) / 2) + 'px';
const rim = canvasWrap.getBoundingClientRect().bottom - a.top;
const h = padLine.querySelector('.rl-text').offsetHeight;
padLine.style.top = '';
padLine.style.bottom = (padLine.parentNode.clientHeight - top + Math.max(4, (top - rim - h) / 2)) + 'px';
}
else { padLine.style.bottom = ''; padLine.style.top = (top + playScrub.offsetHeight + 10) + 'px'; }
};
new MutationObserver(place).observe(playScrub, { attributes: true, attributeFilter: ['hidden', 'style', 'class'] });
if (fullBtn) {
padFull = SkriblWatchFull.attach({
wrap: canvasWrap, button: fullBtn, carry: [playScrub, barRepeat, padLine], fit: padFullFit,
playing: () => playing, paused: () => playPaused,
play: () => { if (!playing) playBtn.click(); }, pause: pausePlayback, resume: resumePlayback,
canvas: () => canvas,
photo: () => !!(photoBgImg && photoBgImg.src && photoBgImg.style.display !== 'none'),
});
}
}
function padFullFit(on) {
if (on) {
const s = Math.min(canvasWrap.clientWidth / authoredW, canvasWrap.clientHeight / authoredH);
canvas.style.width = Math.round(authoredW * s) + 'px';
canvas.style.height = Math.round(authoredH * s) + 'px';
if (window._skriblSyncPadGrid) window._skriblSyncPadGrid();
layGrain();
return;
}
layoutEditorCanvas();
if (playing) positionScrub();
}
window._skriblFullFit = () => { if (!padFull || !padFull.isOn()) return false; padFullFit(true); return true; };
let padMap = null;
let padSit = null;
if (playScrub && window.SkriblReplayLine) {
padStrip = SkriblReplayLine.scrub(playScrub, {
points: () => playTimeline || [], total: () => playTotal, map: () => padMap,
sittings: () => padSit,
frac: () => (playTotal ? (playPaused || scrubbing ? lastTargetMs
: Math.min(playTotal, (performance.now() - playStart) * replayRate)) / playTotal : 0),
seek: editorSeek,
start: () => { scrubbing = true; },
end: () => { scrubbing = false; playStart = performance.now() - lastTargetMs / replayRate; },
});
padStrip.drag(canvas, () => playing);
new MutationObserver(() => {
if (playScrub.hidden || !playTimeline) return;
padMap = SkriblReplayLine.clockMap(playTimeline, strokes);
padSit = typeof sittingStarts === 'function' && playTotal
? sittingStarts().map(p => { const e = playTimeline.find(q => q.i >= p); return (e ? e.playT : playTotal) / playTotal; }) : [];
if (!padSit.length) padSit = null;
padStrip.reset();
padStrip.paint(0);
}).observe(playScrub, { attributes: true, attributeFilter: ['hidden'] });
}
window.SkriblCapture = { commitActiveStroke: commitActiveStroke };
