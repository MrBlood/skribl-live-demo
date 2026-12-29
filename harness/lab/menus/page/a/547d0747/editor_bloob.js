
(function () {
'use strict';
const layer = document.getElementById('zoomLayer');
if (!window.SkriblBloobSide || !window.SkriblBloob || !window.SkriblTextLook || !document.getElementById('sidePill') || !layer || !_padDrawerCtl) return;
let held = 0, holding = 0;
function hold(on) {
clearInterval(holding); holding = 0;
if (!recording) return;
if (!on) return;
held = Date.now() - startTime;
holding = setInterval(() => { if (recording) startTime = Date.now() - held; else { clearInterval(holding); holding = 0; } }, 40);
}
window.SkriblSides = window.SkriblBloobSide({
frame: canvasWrap, layer: layer,
bar: document.querySelector('.header'), stage: canvasArea, dock: document.getElementById('toolBar'),
places: () => ['penToolBtn', 'eraserToolBtn', 'shapeToolBtn', 'undoBtn', 'redoBtn', 'mediaOpenBtn'].map((id) => document.getElementById(id)),
drawers: _padDrawerCtl, after: document.getElementById('txSheet'),
play: { wrap: playWrap, button: playBtn, face: (on) => setPlayBtn(on) },
rate: (ms) => (window.SkriblReplayLine ? SkriblReplayLine.rate(replayChoice, ms) : 1) || 1,
size: getCanvasLogicalSize,
paper: () => bgColor,
grain: () => bgGrain,
ink: (c) => {
const s = getCanvasLogicalSize();
if (PW.wc) PW.wc.draw(c);
c.drawImage(canvas, 0, 0, s.width, s.height);
},
photo: (c, a) => { const s = getCanvasLogicalSize(); skriblPhotoInto(c, s.width, s.height, a); },
may: () => {
if (drawing) return false;
if (playing) stopPlayback();
return true;
},
leaves: (to) => {
if (to !== 'bloob') return hold(false);
if (previewingLoop) stopLoopPreview();
if (pickingColor) stopPicking();
if (typeof exitReposition === 'function') exitReposition();
if (window._skriblClosePadTune) window._skriblClosePadTune();
bloob.side(true);
hold(true);
},
turned: (to) => { if (to !== 'bloob') bloob.side(false); },
changed: (b) => bloob.typed(b),
rests: () => bloob.rests(),
full: (n) => showToast('A Bloob holds ' + n.toLocaleString() + ' letters, and this one is full.', null),
hand: (back) => {
const at = document.getElementById('txSheet').getAttribute('data-hand');
if (window.SkriblHandOver && window.SkriblHandOver.open(at, back)) return true;
flushPadDraft(); window.location.href = at;
return false;
},
free: (t) => !!(window.SkriblCanvasZoom && window.SkriblCanvasZoom.ownsSpace(t))
});
SkriblSides.put(bloob.kept());
document.addEventListener('skribl:opened', () => bloob.rests());
})();
