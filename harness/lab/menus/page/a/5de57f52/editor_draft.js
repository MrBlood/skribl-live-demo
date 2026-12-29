
const AUTOSAVE_KEY = 'skribl_autosave_v1';
const PAD_DRAFT_OFF = (typeof window !== 'undefined' &&
(window.SKRIBL_MODE === 'compose' || window.SKRIBL_LETTERS === true || !!window.SKRIBL_REWRAP || !!window.SKRIBL_REEDIT));
const padSlot = (window.SkriblOtherTab && !PAD_DRAFT_OFF) ? window.SkriblOtherTab.slot(AUTOSAVE_KEY) : null;
const shapeNote = window.SkriblChromeFit;
function slotWrite(text) {
if (PAD_DRAFT_OFF) return;
if (padSlot) padSlot.write(text); else localStorage.setItem(AUTOSAVE_KEY, text);
if (shapeNote) shapeNote.note('pad', { w: authoredW, h: authoredH, ink: !!hasContent });
}
function slotRemove() {
if (padSlot) padSlot.remove(); else localStorage.removeItem(AUTOSAVE_KEY);
if (shapeNote) shapeNote.note('pad', null);
}
let draftRev = 0;
let durableRev = 0;
const mediaDraft = { photo: 'none', music: 'none' };
const _mediaFile = { photo: null, music: null };
const _mediaSeq = { photo: 0, music: 0 };
const MEDIA_STORE_TIMEOUT_MS = 12000;
const _mediaId = { photo: null, music: null };
const _picked = { photo: null, music: null };
const _refusedFirst = { photo: null, music: null };
const _mediaWas = { photo: null, music: null };
function idNamed(kind) {
const was = _mediaWas[kind];
return (was && mediaDraft[kind] !== 'durable') ? was.id : _mediaId[kind];
}
const _ownPending = new Set();
const _missed = { photo: false, music: false, wrap: false };
const _none = { photo: false, music: false, wrap: false };
let _lent = [];
function owing(kind, none) {
if (kind) { _missed[kind] = true; _none[kind] = !!none; showAutosaveStatus('saved-no-media'); }
if (window.skriblLoadVendor) window.skriblLoadVendor('owed').then(() => { if (kind) askLater(); }, () => {   });
}
function wrapLost() { return wrapOwed() && _missed.wrap; }
const _legacyTexts = (base, texts) => texts.some((t) => {
const d = JSON.parse(t);
if (base === 'pad:wrap') return !!(d.wrap && d.wrap.paper && d.wrap.paper.left && !d.wrap.id && !d.wrap.to);
const m = base === 'pad:photo' ? d.photoMeta : d.musicMeta;
return !!(m && m.name && !m.id);
});
const padBytes = (padSlot && window.SkriblOtherTab.bytes && window.SkriblDraftStore) ? window.SkriblOtherTab.bytes({
name: AUTOSAVE_KEY,
store: window.SkriblDraftStore,
bases: ['pad:photo', 'pad:music', 'pad:wrap'],
texts: () => padSlot.texts(),
live: () => {
const pend = (m) => (m && m.id) || null;
return [_mediaId.photo, _mediaId.music,
_picked.photo && _picked.photo.id, _picked.music && _picked.music.id,
pend(_picked.photo && _picked.photo.record), pend(_picked.music && _picked.music.record),
pend(typeof pendingPhotoMeta !== 'undefined' ? pendingPhotoMeta : null),
pend(typeof pendingMusicMeta !== 'undefined' ? pendingMusicMeta : null),
pend(_inFlight.photo),
...padWrap.ids(), ..._ownPending, ..._lent].filter(Boolean);
},
legacy: _legacyTexts,
loose: ['pad:wrap'],
hold: (ids) => padSlot.hold(ids),
held: () => padSlot.held(),
unhold: () => padSlot.unhold()
}) : null;
function padStillComing() {
const asked = typeof pendingPhotoMeta !== 'undefined' && (pendingPhotoMeta || pendingMusicMeta);
return !!asked;
}
function padKeepShown() {
if (padStillComing() || wrapOwed()) return false;
return window.SkriblOtherTab.keepShown();
}
function bytesKey(kind) { return padBytes ? padBytes.key('pad:' + kind, _mediaId[kind]) : null; }
function newBytesId(kind) { _mediaWas[kind] = null; _mediaId[kind] = padBytes ? padBytes.mint() : null; }
function noteBytes() {
if (padBytes && !PAD_DRAFT_OFF && !document.body.classList.contains('player-mode')) padBytes.note();
}
let _sweepTimer = 0;
function sweepSoon() {
if (!padBytes || PAD_DRAFT_OFF || document.body.classList.contains('player-mode')) return;
clearTimeout(_sweepTimer);
_sweepTimer = setTimeout(() => { padBytes.sweep().then((gone) => { if (gone.length && [mediaDraft.photo, mediaDraft.music, padWrap.state()].includes('failed')) scheduleAutosave(); }); }, 5000);
}
function letBytesGo(kind) {
_mediaId[kind] = null;
_mediaWas[kind] = null;
sweepSoon();
}
function nameSoon() {
if (PAD_DRAFT_OFF || !padSlot) return;
if (draftRev === durableRev && padSlot.wouldMove()) {
try { if (!padSlot.frozen()) padSlot.amend(JSON.stringify(serializeAutosave())); } catch (e) { console.error('[skribl] a waiting copy could not be said again: ' + _errName(e)); }
return;
}
scheduleAutosave();
}
function ownKeyFor(kind) {
const file = _mediaFile[kind];
if (!padBytes || PAD_DRAFT_OFF || !file || _mediaId[kind]) return;
const id = padBytes.mint(), seq = _mediaSeq[kind];
_ownPending.add(id);
SkriblDraftStore.put(padBytes.key('pad:' + kind, id), { blob: file, name: file.name, type: file.type, savedAt: Date.now() })
.then(() => {
const mine = seq === _mediaSeq[kind] && _mediaFile[kind] === file && !_mediaId[kind];
if (mine) _mediaId[kind] = id;
_ownPending.delete(id);
if (mine) nameSoon();
})
.catch((e) => { _ownPending.delete(id); console.error('[skribl] ' + kind + ' bytes: a key of its own could not be written: ' + _errName(e)); });
}
function padPickTaken(kind, file) {
const c = _picked[kind];
if (!c || c.file !== file) return;
_picked[kind] = null;
_missed[kind] = _none[kind] = false;
_mediaSeq[kind]++;
_mediaFile[kind] = file;
_mediaAt[kind] = c.at;
if (c.fromStore) {
_mediaId[kind] = c.id;
_mediaWas[kind] = null;
mediaDraft[kind] = 'durable';
_refreshMediaPill();
if (c.id && !(c.record && c.record.id === c.id)) nameSoon();
if (!c.id) setTimeout(() => ownKeyFor(kind), 3000);
return;
}
mediaDraft[kind] = 'none';
newBytesId(kind);
_mediaWas[kind] = (c.record && c.record.name === file.name) ? { id: c.record.id || null } : null;
storeMediaBytes(kind);
sweepSoon();
_refreshMediaPill();
scheduleAutosave();
}
function padPickRefused(kind, file) {
const c = _picked[kind];
if (!c || c.file !== file) {
_refusedFirst[kind] = file;
setTimeout(() => { if (_refusedFirst[kind] === file) _refusedFirst[kind] = null; }, 0);
return;
}
_picked[kind] = null;
if (c.fromStore) _none[kind] = 'bad';
const rec = c.record;
const attached = kind === 'photo' ? photoAttached() : !!(audioEl && audioEl._fileName);
if (rec && !attached) {
if (kind === 'photo') {
if (_inFlight.photo) { _inFlight.photo = null; _dropStaleReapply(); }
pendingPhotoMeta = rec;
} else {
pendingMusicMeta = rec;
}
if (typeof refreshPendingCards === 'function') refreshPendingCards();
if (_restoring[kind]) {   }
else if (!c.fromStore && !PAD_DRAFT_OFF) reAddMediaFromStore(kind, _MEDIA_INPUTS[kind], rec);
else _mediaAlarm();
}
_refreshMediaPill();
}
let _bytesAskedAt = -1e12, _bytesAsking = false;
function bytesStillThere() {
if (!padBytes || PAD_DRAFT_OFF || _bytesAsking || performance.now() - _bytesAskedAt < 30000) return;
const asks = [];
['photo', 'music'].forEach((kind) => {
const id = _mediaId[kind];
if (!id || !_mediaFile[kind] || mediaDraft[kind] !== 'durable') return;
asks.push(padBytes.has('pad:' + kind, id).then((there) => {
if (there || _mediaId[kind] !== id || mediaDraft[kind] !== 'durable') return;
mediaDraft[kind] = 'none';
storeMediaBytes(kind);
}));
});
asks.push(...padWrap.there());
if (!asks.length) return;
_bytesAsking = true;
Promise.all(asks).then(() => { _bytesAskedAt = performance.now(); }, () => {   })
.then(() => { _bytesAsking = false; });
}
function storeMediaBytes(kind) {
const file = _mediaFile[kind];
if (!file || PAD_DRAFT_OFF) return;
if (!window.SkriblDraftStore || !padBytes) { mediaDraft[kind] = 'failed'; return; }
if (mediaDraft[kind] === 'saving') return;
if (!_mediaId[kind]) newBytesId(kind);
const seq = ++_mediaSeq[kind];
const current = () => seq === _mediaSeq[kind];
mediaDraft[kind] = 'saving';
let settled = false;
const deadline = setTimeout(() => {
if (settled || !current()) return;
settled = true;
mediaDraft[kind] = 'failed';
_refreshMediaPill();
console.error('[skribl] ' + kind + ' bytes: store write did not settle in ' + MEDIA_STORE_TIMEOUT_MS + 'ms');
}, MEDIA_STORE_TIMEOUT_MS);
SkriblDraftStore.put(bytesKey(kind), {
blob: file, name: file.name, type: file.type, savedAt: Date.now()
}).then(() => {
if (settled || !current()) return;
settled = true; clearTimeout(deadline); mediaDraft[kind] = 'durable'; _refreshMediaPill();
if (_mediaWas[kind]) {
_mediaWas[kind] = null;
if (kind === 'music' && typeof pendingMusicMeta !== 'undefined' && pendingMusicMeta && pendingMusicMeta.name === file.name) {
pendingMusicMeta = Object.assign({}, pendingMusicMeta, { id: _mediaId.music });
}
nameSoon();
sweepSoon();
}
})
.catch((e) => { if (settled || !current()) return; settled = true; clearTimeout(deadline); mediaDraft[kind] = 'failed'; _refreshMediaPill();
console.error('[skribl] ' + kind + ' bytes: store write failed: ' + _errName(e)); });
}
function paperStand(cfg) {
let w = null;
const W = () => window.SkriblWrapPaper, now = () => (W() && W().keep({ media: false })) || null, no = () => {};
const owed = () => !!(w && w.paper && w.paper.left && now() === w.paper);
return { owed, store: no, seek: no, seeking: () => null, there: () => [], forget: () => { if (!owed()) w = null; },
state: () => !owed() && W() && W().heavy && W().heavy() ? 'failed' : 'none', ids: () => (w ? [w.id || w.to] : []).filter(Boolean),
say: () => { const p = now(); return p && Object.assign({ paper: p }, owed() && (w.id ? { id: w.id } : w.to ? { to: w.to } : null)); },
bring: (x) => { w = x && x.paper ? x : null; if (W()) W().restore(w && w.paper); if (owed()) setTimeout(() => cfg.missed(false)); } };
}
const padWrap = (window.SkriblWrapBytes ? window.SkriblWrapBytes.keeper : paperStand)({
base: 'pad:wrap',
bytes: () => PAD_DRAFT_OFF ? null : padBytes,
changed: () => _refreshMediaPill(),
name: () => nameSoon(),
sweep: () => sweepSoon(),
note: () => noteBytes(),
asked: () => { _missed.wrap = _none.wrap = false; owing(); },
back: () => { _missed.wrap = false; },
missed: (none) => { _none.wrap = none; owing('wrap', none); }
});
function wrapOwed() { return padWrap.owed(); }
function wrapKept() {
const at = wrapPoints(), p = padWrap.say();
return at || p ? { ...(at ? { at: at } : {}), ...(p || {}) } : undefined;
}
function storeWrapBytes() { if (!document.body.classList.contains('player-mode')) padWrap.store(); }
function bringWrapBack(w) {
wrapAt = (w && w.at) | 0; wrapAt = wrapPoints();
padWrap.bring(w);
}
function photoAttached() { return !!(photoBgImg && photoBgImg._fileName && photoBgImg.getAttribute('src')); }
function photoOff() {
photoEnabled = false;
if (typeof syncLayerToggle === 'function') syncLayerToggle(document.getElementById('photoToggle'), false);
if (photoBgImg) photoBgImg.style.display = 'none';
if (typeof updateRepositionUI === 'function') updateRepositionUI();
if (typeof padPhotoRow === 'function') padPhotoRow();
}
function padAdoptLoadedMedia(data) {
if (PAD_DRAFT_OFF || document.body.classList.contains('player-mode')) return;
pendingPhotoMeta = null; pendingMusicMeta = null;
_missed.photo = _missed.music = _none.photo = _none.music = false;
if (window.askAfresh) askAfresh();
_inFlight.photo = null;
_dropStaleReapply();
if (typeof photoSelectionSeq !== 'undefined') photoSelectionSeq++;
if (typeof musicSelectionSeq !== 'undefined') musicSelectionSeq++;
const src = { photo: data && data.photo, music: data && data.music };
const fallback = { photo: 'Photo from draft', music: 'Music from draft' };
['photo', 'music'].forEach((kind) => {
_mediaSeq[kind]++;
_restoring[kind] = false;
mediaDraft[kind] = 'none';
_mediaFile[kind] = null;
_picked[kind] = null;
const m = src[kind];
if (!(m && m.data)) {
letBytesGo(kind);
return;
}
newBytesId(kind);
mediaDraft[kind] = 'saving';
const name = m.name || fallback[kind];
const mine = _mediaSeq[kind];
fetch(m.data).then((r) => r.blob()).then((blob) => {
if (mine !== _mediaSeq[kind]) return;
_mediaFile[kind] = new File([blob], name, { type: blob.type || '' });
_mediaAt[kind] = Date.now();
mediaDraft[kind] = 'none';
storeMediaBytes(kind);
}).catch((e) => {
console.error('[skribl] ' + kind + ' bytes: could not read the opened draft\'s file: ' + _errName(e));
if (mine === _mediaSeq[kind]) { mediaDraft[kind] = 'failed'; _refreshMediaPill(); }
});
});
if (typeof refreshPendingCards === 'function') refreshPendingCards();
}
if (typeof resetAll === 'function') {
const _resetAll = resetAll;
resetAll = function () {
bloob.laid(null);
const r = _resetAll.apply(this, arguments);
try { padAdoptLoadedMedia({}); } catch (e) { console.error('[skribl] ' + _errName(e)); }
if (window.SkriblWrapPaper) window.SkriblWrapPaper.none(); else padWrap.forget();
return r;
};
}
if (typeof loadSkribl === 'function') {
const _loadSkribl = loadSkribl;
loadSkribl = function (data) {
if (recording && data && (data.version != null || data.schemaVersion != null || data.frames)) endRecordingTake();
const before = skriblLoadSeq, D = window.SkriblSavedDrafts;
if (D) D.park();
const r = _loadSkribl.apply(this, arguments);
if (skriblLoadSeq !== before) {
if (padSlot) padSlot.leave();
if (!PAD_DRAFT_OFF) draftRev++;
if (window.SkriblKeep) window.SkriblKeep.changed();
try {
const media = window.SkriblPayload.currentFrameMedia(data);
padAdoptLoadedMedia(media);
if (media.photo && media.photo.data && media.photo.enabled === false
&& !document.body.classList.contains('player-mode')) photoOff();
} catch (e) { console.error('[skribl] ' + _errName(e)); }
if (D) D.forget(true);
if (window.SkriblWrapPaper) window.SkriblWrapPaper.restore(data && data.wrap && data.wrap.paper);
padWrap.forget();
bloob.laid(data && data.bloob, true);
}
return r;
};
}
bindEl('draftInput', 'change', (e) => {
const file = e.target.files[0];
if (!file) return;
const reader = new FileReader();
const unreadable = () => showToast('Couldn\'t read that draft file', menuBtn);
reader.onload = () => {
let data;
try { data = JSON.parse(reader.result); } catch (err) { unreadable(); return; }
const kind = window.SkriblSavedDrafts && window.SkriblSavedDrafts.fileKind ? window.SkriblSavedDrafts.fileKind(data) : null;
if (kind === 'flip') return showToast((window.SKRIBL_WORDS || {}).any === 'drawing' ? 'That\u2019s a flip — open it in Flip' : 'That\'s a Flip Skribl — open it in Flip', menuBtn);
if (kind !== 'pad' && kind !== 'either') return showToast('That file isn\'t a valid draft', menuBtn);
setTimeout(() => {
let was = null;
try { if (hasContent || strokes.length || _mediaPresent() || bloob.kept()) was = serializeSkribl({ draft: true }); } catch (err) { was = null; }
let opened = false;
try { loadSkribl(data, 'Opened your file'); opened = true; }
catch (err) {
try { if (was) loadSkribl(was, false); } catch (err2) { console.error('[skribl] ' + _errName(err2)); }
unreadable();
}
if (opened && padSheet()) padSheet().forget();
}, 0);
};
reader.readAsText(file);
e.target.value = '';
});
function _errName(e) { return e ? ((e.name || 'Error') + (e.message ? ': ' + e.message : '')) : 'unknown'; }
window.skriblMediaStoreState = () => 'photo ' + mediaDraft.photo + ', music ' + mediaDraft.music + ', paper ' + padWrap.state();
const WRITER_ID = Math.random().toString(36).slice(2) + Date.now().toString(36);
const PAGE_LOADED_AT = new Date().toISOString();
let sessionOwnedDraft = false;
function mediaDurabilityOk() {
return mediaDraft.photo !== 'failed' && mediaDraft.music !== 'failed' &&
mediaDraft.photo !== 'saving' && mediaDraft.music !== 'saving' &&
padWrap.state() !== 'failed' && padWrap.state() !== 'saving';
}
function draftIsDurable() { return durableRev === draftRev && mediaDurabilityOk(); }
let autosaveTimer = null;
function padSheet() { return window.SkriblPostSheet && window.SkriblPostSheet.current; }
function wordsBack(d) {
if (padSheet()) padSheet().typed(d.post);
if (d.text && window.SkriblText && !window.SkriblText.words()) window.SkriblText.restore(d.text);
}
function wordsWaiting() {
return !!(window.SkriblText && window.SkriblText.words && window.SkriblText.words());
}
const bloob = ((ed, b = null) => Object.assign({ goes: false, kept: () => b, laid: (x) => { b = x || null; }, typed: (x) => { b = x; ed.save(); }, real: (x) => x || null,
said: () => (b ? { bloob: b } : {}), always: (d) => d, small: () => null, rests() {}, side() {}, again() {}, ready: () => Promise.resolve(), into: (p) => p,
stays() { return !!this.kept(); } }, window.SkriblBloobKeep && window.SkriblBloobKeep(ed)))({
save: () => scheduleAutosave(),
soon: () => { if (durableRev !== draftRev) autosaveWhenLifted(); },
blank: () => !hasContent && !strokes.length && !_mediaPresent(),
busy: () => recording,
say: (words) => showToast(words, null)
});
function serializeAutosave() {
let baseSnapshot = null;
try {
if (hasContent && strokes.length === 0) {
baseSnapshot = drawingPixels().toDataURL();
} else if (preRecordSnapshot && strokes.length) {
baseSnapshot = preRecordSnapshot;
}
} catch (e) {
baseSnapshot = null;
}
const W = window.SkriblPointWrite, P = window.SkriblPointPack;
const written = (list) => (W ? list.map(W.point) : list.slice());
const redoTop = (redoStack.length && redoStack[0] && redoStack[0].strokes) ? redoStack[0] : null;
const deepest = (redoTop && (redoTop.recolors || []).length === recolors.length) ? redoTop : null;
let pk = null, rpk = null;
if (P && strokes.length + (deepest ? deepest.strokes.length : 0) >= P.FROM) {
pk = P.pack(strokes, strokeGroups);
rpk = (pk && deepest) ? P.pack(deepest.strokes, deepest.strokeGroups || []) : null;
if (deepest && !rpk) pk = null;
}
const rec = {
version: 1,
writerId: WRITER_ID,
savedAt: new Date().toISOString(),
baseSnapshot: baseSnapshot
};
if (recolors.length) rec.recolors = recolors.slice();
if (liveTakes().length) rec.takes = liveTakes();
if (pk) {
rec.packed = pk;
rec.redoPacked = rpk;
} else {
rec.strokes = written(strokes);
rec.strokeGroups = strokeGroups.slice();
rec.redoStrokes = deepest ? written(deepest.strokes) : null;
rec.redoStrokeGroups = deepest ? (deepest.strokeGroups || []).slice() : null;
}
return Object.assign(rec, {
canvasSize: (() => {
const lg = getCanvasLogicalSize();
return { cssWidth: Math.round(lg.width), cssHeight: Math.round(lg.height) };
})(),
background: savedBackground(),
photoMeta: photoAttached()
? { name: photoBgImg._fileName, ...(idNamed('photo') ? { id: idNamed('photo') } : {}),
fit: photoFit, opacity: photoOpacityVal_, blur: photoBlur_, offset: { x: photoOffsetX, y: photoOffsetY }, zoom: photoZoom,
...(photoBgImg.style.display === 'none' ? { enabled: false } : {}) }
: (typeof pendingPhotoMeta !== 'undefined' ? (pendingPhotoMeta || _inFlight.photo || (_picked.photo && _picked.photo.record) || null) : null),
musicMeta: currentMusicMeta(),
title: ((document.getElementById('skriblName') || {}).value || '').trim() || undefined,
pauseMode: pauseMode,
playSpeed: authorSpeed || undefined,
playLoop: authorLoop || undefined,
wrap: wrapKept(),
post: (padSheet() && padSheet().words()) || undefined,
text: (window.SkriblText && window.SkriblText.words()) || undefined,
...bloob.said(true)
});
}
function unpackDraft(d) {
if (!d || !d.packed) return d;
const P = window.SkriblPointPack;
if (!P) throw new Error('a packed drawing, and lib/pointpack.js is not loaded');
const a = P.unpack(d.packed);
const r = d.redoPacked ? P.unpack(d.redoPacked) : null;
d.strokes = a.points; d.strokeGroups = a.groups;
d.redoStrokes = r ? r.points : null; d.redoStrokeGroups = r ? r.groups : null;
delete d.packed; delete d.redoPacked;
return d;
}
function currentMusicMeta() {
const prev = (typeof pendingMusicMeta !== 'undefined') ? pendingMusicMeta : null;
if (!(audioEl && audioEl._fileName)) return prev;
const decoded = Number.isFinite(audioDuration) && audioDuration > 0 && trimEnd > trimStart;
if (!decoded) {
if (prev && prev.name === audioEl._fileName) return prev;
return { name: audioEl._fileName, ...(idNamed('music') ? { id: idNamed('music') } : {}),
trimStart: null, trimEnd: null, crossfadeMs: loopCrossfadeMs, enabled: musicEnabled, tempo: musicTempo, cut: loopCutOnSilence, ...padFollowKept() };
}
return { name: audioEl._fileName, ...(idNamed('music') ? { id: idNamed('music') } : {}),
trimStart: trimStart, trimEnd: trimEnd, crossfadeMs: loopCrossfadeMs, enabled: musicEnabled, tempo: musicTempo, cut: loopCutOnSilence, ...padFollowKept() };
}
const _restoring = { photo: false, music: false };
const _restoreGen = { photo: -1, music: -1 };
const _DECODE_MS = 15000;
const _mediaAt = { photo: 0, music: 0 };
const _inFlight = { photo: null, onLoad: null, arming: null };
function _dropStaleReapply() {
if (_inFlight.onLoad && typeof photoBgImg !== 'undefined' && photoBgImg) {
photoBgImg.removeEventListener('load', _inFlight.onLoad);
}
_inFlight.onLoad = null;
}
function _mediaAlarm() {
if (_pendingMediaLost() || wrapLost()) showAutosaveStatus('saved-no-media');
else _refreshMediaPill();
}
function _inHand(kind, meta) {
const c = _picked[kind], f = c ? c.file : _mediaFile[kind], at = c ? c.at : _mediaAt[kind];
return !!(f && meta && f.name === meta.name && Date.now() - at < _DECODE_MS);
}
function _pendingMusicLost() {
if (_restoring.music && !_missed.music) return false;
if (typeof pendingMusicMeta !== 'undefined' && _inHand('music', pendingMusicMeta)) return false;
return !!(typeof pendingMusicMeta !== 'undefined' && pendingMusicMeta && !(audioEl && audioEl._fileName));
}
function _pendingPhotoLost() {
if (_restoring.photo && !_missed.photo) return false;
if (typeof pendingPhotoMeta !== 'undefined' && _inHand('photo', pendingPhotoMeta)) return false;
return !!(typeof pendingPhotoMeta !== 'undefined' && pendingPhotoMeta && !photoAttached());
}
function _pendingMediaLost() { return _pendingMusicLost() || _pendingPhotoLost(); }
function _mediaPresent() {
return !!(photoAttached()
|| (audioEl && audioEl._fileName)
|| (typeof pendingPhotoMeta !== 'undefined' && pendingPhotoMeta)
|| (typeof pendingMusicMeta !== 'undefined' && pendingMusicMeta)
|| _inFlight.photo || _restoring.photo || _restoring.music
|| (_picked.photo && _picked.photo.record) || (_picked.music && _picked.music.record));
}
if (window.SkriblAutosavePill) window.SkriblAutosavePill.configure({
pending: _pendingMediaLost,
open: () => {
if (window.askStoreAgain) askStoreAgain(true);
if (typeof refreshPendingCards === 'function') refreshPendingCards();
if (typeof _padDrawerCtl !== 'undefined' && _padDrawerCtl) _padDrawerCtl.open(_pendingMusicLost() ? 'music' : 'photo');
},
dismiss: () => {
if (_pendingMusicLost()) pendingMusicMeta = null;
if (_pendingPhotoLost()) pendingPhotoMeta = null;
if (typeof refreshPendingCards === 'function') refreshPendingCards();
scheduleAutosave();
}
});
function showAutosaveStatus(state) {
if (window.SkriblAutosavePill) window.SkriblAutosavePill.show(state);
if (state !== 'saving') noteLength(/^saved/.test(state));
}
var _lengthNote = (window.SkriblPointBudget && SkriblPointBudget.note) ? SkriblPointBudget.note() : null;
function noteLength(saved) {
if (!_lengthNote) return;
const B = SkriblPointBudget, share = B.padShare(strokes.length, strokeGroups.length);
const lv = _lengthNote.tell(share);
if (!lv) return;
const ms = window.SkriblReplayLine ? SkriblReplayLine.drawnMs(strokes) : 0;
showToast(B.noteWords(lv, share, ms / 60000, 'minute', saved), null);
}
function writeAutosave() {
if (window.SkriblKeep) { window.SkriblKeep.save(); return; }
if (document.body.classList.contains('player-mode') || PAD_DRAFT_OFF) return;
if (padSlot && padSlot.frozen()) { durableRev = draftRev; return; }
noteBytes();
if (!hasContent && strokes.length === 0 && redoStack.length === 0 && !_mediaPresent() && !wordsWaiting() && !bloob.kept()) {
try {
if (!sessionOwnedDraft) { durableRev = draftRev; return; }
const raw = localStorage.getItem(AUTOSAVE_KEY);
if (raw) {
const rec = JSON.parse(raw);
if (rec && rec.writerId && rec.writerId !== WRITER_ID &&
rec.savedAt && rec.savedAt > PAGE_LOADED_AT) {
durableRev = draftRev;
return;
}
}
slotRemove(); durableRev = draftRev;
} catch (e) {}
return;
}
const rev = draftRev;
try {
const payload = JSON.stringify(serializeAutosave());
try {
slotWrite(payload);
} catch (quotaErr) {
if (!window.SkriblPosted || !window.SkriblPosted.reclaim) throw quotaErr;
const freed = window.SkriblPosted.reclaim(payload.length);
if (!freed) throw quotaErr;
console.warn('[skribl] storage was full — reclaimed',
Math.round(freed / 1024) + 'KB from saved Skribls to autosave this drawing');
slotWrite(payload);
}
durableRev = rev;
sessionOwnedDraft = true;
storeWrapBytes();
bytesStillThere();
if (window.askStoreAgain) askStoreAgain();
Object.keys(mediaDraft).forEach((kind) => { if (mediaDraft[kind] === 'failed' && _mediaFile[kind]) storeMediaBytes(kind); });
const hasPhoto = !!(photoAttached()
|| (typeof pendingPhotoMeta !== 'undefined' && pendingPhotoMeta)
|| _inFlight.photo);
const hasMusic = !!((audioEl && audioEl._fileName)
|| (typeof pendingMusicMeta !== 'undefined' && pendingMusicMeta));
showAutosaveStatus(((hasPhoto || hasMusic || padWrap.state() !== 'none' || mediaDraft.photo === 'saving' || mediaDraft.music === 'saving') && !mediaDurabilityOk()) || _pendingMediaLost() || wrapLost()
? 'saved-no-media' : 'saved');
} catch (e) {
const quota = e && (e.name === 'QuotaExceededError'
|| e.name === 'NS_ERROR_DOM_QUOTA_REACHED'
|| e.code === 22 || e.code === 1014);
try {
let used = 0, biggest = null, biggestLen = 0;
for (const k of Object.keys(localStorage)) {
const len = (localStorage.getItem(k) || '').length;
used += len;
if (len > biggestLen) { biggestLen = len; biggest = k; }
}
console.warn('[skribl] autosave failed:', e && e.name, e && e.message,
'| localStorage', Math.round(used / 1024) + 'KB in',
Object.keys(localStorage).length, 'keys | largest:',
biggest, Math.round(biggestLen / 1024) + 'KB');
} catch (_) { console.warn('[skribl] autosave failed:', e && e.name, e && e.message); }
showAutosaveStatus(quota ? 'full' : 'failed');
}
}
function flushPadDraft() {
clearTimeout(autosaveTimer);
if (window.SkriblKeep) return window.SkriblKeep.flush();
if (draftRev === durableRev && padSlot && padSlot.wouldMove()) { padSlot.aside(); return draftIsDurable(); }
try { writeAutosave(); } catch (e) {}
return draftIsDurable();
}
function scheduleAutosave() {
draftRev++;
if (window.SkriblKeep) window.SkriblKeep.changed();
storeWrapBytes();
clearTimeout(autosaveTimer);
autosaveTimer = setTimeout(autosaveWhenLifted, 1200);
}
function autosaveWhenLifted() {
if (drawing) { autosaveTimer = setTimeout(autosaveWhenLifted, 250); return; }
writeAutosave();
}
function clearAutosave() {
clearTimeout(autosaveTimer);
if (bloob.stays() && !PAD_DRAFT_OFF && !window.SkriblKeep) { writeAutosave(); return; }
if (window.SkriblKeep) { window.SkriblKeep.changed(); window.SkriblKeep.save(); }
if (PAD_DRAFT_OFF) durableRev = draftRev;
else try { slotRemove(); durableRev = draftRev; } catch (e) {}
if (!PAD_DRAFT_OFF) sweepSoon();
if (_mediaPresent()) return;
if (!PAD_DRAFT_OFF) { letBytesGo('photo'); letBytesGo('music'); }
mediaDraft.photo = 'none'; mediaDraft.music = 'none';
_mediaFile.photo = null; _mediaFile.music = null;
_mediaSeq.photo++; _mediaSeq.music++;
}
function readAutosave() {
try {
const raw = localStorage.getItem(AUTOSAVE_KEY);
if (!raw) return null;
const data = unpackDraft(JSON.parse(raw));
const hasDrawing = (data.strokes && data.strokes.length) || data.baseSnapshot;
const hasMedia = (data.photoMeta && data.photoMeta.name) || (data.musicMeta && data.musicMeta.name);
const hasWords = typeof data.text === 'string' && !!data.text;
const hasUndone = Array.isArray(data.redoStrokes) && data.redoStrokes.length > 0;
return (hasDrawing || hasMedia || hasWords || hasUndone || bloob.real(data.bloob)) ? data : null;
} catch (e) {
console.error('[skribl] the saved drawing could not be read:', e);
return null;
}
}
function padUndoAfterLoad() {
if (!strokeGroups.length) return;
rebuildHistoryForRestore(strokes.slice(), strokeGroups.slice(), strokeGroups.length, !!preRecordSnapshot);
blankUnder();
}
window.padUndoAfterLoad = padUndoAfterLoad;
function rebuildHistoryForRestore(maxStrokes, maxGroups, appliedCount, baseHasContent) {
undoStack = [];
redoStack = [];
const total = maxGroups.length;
appliedCount = Math.max(0, Math.min(appliedCount, total));
const starts = [];
let acc = 0;
for (let k = 0; k <= total; k++) { starts.push(acc); if (k < total) acc += maxGroups[k]; }
const renderPrefix = (k) => clearAndRestore(() => {
const at = starts[Math.max(0, k - 30)], deepest = undoStack[0], seq = restoreSeq;
const all = maxStrokes.slice(0, starts[k]);
if (at < PAD_KEEP_MIN_POINTS || at >= starts[k] || !deepest || deepest.strokes.length !== at
|| _padOverBudget(maxStrokes.slice(0, at)) !== _padOverBudget(all)) {
padPaint(all);
return;
}
padPaint(maxStrokes.slice(0, at), () => {
if (seq !== restoreSeq) return;
padFloorAt(deepest);
padPaintAbove(maxStrokes.slice(at, starts[k]), all);
});
});
const rc = recolors.slice();
const stateAt = (k) => ({
image: null,
base: preRecordSnapshot,
strokes: maxStrokes.slice(0, starts[k]),
strokeGroups: maxGroups.slice(0, k),
recolors: rc.filter(r => r && r.g < k && r.n <= starts[k]),
hasContent: (k === 0) ? baseHasContent : true
});
const build = () => {
try {
const undoFirst = Math.max(0, appliedCount - 30);
for (let k = undoFirst; k < appliedCount; k++) undoStack.push(stateAt(k));
for (let k = total; k > appliedCount; k--) redoStack.push(stateAt(k));
} catch (e) {
undoStack = [];
redoStack = [];
}
renderPrefix(appliedCount);
undoBtn.disabled = undoStack.length === 0;
redoBtn.disabled = redoStack.length === 0;
};
clearAndRestore(build);
}
function markBgSwatch(hex) {
const want = String(hex || '').toLowerCase();
let matched = false;
document.querySelectorAll('.bg-swatch').forEach(b => {
if (b.id === 'customBgBtn') return;
const on = !!b.dataset.bg && b.dataset.bg.toLowerCase() === want;
b.classList.toggle('active', on);
if (on) matched = true;
});
const custom = document.getElementById('customBgBtn');
if (!custom) return;
custom.classList.toggle('active', !matched);
if (!matched && /^#[0-9a-f]{6}$/.test(want)) {
custom.style.setProperty('--custom-color', want);
custom.classList.add('has-color');
const inp = document.getElementById('customBgInput');
if (inp) inp.value = want;
}
}
window._skriblGrainRow = window.SkriblGrainRow ? SkriblGrainRow.attach({
ground: () => bgColor,
pick: (id) => { bgGrain = id; layGrain(); penPaperRepaint(); scheduleAutosave(); }
}) : null;
function penPaperRepaint() {
if (playing || unrecordedInk || !strokes.some(p => p.pen)) return;
clearAndRestore(() => padPaint(strokes));
}
function setCanvasGrain(id) {
bgGrain = String(id || '');
if (window._skriblGrainRow) _skriblGrainRow.show(bgGrain);
layGrain();
}
function savedBackground() { return bgGrain ? { color: bgColor, grain: bgGrain } : { color: bgColor }; }
function grainInto(c, which, w, h) {
if (!bgGrain || !window.SkriblGrain || !c) return;
const lg = getCanvasLogicalSize();
c.save();
c.scale(w / lg.width, h / lg.height);
SkriblGrain.draw(c, bgGrain, which, lg.width, lg.height, bgColor);
c.restore();
}
function setCanvasGround(hex) {
bgColor = hex;
canvasWrap.style.backgroundColor = hex;
markBgSwatch(hex);
markGround();
}
function holdStrokes(pts) {
let mx = 0, my = 0;
for (let i = 0; i < pts.length; i++) {
if (pts[i].x > mx) mx = pts[i].x;
if (pts[i].y > my) my = pts[i].y;
}
if (mx <= authoredW && my <= authoredH) return;
let fit = null;
for (const t of (window.SkriblCanvasSizes ? window.SkriblCanvasSizes.SIZES : [])) {
if (t.w >= mx && t.h >= my && (!fit || t.w + t.h < fit.w + fit.h)) fit = t;
}
if (!fit) return;
establishEditorCanvas(fit.w, fit.h);
layoutEditorCanvas();
if (typeof window.syncCanvasSeg === 'function') window.syncCanvasSeg();
}
const PAD_SLICE_FROM = 20000;
function padPaint(strokeArr, then) {
if (strokeArr.length < PAD_SLICE_FROM || document.body.classList.contains('player-mode')) {
paintStrokesStatic(strokeArr);
if (then) then();
return;
}
const rest = () => finish();
const done = () => {
removeEventListener('pointerdown', rest, true);
removeEventListener('keydown', rest, true);
if (then) then();
};
addEventListener('pointerdown', rest, true);
addEventListener('keydown', rest, true);
const finish = paintStrokesStatic(strokeArr, done);
}
function growBeforePaint() {
if (grownTo(_growWant)) return;
clearTimeout(_growTimer);
_growTimer = 0;
_grownOnce = true;
canvasGrowth = _growWant;
establishEditorCanvas(authoredW, authoredH);
layoutEditorCanvas();
}
function blankPixels(src) {
const c = document.createElement('canvas');
c.width = Math.max(1, src.naturalWidth || src.width);
c.height = Math.max(1, src.naturalHeight || src.height);
const x = c.getContext('2d');
x.drawImage(src, 0, 0);
let d;
try { d = x.getImageData(0, 0, c.width, c.height).data; } catch (e) { return false; }
for (let i = 3; i < d.length; i += 4) if (d[i]) return false;
return true;
}
function forgetBlankBase(src) {
const img = new Image();
img.onload = () => {
if (strokes.length || recording || drawing || !hasContent) return;
if (!blankPixels(img) || !blankPixels(drawingPixels())) return;
hasContent = false;
unrecordedInk = false;
preRecordSnapshot = null;
updateEmptyHint();
updateClearVisibility();
};
img.src = src;
}
function blankUnder() {
const src = preRecordSnapshot;
if (!src) return;
const img = new Image();
img.onload = () => {
if (!blankPixels(img)) return;
undoStack.concat(redoStack).forEach((st) => { if (st.base === src && !st.strokes.length) st.hasContent = false; });
if (preRecordSnapshot === src && !strokes.length) forgetBlankBase(src);
};
img.src = src;
}
function cleanTakes(list) {
if (!Array.isArray(list)) return [];
const out = [];
for (const k of list.slice(0, 2000)) {
if (!k || typeof k !== 'object') continue;
const at = Math.round(+k.at), from = Math.round(+k.from);
if (!(at > 0) || !(from >= 0)) continue;
if (out.length && from < out[out.length - 1].from) continue;
if (out.length && from === out[out.length - 1].from) out.pop();
out.push({ at, from });
}
return out;
}
function liveTakes() { return cleanTakes(takes).filter(k => k.from < strokes.length); }
function sittingStarts() {
const k = liveTakes();
const out = k.length && k[0].from > 0 ? [k[0].from] : [];
for (let i = 1; i < k.length; i++) {
let last = 0;
for (let j = k[i - 1].from; j < k[i].from; j++) last = Math.max(last, +strokes[j].t || 0);
if (k[i].at - (k[i - 1].at + last) > 30 * 60 * 1000) out.push(k[i].from);
}
return out;
}
function restoreAutosave(data) {
clearCanvas();
if (data.title && window.SkriblName) window.SkriblName.set(data.title);
if (data.pauseMode) { setPauseMode(data.pauseMode); if (window._skriblSyncPauseSeg) window._skriblSyncPauseSeg(); }
if (data.playSpeed) authorSpeed = data.playSpeed;
authorLoop = data.playLoop === true;
takes = cleanTakes(data.takes);
const size = data.canvasSize;
if (size && size.cssWidth > 0 && size.cssHeight > 0) {
establishEditorCanvas(size.cssWidth, size.cssHeight);
layoutEditorCanvas();
growBeforePaint();
if (typeof window.syncCanvasSeg === 'function') window.syncCanvasSeg();
}
if (data.background && data.background.color) {
bgColor = data.background.color;
canvasWrap.style.backgroundColor = bgColor;
markBgSwatch(bgColor);
}
bgGrain = grainOf(data.background);
if (window._skriblGrainRow) _skriblGrainRow.show(bgGrain);
markGround();
strokes = (data.strokes || []).slice();
strokeGroups = (data.strokeGroups || []).slice();
recolors = Array.isArray(data.recolors) ? data.recolors.slice() : [];
if (!(size && size.cssWidth > 0 && size.cssHeight > 0)) {
const fit = window.SkriblChromeFit;
const first = fit && fit.padShape ? fit.padShape(canvasArea || canvasWrap.parentElement || canvasWrap, true) : null;
if (first && (first.w !== authoredW || first.h !== authoredH)) {
establishEditorCanvas(first.w, first.h);
layoutEditorCanvas();
if (typeof window.syncCanvasSeg === 'function') window.syncCanvasSeg();
}
holdStrokes(data.redoStrokes && data.redoStrokes.length ? data.redoStrokes : strokes);
}
const { width: cw, height: ch } = getCanvasLogicalSize();
const hasRedo = !!(data.redoStrokes && data.redoStrokes.length);
const maxStrokes = hasRedo ? data.redoStrokes.slice() : strokes.slice();
const maxGroups = (hasRedo && data.redoStrokeGroups) ? data.redoStrokeGroups.slice() : strokeGroups.slice();
const appliedCount = strokeGroups.length;
if (strokes.length || hasRedo) {
preRecordSnapshot = data.baseSnapshot || null;
unrecordedInk = false;
hasContent = strokes.length > 0 || !!preRecordSnapshot;
rebuildHistoryForRestore(maxStrokes, maxGroups, appliedCount, !!(data.photoMeta && data.photoMeta.name));
} else if (data.baseSnapshot) {
preRecordSnapshot = null;
unrecordedInk = true;
const baseImg = new Image();
baseImg.onload = () => { ctx.drawImage(baseImg, 0, 0, cw, ch); };
baseImg.src = data.baseSnapshot;
hasContent = true;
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
}
updateEmptyHint();
updateCanvasLockCue();
updateClearVisibility();
if (!strokes.length && data.baseSnapshot) forgetBlankBase(data.baseSnapshot);
pendingMusicMeta = (data.musicMeta && data.musicMeta.name) ? data.musicMeta : null;
pendingPhotoMeta = (data.photoMeta && data.photoMeta.name) ? data.photoMeta : null;
refreshPendingCards();
bringWrapBack(data.wrap);
wordsBack(data);
bloob.laid(data.bloob);
}
function keptAsSkribl(text, media) {
const d = unpackDraft(JSON.parse(text)), pm = d.photoMeta, mm = d.musicMeta;
const pts = d.strokes || [], groups = (d.strokeGroups || []).slice();
const open = pts.length - groups.reduce((n, g) => n + g, 0);
if (open > 0) groups.push(open);
return { d, pts, groups, payload: {
version: 2, schemaVersion: 2, playbackMode: 'replay', fps: null, title: d.title, canvasSize: d.canvasSize,
pauseMode: d.pauseMode, playSpeed: d.playSpeed || 'auto', playLoop: d.playLoop, takes: d.takes,
post: d.post,
bloob: d.bloob,
wrap: media.wrap ? Object.assign({}, d.wrap, { paper: window.SkriblWrapBytes.whole(d.wrap && d.wrap.paper, media.wrap) || JSON.parse(media.wrap), id: undefined }) : d.wrap,
frames: [{ strokes: pts, strokeGroups: groups, baseSnapshot: d.baseSnapshot, background: d.background, recolors: d.recolors,
photo: media.photo ? Object.assign({}, pm, { data: media.photo, id: undefined }) : null,
music: media.music ? Object.assign({}, mm, { data: media.music, id: undefined }) : null }]
} };
}
if (window.SkriblKeep) window.SkriblKeep.attach({
editor: 'pad',
empty: () => !hasContent && !strokes.length && !redoStack.length && !_mediaPresent() && !wordsWaiting() && !bloob.kept(),
busy: () => mediaBusy > 0,
first: () => {
const all = redoStack.length ? redoStack[0] : { strokes, strokeGroups }, lines = [];
for (const q of all.strokes) if (q.start && lines.push(q) > 23) break;
return { at: (liveTakes()[0] || {}).at, n: all.strokeGroups.length, lines, bloob: bloob.kept() };
},
shape: () => { const lg = getCanvasLogicalSize(); return Math.round(lg.width) + 'x' + Math.round(lg.height) + 'x1'; },
text: () => JSON.stringify(serializeAutosave()),
media: () => ({
photo: (photoAttached() && photoBgImg._draftData) || null,
music: (audioEl && audioEl._draftData) || null,
wrap: window.SkriblWrapPaper ? window.SkriblWrapPaper.whole() : null
}),
later: (text, media, at) => {
let k;
try { k = keptAsSkribl(text, media); } catch (e) { console.error('[skribl] a waiting drawing could not be read:', e); return false; }
return window.SkriblOtherTab.keepLater('pad', k.payload, at, k.d.text, (w) => showToast(w, null));
},
keepShown: () => padKeepShown(),
fresh: () => window.SkriblOtherTab.wordsAway(),
note: (words) => showToast(words, null),
lay: (text, media) => {
const { d, pts, groups, payload } = keptAsSkribl(text, media), pm = d.photoMeta, mm = d.musicMeta;
loadSkribl(payload, false);
const undone = d.redoStrokes && d.redoStrokes.length;
if (groups.length || undone) rebuildHistoryForRestore(undone ? d.redoStrokes : pts, undone ? d.redoStrokeGroups : groups, groups.length, !!preRecordSnapshot);
blankUnder();
if (pm && !media.photo) pendingPhotoMeta = pm;
if (mm && !media.music) pendingMusicMeta = mm;
refreshPendingCards();
wordsBack(d);
}
});
(function initAutosave() {
if ((typeof window !== 'undefined' && window.SKRIBL_MODE === 'player') ||
/^#skribl=/.test(location.hash || '')) return;
const saved = PAD_DRAFT_OFF ? null : readAutosave();
if (saved) {
restoreAutosave(saved);
if (_lengthNote) _lengthNote.prime(SkriblPointBudget.padShare(strokes.length, strokeGroups.length));
sessionOwnedDraft = true;
if (padSlot) padSlot.adopt();
reAddMediaFromStore('photo', 'photoInput', saved.photoMeta);
reAddMediaFromStore('music', 'musicInput', saved.musicMeta);
setTimeout(writeAutosave, 200);
bloob.again(saved.side);
}
else if (!PAD_DRAFT_OFF && !window.SkriblPointPack && /"packed":/.test(localStorage.getItem(AUTOSAVE_KEY) || ''))
showToast('Your last drawing is safe. It couldn\u2019t be opened just now.', null, { label: 'Try again', onClick: () => location.reload() });
else if (!PAD_DRAFT_OFF && shapeNote) shapeNote.note('pad', null);
sweepSoon();
document.documentElement.classList.add('skribl-fit');
const draftAsked = /[?&]draft=/.test(location.search);
const onlyUndone = !!saved && !hasContent && !strokes.length && !_mediaPresent() && !wordsWaiting() && !bloob.kept();
const shownNow = () => (hasContent || strokes.length || redoStack.length || wordsWaiting() || _mediaPresent() || bloob.kept()) ? serializeAutosave() : null;
if (padSlot) padSlot.watch(shownNow);
if (padSlot) padSlot.offer({
restored: !!saved && !draftAsked && !onlyUndone,
note: (words) => showToast(words, null),
current: () => { const d = shownNow(); return d && JSON.stringify(d); },
keep: () => padKeepShown(),
fresh: () => window.SkriblOtherTab.wordsAway(),
later: (text, at) => {
let k;
try { k = keptAsSkribl(text, {}); } catch (e) { console.error('[skribl] a waiting drawing could not be read:', e); return false; }
const STAYS = 'Couldn\u2019t keep it \u2014 it stays waiting', say = (w) => showToast(w, null);
const pm = k.d.photoMeta, mm = k.d.musicMeta, wr = k.d.wrap, wants = [];
if (pm && pm.name) wants.push(['photo', pm.id, pm.name]);
if (mm && mm.name) wants.push(['music', mm.id, mm.name]);
if (wr && wr.paper && wr.paper.left) wants.push(['wrap', wr.id, null]);
if (!wants.length) return window.SkriblOtherTab.keepLater('pad', k.payload, at, k.d.text, say);
if (!padBytes || wants.some((x) => !x[1])) { say(STAYS); return false; }
const asText = (blob) => new Promise((res, rej) => {
const r = new FileReader(); r.onload = () => res(r.result); r.onerror = () => rej(r.error || new Error('read')); r.readAsDataURL(blob);
});
return Promise.all(wants.map(([kind, id, name]) => SkriblDraftStore.get(padBytes.key('pad:' + kind, id)).then((rec) => {
if (kind === 'wrap') { if (!(rec && rec.json)) throw new Error('no paper'); return rec.json; }
if (!(rec && rec.blob) || rec.name !== name) throw new Error('no ' + kind);
return asText(new Blob([rec.blob], { type: rec.type || rec.blob.type || '' }));
}))).then((got) => {
const media = {};
wants.forEach((x, i) => { media[x[0]] = got[i]; });
const whole = keptAsSkribl(text, media);
return window.SkriblOtherTab.keepLater('pad', whole.payload, at, whole.d.text, say);
}, (e) => {
console.error('[skribl] a waiting drawing\u2019s own bytes could not be read: ' + _errName(e));
say(STAYS);
return false;
});
}
});
else if (saved && !draftAsked && !onlyUndone) showToast('Draft restored', null);
if (window.SkriblCanvasGround) {
if (!saved) setCanvasGround(window.SkriblCanvasGround.open());
window.SkriblCanvasGround.follow({
ground: () => bgColor,
blank: () => !hasContent && !strokes.length && (!photoBg || !!window.SKRIBL_FACE) && !pendingPhotoMeta
&& !(window.SkriblText && window.SkriblText.words && window.SkriblText.words()),
past: () => [...undoStack, ...redoStack, clearBackup],
set: setCanvasGround
});
const undoClear = document.getElementById('clearUndoBtn');
let cleared = null;
if (undoClear) {
undoClear.addEventListener('click', () => { cleared = clearBackup; }, true);
undoClear.addEventListener('click', () => window.SkriblCanvasGround.turned(null, cleared));
}
}
canvas.addEventListener('pointerup', scheduleAutosave);
bindEl('recordBtn', 'click', scheduleAutosave);
bindEl('undoBtn', 'click', scheduleAutosave);
bindEl('redoBtn', 'click', scheduleAutosave);
bindEl('bgGroup', 'click', scheduleAutosave);
customBgInput.addEventListener('input', scheduleAutosave);
bindEl('musicInput', 'change', scheduleAutosave);
bindEl('photoInput', 'change', scheduleAutosave);
bindEl('musicRemove', 'click', scheduleAutosave);
bindEl('photoRemove', 'click', scheduleAutosave);
bindEl('photoOpacity', 'input', scheduleAutosave);
bindEl('photoBlur', 'input', scheduleAutosave);
document.querySelectorAll('.photo-fit-btn').forEach(b => b.addEventListener('click', scheduleAutosave));
})();
const _MEDIA_INPUTS = { photo: 'photoInput', music: 'musicInput' };
const _MEDIA_REMOVES = { photo: 'photoRemove', music: 'musicRemove' };
const _fromStore = { photo: false, music: false };
const _storeId = { photo: null, music: null };
let _broughtBack = null;
function _refreshMediaPill() {
const el = document.getElementById('autosaveStatus');
const ok = mediaDurabilityOk() && !_pendingMediaLost() && !wrapLost();
if (!el || (el.hidden && !(ok && el.classList.contains('partial')))) return;
if (durableRev === draftRev) {
showAutosaveStatus(ok ? 'saved' : 'saved-no-media');
}
}
Object.keys(_MEDIA_INPUTS).forEach((kind) => {
const input = document.getElementById(_MEDIA_INPUTS[kind]);
if (input) input.addEventListener('change', (e) => {
const file = e.target.files && e.target.files[0];
if (!file) return;
if (_refusedFirst[kind] === file) { _refusedFirst[kind] = null; return; }
const c = { file: file, at: Date.now(), id: null, fromStore: false, record: null };
if (_fromStore[kind]) { _fromStore[kind] = false; c.fromStore = true; c.id = _storeId[kind]; }
if (kind === 'photo' && !photoAttached()) c.record = _inFlight.photo || (typeof pendingPhotoMeta !== 'undefined' ? pendingPhotoMeta : null) || null;
if (kind === 'music' && !(audioEl && audioEl._fileName)) c.record = (typeof pendingMusicMeta !== 'undefined' ? pendingMusicMeta : null) || null;
_picked[kind] = c;
setTimeout(_mediaAlarm, _DECODE_MS + 50);
}, true);
const rm = document.getElementById(_MEDIA_REMOVES[kind]);
if (rm) rm.addEventListener('click', () => {
mediaDraft[kind] = 'none';
_mediaFile[kind] = null;
_picked[kind] = null;
if (kind === 'photo') _inFlight.photo = null;
_mediaSeq[kind]++;
_mediaId[kind] = null;
_mediaWas[kind] = null;
flushPadDraft();
letBytesGo(kind);
});
});
function padMediaFile(kind) { return _mediaFile[kind]; }
function padMediaBack(kind, file, data, name) {
if (PAD_DRAFT_OFF) return;
const mine = ++_mediaSeq[kind];
const back = (f) => { _mediaFile[kind] = f; _mediaAt[kind] = Date.now(); mediaDraft[kind] = 'none'; newBytesId(kind); storeMediaBytes(kind); };
if (file) { back(file); return; }
if (!data) return;
fetch(data).then((r) => r.blob()).then((blob) => {
if (mine !== _mediaSeq[kind]) return;
back(new File([blob], name || 'Music from draft', { type: blob.type || '' }));
}).catch((e) => { console.error('[skribl] ' + kind + ' bytes: could not read the song put back: ' + _errName(e)); });
}
function reAddMediaFromStore(kind, inputId, meta) {
if (!meta || !meta.name) return;
const missed = (why, none) => {
_restoring[kind] = false;
console.error('[skribl] ' + kind + ' bytes: not restored from the store: ' + why);
owing(kind, none);
};
if (!window.SkriblDraftStore) { missed('no store', true); return; }
_restoring[kind] = true;
owing();
const gen = _mediaSeq[kind];
_restoreGen[kind] = gen;
const standDown = () => { if (_restoreGen[kind] === gen) _restoring[kind] = false; };
if (!padBytes) { missed('no keeper', true); return; }
padBytes.find('pad:' + kind, meta.id || null, meta.name).then((found) => {
if (gen !== _mediaSeq[kind]) { standDown(); return; }
const rec = found && found.rec;
if (!rec || !rec.blob) { missed('no record for ' + meta.name, true); return; }
if (rec.name !== meta.name) { missed('record is ' + rec.name + ', draft wants ' + meta.name, true); return; }
const input = document.getElementById(inputId);
if (!input) { missed('no input'); return; }
let file;
try { file = new File([rec.blob], rec.name, { type: rec.type || rec.blob.type || '' }); }
catch (e) { missed('File: ' + _errName(e)); return; }
const dt = new DataTransfer();
dt.items.add(file);
input.files = dt.files;
_fromStore[kind] = true;
_storeId[kind] = found.id || null;
_broughtBack = meta;
input.dispatchEvent(new Event('change', { bubbles: true }));
_fromStore[kind] = false;
_broughtBack = null;
_restoring[kind] = false;
}).catch((e) => { if (gen === _mediaSeq[kind]) missed(_errName(e)); else standDown(); });
}
if (typeof pendingMusicMeta !== 'undefined') {
const musicInputEl = document.getElementById('musicInput');
const photoInputEl = document.getElementById('photoInput');
if (photoInputEl) photoInputEl.addEventListener('change', () => {
if (!_picked.photo) return;
_dropStaleReapply();
if (_inFlight.photo) _inFlight.photo = null;
if (!pendingPhotoMeta) return;
const meta = pendingPhotoMeta;
const asLeft = _broughtBack === meta;
pendingPhotoMeta = null;
_inFlight.photo = meta;
const arming = _inFlight.arming = {};
setTimeout(() => {
if (_inFlight.photo !== meta || _inFlight.arming !== arming) return;
_inFlight.photo = null;
_dropStaleReapply();
if (photoAttached()) return;
pendingPhotoMeta = meta;
refreshPendingCards();
_mediaAlarm();
}, _DECODE_MS);
const pCard = document.getElementById('photoPending');
if (pCard) pCard.hidden = true;
photoUploadBtn.hidden = false;
refreshPendingCards();
const apply = () => {
if (!photoBgImg || photoBgImg.style.display === 'none') return;
if (_inFlight.photo === meta) _inFlight.photo = null;
if (meta.fit) {
photoFit = normalPhotoFit(meta.fit);
const fitMap = { cover: 'cover', contain: 'contain', stretch: 'fill' };
photoBgImg.style.objectFit = fitMap[photoFit] || 'cover';
markPhotoFit(photoFit);
}
if (meta.opacity != null) {
photoOpacityVal_ = meta.opacity;
photoBgImg.style.opacity = photoOpacityVal_;
const opEl = document.getElementById('photoOpacity');
opEl.value = Math.round(photoOpacityVal_ * 100);
_authoringCtl('photoOpacityVal').textContent = Math.round(photoOpacityVal_ * 100) + '%';
updateSliderFill(opEl);
}
if (meta.blur != null) {
photoBlur_ = meta.blur;
const blEl = document.getElementById('photoBlur');
blEl.value = photoBlur_;
_authoringCtl('photoBlurVal').textContent = photoBlur_ + 'px';
updateSliderFill(blEl);
}
if (meta.offset) {
photoOffsetX = meta.offset.x != null ? meta.offset.x : 0.5;
photoOffsetY = meta.offset.y != null ? meta.offset.y : 0.5;
}
photoZoom = clampPhotoZoom(meta.zoom);
setZoomSliderUI();
applyPhotoPosition();
applyPhotoFilter();
updateRepositionUI();
if (typeof padPhotoRow === 'function') padPhotoRow();
if (asLeft && meta.enabled === false) photoOff();
};
const onLoad = () => {
photoBgImg.removeEventListener('load', onLoad);
if (_inFlight.onLoad === onLoad) _inFlight.onLoad = null;
if (meta.name && photoBgImg._fileName !== meta.name) return;
apply();
};
if (photoBgImg && photoBgImg.complete && photoBgImg.naturalWidth > 0
&& photoBgImg.style.display !== 'none' && (!meta.name || photoBgImg._fileName === meta.name)) apply();
else if (photoBgImg) { photoBgImg.addEventListener('load', onLoad); _inFlight.onLoad = onLoad; }
});
const mBtn = document.getElementById('musicPendingBtn');
const mDismiss = document.getElementById('musicPendingDismiss');
if (mBtn) mBtn.addEventListener('click', () => musicInputEl.click());
if (mDismiss) mDismiss.addEventListener('click', () => {
pendingMusicMeta = null;
_authoringCtl('musicPending').hidden = true;
musicUploadBtn.hidden = false;
if (!audioEl) musicTabDot.hidden = true;
scheduleAutosave();
});
const pBtn = document.getElementById('photoPendingBtn');
const pDismiss = document.getElementById('photoPendingDismiss');
if (pBtn) pBtn.addEventListener('click', () => photoInputEl.click());
if (pDismiss) pDismiss.addEventListener('click', () => {
pendingPhotoMeta = null;
_authoringCtl('photoPending').hidden = true;
photoUploadBtn.hidden = false;
if (!photoAttached()) _authoringCtl('photoTabDot').hidden = true;
scheduleAutosave();
});
}
window.addEventListener('pagehide', () => { flushPadDraft(); });
document.addEventListener('visibilitychange', () => {
if (document.visibilityState === 'hidden') { flushPadDraft(); return; }
noteBytes();
bytesStillThere();
});
(function guardFlipNavigation() {
const flipBtn     = document.getElementById('flipBtn');
const leaveSheet  = document.getElementById('leaveSheet');
const leaveGo     = document.getElementById('leaveGo');
const leaveCancel = document.getElementById('leaveCancel');
if (!flipBtn || !leaveSheet || !leaveGo || !leaveCancel) return;
const atRisk = () => (PAD_DRAFT_OFF ? !!(hasContent || strokes.length) : true) && !flushPadDraft();
if (PAD_DRAFT_OFF) {
const t = document.getElementById('leaveSheetTitle'), bd = leaveSheet.querySelector('.leave-body');
if (t) t.textContent = 'Switch to Flip?';
if (bd) bd.textContent = 'Flip starts fresh. Anything you haven\u2019t added to your post yet will be lost.';
leaveGo.textContent = 'Switch';
}
const GUARD_WAIT_MS = 1500;
const writeInFlight = () => mediaDraft.photo === 'saving' || mediaDraft.music === 'saving';
let released = false, waiting = false;
const openSheet = () => {
leaveSheet.hidden = false;
const scrim = document.getElementById('leaveScrim');
if (scrim) scrim.hidden = false;
if (window.SkriblModal) window.SkriblModal.open(leaveSheet, flipBtn);
leaveCancel.focus();
};
const leave = () => { released = true; window.location.href = flipBtn.getAttribute('href'); };
flipBtn.addEventListener('click', (e) => {
if (released) return;
if (waiting) { e.preventDefault(); return; }
if (!atRisk()) return;
e.preventDefault();
if (typeof closeMenu === 'function') closeMenu(true);
if (writeInFlight() && !waiting) {
waiting = true;
const started = Date.now();
const poll = () => {
if (!writeInFlight() && draftIsDurable()) { waiting = false; leave(); return; }
if (!writeInFlight() || Date.now() - started > GUARD_WAIT_MS) { waiting = false; openSheet(); return; }
setTimeout(poll, 50);
};
poll();
return;
}
openSheet();
});
const close = () => { leaveSheet.hidden = true;
const scrim = document.getElementById('leaveScrim');
if (scrim) scrim.hidden = true;
if (window.SkriblModal) window.SkriblModal.close(leaveSheet); };
leaveCancel.addEventListener('click', close);
leaveGo.addEventListener('click', leave);
leaveSheet.addEventListener('keydown', (e) => {
if (e.key === 'Escape') { e.stopPropagation(); close(); }
});
})();
function captureCurrentFrame(draft) {
let baseSnapshot = null;
try {
if (hasContent && strokes.length === 0) baseSnapshot = drawingPixels().toDataURL();
else if (preRecordSnapshot && strokes.length) baseSnapshot = preRecordSnapshot;
} catch (e) { baseSnapshot = null; }
const music = audioEl && audioEl._objectUrl
? { data: audioEl._draftData || null, name: audioEl._fileName || null, trimStart: trimStart, trimEnd: trimEnd, crossfadeMs: loopCrossfadeMs, tempo: musicTempo, cut: loopCutOnSilence, ...padFollowKept() }
: null;
if (music && !musicEnabled) music.enabled = false;
const frame = {
strokes: strokes.slice(),
strokeGroups: strokeGroups.slice(),
baseSnapshot: baseSnapshot,
background: savedBackground(),
photo: photoBgImg && photoBgImg._draftData && (photoBgImg.style.display !== 'none' || (draft && photoAttached()))
? { data: photoBgImg._draftData, name: photoBgImg._fileName || null, fit: photoFit, opacity: photoOpacityVal_, blur: photoBlur_, offset: { x: photoOffsetX, y: photoOffsetY }, zoom: photoZoom,
...(photoBgImg.style.display === 'none' ? { enabled: false } : {}) }
: null,
music: music
};
if (recolors.length) frame.recolors = recolors.slice();
return frame;
}
function serializeSkribl(opts) {
const frame = captureCurrentFrame(!!(opts && opts.draft));
return {
version: 2,
schemaVersion: 2,
playbackMode: 'replay',
pauseMode: pauseMode,
playSpeed: authorSpeed || 'auto',
...(authorLoop ? { playLoop: true } : {}),
...((w) => (w.at || w.paper) ? { wrap: w } : {})({
...(wrapPoints() ? { at: wrapPoints() } : {}),
...(window.SkriblWrapPaper && window.SkriblWrapPaper.keep() ? { paper: window.SkriblWrapPaper.keep() } : {}) }),
...((k) => k.length ? { takes: k } : {})(liveTakes()),
...(opts && opts.draft ? bloob.said() : {}),
fps: null,
frames: (window.SkriblPointWrite ? SkriblPointWrite.frames([frame]) : [frame]),
draftId: 'draft_' + Date.now() + '_' + Math.random().toString(36).slice(2, 8),
userId: null,
createdAt: new Date().toISOString(),
updatedAt: new Date().toISOString(),
title: currentSkriblTitle(),
canvasSize: (() => {
const lg = getCanvasLogicalSize();
return { cssWidth: Math.round(lg.width), cssHeight: Math.round(lg.height), dpr: window.devicePixelRatio || 1 };
})()
};
}
function saveDraft() {
if (mediaBusy > 0) {
showToast('Preparing media — try again in a moment', menuBtn);
return;
}
const draft = serializeSkribl({ draft: true });
const blob = new Blob([JSON.stringify(draft)], { type: 'application/octet-stream' });
const url = URL.createObjectURL(blob);
const a = document.createElement('a');
a.href = url;
a.download = window.SkriblName ? window.SkriblName.filename(draft.title) : 'skribl.skribl';
document.body.appendChild(a);
a.click();
document.body.removeChild(a);
setTimeout(() => URL.revokeObjectURL(url), 1000);
showToast('Saved as a file', menuBtn);
}
