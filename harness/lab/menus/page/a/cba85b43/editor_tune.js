
(function () {
'use strict';
var gridOn = false, gridCtl = null;
var gridBtn = document.getElementById('gridBtn');
var padGridEl = document.getElementById('padGrid');
window._skriblSyncPadGrid = function () {
if (!gridOn) return;
if (!gridCtl) {
if (!padGridEl || typeof skriblGrid !== 'function') return;
gridCtl = skriblGrid(canvas, padGridEl);
}
gridCtl.sync();
};
if (gridBtn && padGridEl) {
gridBtn.addEventListener('click', function () {
gridOn = !gridOn;
window._skriblSyncPadGrid();
gridBtn.classList.toggle('active', gridOn);
padGridEl.classList.toggle('on', gridOn);
gridBtn.setAttribute('aria-checked', String(gridOn));
if (_renderGridDensity) _renderGridDensity();
});
}
var _renderGridDensity = window.SkriblGrid ? window.SkriblGrid.wireDensity(
function () { return gridOn; },
function () { window._skriblSyncPadGrid(); }) : function () {};
if (window.SkriblStrokeLayers) {
window.SkriblStrokeLayers.create({
btn: document.getElementById('strokeLayersBtn'),
});
}
var PAUSE_KEY = 'skribl_pause_mode';
var pauseSeg = document.getElementById('pauseSeg');
if (pauseSeg && typeof setPauseMode === 'function') {
var startMode = 'tight';
try {
var savedP = localStorage.getItem(PAUSE_KEY);
if (savedP) startMode = savedP;
} catch (e) {}
setPauseMode(startMode);
var renderPause = function () {
var cur = (typeof pauseMode !== 'undefined') ? pauseMode : 'tight';
var btns = pauseSeg.querySelectorAll('[data-pause]');
for (var i = 0; i < btns.length; i++) {
btns[i].classList.toggle('on', btns[i].getAttribute('data-pause') === cur);
}
};
renderPause();
pauseSeg.addEventListener('click', function (e) {
var b = e.target.closest ? e.target.closest('[data-pause]') : null;
if (!b || !pauseSeg.contains(b)) return;
setPauseMode(b.getAttribute('data-pause'));
try { localStorage.setItem(PAUSE_KEY, b.getAttribute('data-pause')); } catch (e2) {}
renderPause();
if (typeof updateDrawingTimeLabels === 'function') updateDrawingTimeLabels();
});
window._skriblSyncPauseSeg = renderPause;
}
function _padTyping(el) {
if (!el) return false;
var t = (el.tagName || '').toLowerCase();
return t === 'input' || t === 'textarea' || t === 'select' || el.isContentEditable;
}
function _nudgeBrush(delta) {
var r = document.getElementById('brushSizeRange');
if (!r) return;
var next = Math.max(+r.min, Math.min(+r.max, (+r.value || 0) + delta));
if (next === +r.value) return;
r.value = String(next);
r.dispatchEvent(new Event('input', { bubbles: true }));
}
document.addEventListener('keydown', function (e) {
if (_padTyping(e.target) || document.body.classList.contains('on-bloob')) return;
if (e.ctrlKey || e.metaKey || e.altKey) return;
var k = e.key;
if (k === 'p' || k === 'P') { if (typeof setTool === 'function') setTool('pen'); return; }
if (k === 'e' || k === 'E') {
if (window.SkriblPadRecolor) window.SkriblPadRecolor.disarm();
if (typeof setTool === 'function') setTool('eraser');
return;
}
if (k === '[') { _nudgeBrush(-1); return; }
if (k === ']') { _nudgeBrush(1); return; }
if (k === 'g' || k === 'G') { if (gridBtn) gridBtn.click(); return; }
if (k === ' ' || e.code === 'Space') {
if (window.SkriblCanvasZoom && window.SkriblCanvasZoom.ownsSpace(e.target)) return;
if (typeof ZoomView !== 'undefined' && ZoomView && ZoomView.isZoomed()) return;
var pw = document.getElementById('playWrap'), pb = document.getElementById('playBtn');
if (!pw || pw.hidden || !pb || pb.disabled) return;
e.preventDefault();
if (!e.repeat) pb.click();
}
});
var tuneBtnEl = document.getElementById('tuneBtn');
var tuneShellEl = document.getElementById('tuneShell');
function padTuneOpen() { return !!tuneShellEl && tuneShellEl.classList.contains('open'); }
function setPadTune(open) {
if (!tuneBtnEl || !tuneShellEl) return;
if (open && _padDrawerCtl) _padDrawerCtl.open(null);
tuneShellEl.classList.toggle('open', open);
tuneShellEl.setAttribute('aria-hidden', String(!open));
tuneShellEl.inert = !open;
tuneBtnEl.classList.toggle('open', open);
tuneBtnEl.setAttribute('aria-expanded', String(open));
if (open) {
window._skriblSyncPadGrid();
if (window._skriblSyncPauseSeg) window._skriblSyncPauseSeg();
}
}
if (tuneBtnEl) tuneBtnEl.addEventListener('click', function () { if (typeof closeMenu === 'function') closeMenu(); setPadTune(!padTuneOpen()); });
var tuneDoneEl = document.getElementById('tuneDone');
if (tuneDoneEl) tuneDoneEl.addEventListener('click', function () { setPadTune(false); });
window._skriblClosePadTune = function () { setPadTune(false); };
document.addEventListener('keydown', function (e) {
if (e.key === 'Escape' && padTuneOpen()) setPadTune(false);
});
})();
