
(function initMoreTools() {
const opacitySlider = document.getElementById('opacitySlider');
const opacityVal = document.getElementById('opacityVal');
if (opacitySlider) {
opacitySlider.addEventListener('input', () => {
const v = parseInt(opacitySlider.value, 10);
strokeOpacity = v / 100;
if (opacityVal) opacityVal.textContent = v + '%';
if (typeof updateSliderFill === 'function') updateSliderFill(opacitySlider);
});
if (typeof updateSliderFill === 'function') updateSliderFill(opacitySlider);
}
if (window.SkriblDrawTiles) window.SkriblDrawTiles.attach(document.getElementById('drawPanel'));
const smoothSeg = document.getElementById('smoothSeg');
if (smoothSeg && window.SkriblSmoothing) {
window.SkriblSmoothing.create({
seg: smoothSeg,
onChange: a => { smoothingAlpha = a; },
});
}
const eraserSeg = document.getElementById('eraserSeg');
if (eraserSeg && window.SkriblEraser) {
window.SkriblEraser.create({
seg: eraserSeg,
onChange: () => { if (typeof updateEraserCursor === 'function') updateEraserCursor(); },
});
}
const brushSeg = document.getElementById('brushSeg');
if (brushSeg && window.SkriblBrush) {
window.SkriblBrush.create({ seg: brushSeg });
if (window.SkriblPaintRow) window.SkriblPaintRow.mount();
}
const pressureSeg = document.getElementById('pressureSeg');
if (pressureSeg && window.SkriblPressure) {
window.SkriblPressure.create({ seg: pressureSeg });
}
const eyedropperBtn = document.getElementById('eyedropperBtn');
if (eyedropperBtn && window.SkriblEyedropper) {
_eyedropper = window.SkriblEyedropper.create({
button: eyedropperBtn,
surface: canvas,
idleCursor: '',
onChange: v => {
pickingColor = v;
const dp = document.getElementById('drawPanel');
if (window.SkriblDrawerDetent && dp) window.SkriblDrawerDetent.veil(dp, v && !dp.hidden);
if (!v) updateCanvasLockCue();
},
focusHome: () => document.getElementById('penToolBtn'),
getPoint: ev => getPos(ev),
artwork: () => padArtwork(),
dpr: () => canvasRatio(),
bg: () => bgColor,
current: () => color,
onPick: hex => { setPenColor(hex); stopPicking(); },
});
}
const recolorBtn = document.getElementById('recolorBtn');
if (recolorBtn && window.SkriblRecolor) {
let gesture = -1;
window.SkriblPadRecolor = window.SkriblRecolor.create({
button: recolorBtn,
dock: document.getElementById('toolBar'),
surface: canvas,
color: () => color,
lines: () => ({ pts: strokes, groups: strokeGroups }),
point: ev => getPos(ev),
unit: () => canvas.width / (getCanvasLogicalSize().width || 1),
art: () => padArtwork(),
begin: () => {
undoStack.push(makeHistoryState());
if (undoStack.length > 30) undoStack.shift();
padFloorKeep();
undoBtn.disabled = false;
redoStack = [];
redoBtn.disabled = true;
const last = recolors[recolors.length - 1];
gesture = last && Number.isInteger(last.k) ? last.k + 1 : 0;
},
apply: (g0, g1, hex, at) => {
let a = 0, changed = false;
for (let g = 0; g < g0; g++) a += strokeGroups[g];
for (let g = g0; g <= g1; g++) {
const n = strokeGroups[g], was = strokes[a] ? strokes[a].color : null;
let here = false;
const w = SkriblRecolor.painted ? SkriblRecolor.painted(strokes[a], hex) : null;
if (w) {
strokes[a] = w.q;
for (let i = a + 1; i < a + n; i++) strokes[i] = Object.assign({}, strokes[i], { color: w.color });
here = true;
if (typeof padWaterKick === 'function') padWaterKick();
} else if (w === null) for (let i = a; i < a + n; i++) {
const c = SkriblRecolor.tint(strokes[i].color, hex);
if (c !== strokes[i].color) { strokes[i] = Object.assign({}, strokes[i], { color: c }); here = true; }
}
if (here) {
const r = { g: g, n: strokes.length, k: gesture, at: Math.max(0, Math.min(n - 1, at - a)), was: was, to: strokes[a].color };
if (recording) r.t = Date.now() - startTime;
recolors.push(r);
changed = true;
}
a += n;
}
return changed;
},
repaint: () => clearAndRestore(() => paintStrokesStatic(strokes)),
end: () => { if (typeof scheduleAutosave === 'function') scheduleAutosave(); },
undoButton: undoBtn,
redoButton: redoBtn,
openColors: () => openDrawer('draw'),
closeColors: () => openDrawer(null),
colorsOpen: () => !!(_padDrawerCtl && _padDrawerCtl.isOpen('draw')),
focusHome: () => document.getElementById('penToolBtn'),
onChange: on => {
if (on) {
if (pickingColor) stopPicking();
if (typeof exitReposition === 'function') exitReposition();
openDrawer(null);
if (tool !== 'pen') setTool('pen');
} else {
updateCanvasLockCue();
}
},
});
}
const clearDrawerBtn = document.getElementById('clearDrawerBtn');
if (clearDrawerBtn) {
let armed = false, armTimer = null;
const label = clearDrawerBtn.querySelector('span');
const disarm = () => { armed = false; clearDrawerBtn.classList.remove('armed'); if (label) label.textContent = 'Clear drawing'; };
clearDrawerBtn.addEventListener('click', () => {
if (recording) { showToast('Tap Done to finish this take first', clearDrawerBtn); return; }
if (!armed) {
armed = true;
clearDrawerBtn.classList.add('armed');
if (label) label.textContent = 'Tap again to clear drawing';
clearTimeout(armTimer);
armTimer = setTimeout(disarm, 3000);
return;
}
clearTimeout(armTimer);
disarm();
const _clearSnap = hasContent ? makeHistoryState() : null;
if (typeof padSlot !== 'undefined' && padSlot) padSlot.leave();
clearCanvas();
if (typeof scheduleAutosave === 'function') scheduleAutosave();
clearBackup = _clearSnap; updateClearUndoBtn();
});
}
try {
const saved = JSON.parse(localStorage.getItem('skribl_recent_colors') || '[]');
if (Array.isArray(saved)) {
recentColors = saved.filter(c => /^#[0-9a-f]{6}$/.test(c)).slice(0, 6);
renderRecent();
}
} catch (e) {}
})();
