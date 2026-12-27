/* THE STORE IS ASKED AGAIN (Dec 25; the third cold read of the drawing's own
   bytes). The Pad asked for a drawing's photo and its song once, as the page
   opened, and for its paper once. When that one answer was late, or refused
   (a phone's store can take its time), "Media missing" stood for the whole
   visit over bytes that were kept, and a paper was gone from the sheet with
   nothing said at all. So while something of the drawing is still owed, the
   store is asked again: three times by itself, after a save (half a minute
   apart), when the page is looked at again, and as somebody goes to see about
   it (the pill, a drawer, the Post sheet). Once the store has ANSWERED that it
   has none, it is not asked by itself any more (_none).
   NOT, THOUGH (Dec 26, this read again):
   - for a file the store gave back and the editor could not open ('bad'): it is
     the person's to add again, and asked at every look it said "That image could
     not be opened" at every look;
   - in a tab whose drawing another tab has gone on with, nothing new here: a file
     come back is a save, and only looking at the older tab made its drawing the
     newest again and set the other aside;
   - by itself with the pen down: a photo opened then holds the line up.

   The Pad's alone, fetched as the first of a drawing's files is asked for
   (editor_draft.js owing()), and beside editor_draft.js in every sense: a
   plain script, sharing its names (_missed, _none, _lent, wrapOwed, padWrap,
   reAddMediaFromStore). What editor_draft.js asks of it says `window.` first. */
let _againN = 0, _againAt = -1e12, _againTimer = 0;
// `sure`: somebody is looking, so it is asked whatever it said before.
function askStoreAgain(sure, timed) {
  if (PAD_DRAFT_OFF || !padBytes || document.body.classList.contains('player-mode')) return;
  if (!sure && !timed && performance.now() - _againAt < 30000) return;
  if (draftRev === durableRev && padSlot.wouldMove()) return;
  if (timed && drawing) { _againTimer = setTimeout(() => { _againTimer = 0; askStoreAgain(false, true); }, 400); return; }
  _againAt = performance.now();
  const owed = (kind, meta, there) => !!(meta && meta.name && !there && !_restoring[kind] && !_picked[kind] && _none[kind] !== 'bad' && (sure || !_none[kind]));
  if (owed('photo', pendingPhotoMeta, photoAttached())) reAddMediaFromStore('photo', _MEDIA_INPUTS.photo, pendingPhotoMeta);
  if (owed('music', pendingMusicMeta, !!(audioEl && audioEl._fileName))) reAddMediaFromStore('music', _MEDIA_INPUTS.music, pendingMusicMeta);
  if (wrapOwed() && !padWrap.seeking() && (sure || !_none.wrap)) padWrap.seek();
}
// Another document: its own three askings (editor_draft.js padAdoptLoadedMedia).
function askAfresh() { clearTimeout(_againTimer); _againTimer = _againN = 0; }
function askLater() {
  if (_againN >= 3 || _againTimer) return;
  _againTimer = setTimeout(() => { _againTimer = 0; askStoreAgain(false, true); }, [2000, 8000, 30000][_againN++]);
}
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
document.addEventListener('visibilitychange', () => { if (document.visibilityState !== 'hidden') askStoreAgain(true); });
// A drawer or a sheet opened: somebody may be going to see about it (lib/opensurfaces.js).
document.addEventListener('skribl:opened', () => askStoreAgain(true));
