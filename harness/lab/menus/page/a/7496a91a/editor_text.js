
(function () {
'use strict';
if (!window.SkriblText || window.SKRIBL_LETTERS === true) return;
let begun = false;
const drawers = (typeof _padDrawerCtl !== 'undefined') ? _padDrawerCtl : null;
if (drawers && drawers.add) {
drawers.add('text', { panel: 'txSheet', onClose: () => window.SkriblText.closed() });
}
window.SkriblText.attach({
canvas: canvas,
changed: function () { if (typeof scheduleAutosave === 'function') scheduleAutosave(); },
logical: getCanvasLogicalSize,
pen: function () { return { color: penColorFor(color), size: size }; },
paper: function () { return bgColor; },
begin: function () {
if (playing) stopPlayback();
const was = recording;
if (finishedRecording && !recording) beginRecording(strokes.length > 0);
else if (!recording && !hasContent) beginRecording(false);
begun = !was && recording;
undoStack.push(makeHistoryState());
if (undoStack.length > 30) undoStack.shift();
padFloorKeep();
undoBtn.disabled = false;
redoStack = [];
redoBtn.disabled = true;
hasContent = true;
updateClearVisibility();
updateEmptyHint();
return recording ? Date.now() - startTime : 0;
},
draw: function (pts, from, to) {
if (from === 0) drawDot(pts[0].x, pts[0].y, pts[0].color, pts[0].size, false);
for (let i = Math.max(1, from); i <= to; i++) {
drawLine(pts[i - 1].x, pts[i - 1].y, pts[i].x, pts[i].y, pts[i].color, pts[i].size, false);
}
},
stroke: function (pts, t0) {
currentStroke = pts.map((p, i) => ({
x: p.x, y: p.y, color: p.color, size: p.size,
t: recording ? t0 + p.t : 0, ...(i === 0 ? { start: true } : {}), erase: false
}));
commitStrokeWithMirrors(true);
},
end: function (n, ms, hurried) {
const stop = begun && recording && !hurried;
begun = false;
if (stop) endRecordingTake();
else if (typeof showTakeHint === 'function') showTakeHint();
if (typeof scheduleAutosave === 'function') scheduleAutosave();
},
skip: function (ms) { if (recording) startTime -= ms; },
say: function (words) { if (typeof showToast === 'function') showToast(words, null); },
drawer: function (open) {
if (!drawers || !drawers.add) { document.getElementById('txSheet').hidden = !open; return; }
if (open) drawers.open('text');
else if (drawers.isOpen('text')) drawers.open(null);
},
dock: function () { return document.getElementById('toolBar'); },
active: function () { return tool === 'shape' && shapeKind === 'text'; },
});
if (typeof _SHAPE_GLYPH !== 'undefined') _SHAPE_GLYPH.text = '<path d="M4 4.5h10M9 4.5V15"/>';
window.SkriblTextTool = {
wants: function () { return tool === 'shape' && shapeKind === 'text'; },
};
})();
