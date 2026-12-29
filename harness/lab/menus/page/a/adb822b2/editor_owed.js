
const _again = (window.SkriblOtherTab && SkriblOtherTab.again || (() => ({ now() {}, later() {}, afresh() {} })))({
may: () => !PAD_DRAFT_OFF && !!padBytes && !document.body.classList.contains('player-mode'),
moved: () => draftRev === durableRev && padSlot.wouldMove(),
down: () => drawing,
ask: askOwed
});
function askOwed(sure) {
const owed = (kind, meta, there) => !!(meta && meta.name && !there && !_restoring[kind] && !_picked[kind] && _none[kind] !== 'bad' && (sure || !_none[kind]));
if (owed('photo', pendingPhotoMeta, photoAttached())) reAddMediaFromStore('photo', _MEDIA_INPUTS.photo, pendingPhotoMeta);
if (owed('music', pendingMusicMeta, !!(audioEl && audioEl._fileName))) reAddMediaFromStore('music', _MEDIA_INPUTS.music, pendingMusicMeta);
if (wrapOwed() && !padWrap.seeking() && (sure || !_none.wrap)) padWrap.seek();
}
function askStoreAgain(sure) { _again.now(sure); }
function askAfresh() { _again.afresh(); }
function askLater() { _again.later(); }
function padOwed() {
const photo = pendingPhotoMeta || _inFlight.photo || null, music = (audioEl && audioEl._fileName) ? null : pendingMusicMeta || null;
const wrap = wrapOwed() ? wrapKept() : null;
_lent = [photo, music, wrap].map((m) => m && (m.id || m.to)).filter(Boolean);
return photo || music || wrap ? { photo: photo, music: music, wrap: wrap } : null;
}
function padOwedBack(o) {
if (o.photo && !photoAttached()) pendingPhotoMeta = o.photo;
if (o.music && !(audioEl && audioEl._fileName)) pendingMusicMeta = o.music;
if (o.wrap) bringWrapBack(o.wrap);
if (typeof refreshPendingCards === 'function') refreshPendingCards();
askStoreAgain(true);
scheduleAutosave();
}
