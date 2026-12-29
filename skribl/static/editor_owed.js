/* THE STORE IS ASKED AGAIN (Dec 25; the third cold read of the drawing's own
   bytes). The Pad asked for a drawing's photo and its song once, as the page
   opened, and for its paper once. When that one answer was late, or refused
   (a phone's store can take its time), "Media missing" stood for the whole
   visit over bytes that were kept, and a paper was gone from the sheet with
   nothing said at all. So while something of the drawing is still owed, the
   store is asked again: WHEN, AND WHEN NOT, is both editors' one
   (lib/othertab.js again; Flip's since Dec 29), and WHAT is here. Once the
   store has ANSWERED that it has none, it is not asked by itself any more
   (_none); and never for a file the store gave back and the editor could not
   open ('bad'): it is the person's to add again, and asked at every look it said
   "That image could not be opened" at every look (Dec 26, this read again).

   The Pad's alone, fetched as the first of a drawing's files is asked for
   (editor_draft.js owing()), and beside editor_draft.js in every sense: a
   plain script, sharing its names (_missed, _none, _lent, wrapOwed, padWrap,
   reAddMediaFromStore). What editor_draft.js asks of it says `window.` first. */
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
// `sure`: somebody is looking, so it is asked whatever it said before.
function askStoreAgain(sure) { _again.now(sure); }
// Another document: its own three askings (editor_draft.js padAdoptLoadedMedia).
function askAfresh() { _again.afresh(); }
function askLater() { _again.later(); }
/* WHAT THE STORE STILL OWED A DRAWING GOES WITH IT THROUGH NEW AND ITS UNDO
   (Dec 25; the third cold read). Undo lays back what the page held, and a
   photo being asked for again, or a paper that had not come back, was not on
   the page: its record went at New, its key was then nobody's, and its bytes
   were taken. The records are handed to Undo, and this page goes on holding
   their keys until the next New (_lent). */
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
