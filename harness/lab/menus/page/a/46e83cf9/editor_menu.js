
const menuBtn = document.getElementById('menuBtn');
const menuOverlay = document.getElementById('menuOverlay');
const menuSheet = document.getElementById('menuSheet');
let menuCloseTimer = null;
function openMenu() {
clearTimeout(menuCloseTimer);
if (window.SkriblSheetSwipe) window.SkriblSheetSwipe.cancelSlide(menuSheet);
updateClearVisibility();
if (window.SkriblMenuPages) window.SkriblMenuPages.reset();
if (window._skriblSyncHintToggle) window._skriblSyncHintToggle();
if (window._skriblSyncThemeToggle) window._skriblSyncThemeToggle();
menuOverlay.hidden = false;
if (menuBtn) menuBtn.setAttribute('aria-expanded', 'true');
requestAnimationFrame(() => {
menuOverlay.classList.add('open');
if (window.SkriblModal) window.SkriblModal.open(menuSheet, menuBtn);
});
}
function closeMenu(instant) {
menuOverlay.classList.remove('open');
if (menuBtn) menuBtn.setAttribute('aria-expanded', 'false');
clearTimeout(menuCloseTimer);
if (window.SkriblModal) window.SkriblModal.close(menuSheet);
if (instant) {
menuOverlay.hidden = true;
} else {
menuCloseTimer = setTimeout(() => { menuOverlay.hidden = true; }, 350);
}
}
menuBtn.addEventListener('click', (e) => {
e.stopPropagation();
if (!menuOverlay.classList.contains('open')) openMenu(); else closeMenu();
});
menuOverlay.addEventListener('click', (e) => {
if (!e.target.closest('.menu-sheet')) closeMenu();
});
function resetAll() {
clearCanvas();
const _rm = (kind) => {
const b = document.getElementById(kind + 'Remove');
if (!b || b.hidden) return;
if (window.SkriblPendingCards && window.SkriblPendingCards.removeNow) window.SkriblPendingCards.removeNow(kind);
else b.click();
};
_rm('music');
_rm('photo');
bgColor = window.SkriblCanvasGround ? window.SkriblCanvasGround.start() : '#0d0f14';
document.querySelectorAll('.bg-swatch').forEach(b => b.classList.toggle('active', b.dataset.bg === bgColor));
canvasWrap.style.backgroundColor = bgColor;
bgGrain = '';
if (window._skriblGrainRow) _skriblGrainRow.show('');
if (typeof markGround === 'function') markGround();
if (window.SkriblPaintRow) SkriblPaintRow.fresh();
authorLoop = false;
if (typeof clearAutosave === 'function') clearAutosave();
}
function clearAllWithUndo(again) {
const prevDraft = window.SkriblSavedDrafts ? window.SkriblSavedDrafts.forget() : null;
let snap = null;
if (mediaBusy === 0) {
try { snap = serializeSkribl({ draft: true }); } catch (err) { snap = null; }
}
const owed = typeof padOwed === 'function' ? padOwed() : null;
resetAll();
const prevName = window.SkriblName && window.SkriblName.reset ? window.SkriblName.reset() : null;
const prevWords = window.SkriblText && window.SkriblText.forget ? window.SkriblText.forget() : '';
const prevPost = padSheet() ? padSheet().forget() : null;
if (!snap || !window.SkriblNewUndo) return;
window.SkriblNewUndo.offer({
say: (msg, action) => showToast(msg, null, action),
undo: () => {
loadSkribl(snap);
if (owed) padOwedBack(owed);
if (window.SkriblName) window.SkriblName.restore(prevName);
if (prevWords && window.SkriblText) window.SkriblText.restore(prevWords);
if (prevPost) padSheet().typed(prevPost);
if (window.SkriblSavedDrafts) window.SkriblSavedDrafts.resume(prevDraft);
},
redo: again || clearAllWithUndo
});
}
(function initNewSkribl() {
const item = document.getElementById('clearMenuItem');
if (!item) return;
item.addEventListener('click', () => {
if (recording) { showToast('Tap Done to finish this take first', item); return; }
if (mediaBusy > 0) { showToast('Preparing media \u2014 try again in a moment', item); return; }
const want = window.SkriblMenuPages ? window.SkriblMenuPages.chosenSize() : null;
const seg = want && document.querySelector('#canvasSeg button[data-size="' + want + '"]');
const reshape = !!(seg && !seg.classList.contains('on'));
const work = hasContent || recorded || (typeof _mediaPresent === 'function' && _mediaPresent())
|| (window.SkriblCanvasGround && bgColor !== window.SkriblCanvasGround.start()) || !!bgGrain
|| !!(window.SkriblText && window.SkriblText.words && window.SkriblText.words())
|| !!(typeof bloob !== 'undefined' && bloob.kept());
const again = () => {
clearAllWithUndo(again);
if (seg && !seg.classList.contains('on')) seg.click();
};
if (work) clearAllWithUndo(again);
closeMenu();
if (reshape) seg.click();
if (!work && !reshape) showToast('Already a fresh one');
});
})();
function openSaveBackup() {
if (window.SkriblName && window.SkriblName.open) {
window.SkriblName.open({ label: 'Save as a file', onConfirm: saveDraft });
} else {
saveDraft();
}
}
bindEl('saveDraftItem', 'click', () => {
closeMenu();
openSaveBackup();
});
bindEl('loadDraftItem', 'click', () => {
document.getElementById('draftInput').click();
closeMenu();
});
(function setupSheetGestures() {
const sheet = document.getElementById('menuSheet');
if (!sheet || !window.SkriblSheetSwipe) return;
window.SkriblSheetSwipe.attach(sheet, { handle: sheet.querySelector('.menu-handle'), close: closeMenu });
})();
document.addEventListener('keydown', (e) => {
if (e.key === 'Escape' && !menuOverlay.hidden) closeMenu();
if (e.key === 'Escape' && helpDrawer && !helpDrawer.hidden) closeHelpDrawer();
const typing = /^(INPUT|TEXTAREA|SELECT)$/.test((e.target && e.target.tagName) || '') ||
(e.target && e.target.isContentEditable);
if (!typing && (e.ctrlKey || e.metaKey) && (e.key === 'z' || e.key === 'Z')) {
e.preventDefault();
if (e.shiftKey) { if (!redoBtn.disabled) redoBtn.click(); }
else { if (!undoBtn.disabled) undoBtn.click(); }
} else if (!typing && (e.ctrlKey || e.metaKey) && (e.key === 'y' || e.key === 'Y')) {
e.preventDefault();
if (!redoBtn.disabled) redoBtn.click();
}
});
undoBtn.addEventListener('click', () => {
if (undoStack.length === 0) return;
if (playing) stopPlayback();
if (pickingColor) stopPicking();
redoStack.push(makeHistoryState());
redoBtn.disabled = false;
const prev = undoStack.pop();
if (!padUndoRestore(prev)) padUndoRepaint(prev);
strokes = prev.strokes.slice();
strokeGroups = prev.strokeGroups.slice();
recolors = (prev.recolors || []).slice();
if (window.SkriblPadRecolor) SkriblPadRecolor.settle();
const restored = prev.hasContent === undefined ? strokes.length > 0 : prev.hasContent;
if (recording && !strokes.length && !restored) unwindEmptyTake();
syncStateAfterHistoryChange(restored);
if (undoStack.length === 0) undoBtn.disabled = true;
if (window.SkriblCanvasGround) window.SkriblCanvasGround.turned(redoStack[redoStack.length - 1], prev);
});
redoBtn.addEventListener('click', () => {
if (redoStack.length === 0) return;
if (playing) stopPlayback();
if (pickingColor) stopPicking();
undoStack.push(makeHistoryState());
undoBtn.disabled = false;
const next = redoStack.pop();
if (!padUndoRestore(next)) padUndoRepaint(next);
strokes = next.strokes.slice();
strokeGroups = next.strokeGroups.slice();
recolors = (next.recolors || []).slice();
if (window.SkriblPadRecolor) SkriblPadRecolor.settle();
syncStateAfterHistoryChange(next.hasContent === undefined ? strokes.length > 0 : next.hasContent);
if (redoStack.length === 0) redoBtn.disabled = true;
if (window.SkriblCanvasGround) window.SkriblCanvasGround.turned(undoStack[undoStack.length - 1], next);
});
const helpItem = document.getElementById('helpItem');
const helpDrawer = document.getElementById('helpDrawer');
const helpClose = document.getElementById('helpClose');
const helpBackdrop = document.getElementById('helpBackdrop');
let helpCloseTimer = null;
function openHelpDrawer(now) {
if (now !== true && window.skriblLoadHelp && !window.SkriblHelpReady) {
const open = () => openHelpDrawer(true);
window.skriblLoadHelp().then(open, open);
return;
}
clearTimeout(helpCloseTimer);
document.documentElement.classList.add('help-open');
helpDrawer.hidden = false;
helpDrawer.classList.remove('closing');
requestAnimationFrame(() => {
helpDrawer.classList.add('open');
if (window.SkriblModal) window.SkriblModal.open(helpDrawer);
});
}
if (helpItem) helpItem.addEventListener('click', () => { closeMenu(true); openHelpDrawer(); });
function closeHelpDrawer() {
clearTimeout(helpCloseTimer);
if (window.SkriblModal) window.SkriblModal.close(helpDrawer);
helpDrawer.classList.add('closing');
helpDrawer.classList.remove('open');
helpCloseTimer = setTimeout(() => {
helpDrawer.hidden = true;
helpDrawer.classList.remove('closing');
document.documentElement.classList.remove('help-open');
}, 250);
}
helpClose.addEventListener('click', closeHelpDrawer);
helpBackdrop.addEventListener('click', closeHelpDrawer);
document.addEventListener('DOMContentLoaded', function () {
if (!window.SkriblSavedDrafts) return;
window.SkriblSavedDrafts.init({
kind: 'pad',
serialize: function () {
var d = serializeSkribl({ draft: true }), w = padSheet() && padSheet().words();
if (w) d.post = w;
return bloob.always(d);
},
load: function (d) {
loadSkribl(d);
if (padSheet()) { padSheet().forget(); padSheet().typed(d.post); }
},
hasContent: function () {
return !!(hasContent || (typeof strokes !== 'undefined' && strokes.length)
|| (typeof photoAttached === 'function' && photoAttached())
|| (audioEl && audioEl._fileName)
|| (typeof _mediaPresent === 'function' && _mediaPresent())
|| (typeof bloob !== 'undefined' && bloob.kept())
|| (typeof _inFlight !== 'undefined' && _inFlight.photo)
|| (typeof _restoring !== 'undefined' && (_restoring.photo || _restoring.music)));
},
busy: function () {
return !!((typeof mediaBusy !== 'undefined' && mediaBusy > 0)
|| (typeof _inFlight !== 'undefined' && _inFlight.photo)
|| (typeof _restoring !== 'undefined' && ((_restoring.photo && !_missed.photo) || (_restoring.music && !_missed.music)))
|| (typeof padWrap !== 'undefined' && !!padWrap.seeking() && !_missed.wrap));
},
pending: function () {
return !!((typeof _restoring !== 'undefined' && (_restoring.photo || _restoring.music))
|| (typeof _inFlight !== 'undefined' && _inFlight.photo)
|| (typeof mediaBusy !== 'undefined' && mediaBusy > 0)
|| (typeof pendingPhotoMeta !== 'undefined' && pendingPhotoMeta)
|| (typeof pendingMusicMeta !== 'undefined' && pendingMusicMeta));
},
gone: function () { return typeof _none !== 'undefined' && _none.wrap; },
paperOwed: function () { return wrapOwed(); },
unposted: function () { return typeof bloob !== 'undefined' && bloob.stays(); },
thumbnail: function () { return bloob.small() || (window.skriblPreviewCanvas ? window.skriblPreviewCanvas() : document.getElementById('canvas')); },
otherUrl: function () { var a = document.getElementById('flipBtn'); return a ? a.getAttribute('href') : null; },
closeMenu: function () { if (typeof closeMenu === 'function') closeMenu(true); },
toast: function (m) { showToast(m, document.getElementById('menuBtn')); }
});
});
document.addEventListener('skribl:opened', function () {
var t = document.getElementById('toast');
if (!t || t.hidden || !t.classList.contains('show')) return;
t.classList.remove('show');
requestAnimationFrame(function () {
if (t.classList.contains('show')) return;
t.querySelectorAll('.toast-action').forEach(function (b) { b.style.pointerEvents = 'none'; });
});
});
