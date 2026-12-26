// Editor-only: draft durability — autosave, restore, media persistence, the
// leave guard, and the flush-on-navigation contract.
//
// Carved from app.js (the fifth carve, after editor_music/photo/shapes/draw):
// the player replays finished drawings and never autosaves, yet it carried all
// of this in its byte budget. Every caller outside this file was ALREADY
// typeof-guarded, which is what made the carve mechanical.
//
// WHAT THIS FILE ADDS beyond the moved code (external review P0-2/#19/#3):
//   draftRev / durableRev   every edit bumps draftRev; a successful write
//                           records durableRev. "Is this work safe" is now a
//                           comparison, never an inference from content type.
//   flushPadDraft()         synchronous write-now, called before intentional
//                           navigation and on pagehide/visibilitychange —
//                           the debounce window is no longer a loss window.
//   SkriblDraftStore        media BYTES go to IndexedDB (lib/draftstore.js)
//                           when the file is picked, and AGAIN on any later
//                           save while that write has failed — a phone can
//                           accept a multi-megabyte put and never settle it,
//                           so the write also has a deadline (v294). "Saved
//                           without media" is therefore a failure signal
//                           about THIS save rather than a verdict carried
//                           from attach time, and it no longer fades: a
//                           durability problem is a state, not a toast. It
//                           can be acknowledged, which hides the note without
//                           pretending the media is safe.
//   the leave guard         fires on !durable rather than on media presence.
//                           A write still in flight is neither, so it gets
//                           1.5s to land before the sheet is the answer
//                           (v294); with working storage the guard then never
//                           fires, which is the direction doc's intended end
//                           state, and with broken storage it fires for
//                           exactly the work at risk. Flip has the same guard
//                           on its Skribl Pad row, for the same reason.
//
// LOAD ORDER: classic script reading app.js globals (canvas, strokes, hasContent,
// photoBgImg, audioEl, pendingPhotoMeta, ...). After app.js and after
// editor_music.js/editor_photo.js, whose change handlers the media re-add path
// drives through real DataTransfer events.

// ---------- Autosave / crash recovery ----------
// Saves the DRAWING (strokes, snapshot, background) plus media *metadata*
// (filenames + settings) to localStorage — never the photo/music bytes, which
// are far too large. On reload we can restore the drawing exactly and tell the
// user which files to re-add, with their settings already in place.
const AUTOSAVE_KEY = 'skribl_autosave_v1';

// COMPOSE MODE KEEPS NO PAD DRAFT (v315). The Pad opened from a host's composer
// is drawing an attachment, and the host holds that drawing (composehost.js).
// What is not the host's yet is kept in a place of its own, never this slot
// (lib/composekeep.js, KEPT WHILE IT IS DRAWN, below: Dec 21).
// Sharing this slot did three wrong things: a drawing removed from the post
// came back on the next open, an unrelated Pad draft appeared inside someone's
// post, and "Add to post" left its drawing to overwrite the author's own Pad
// draft. So compose neither restores from nor writes to the slot or the media
// store — the ordinary Pad's draft is untouched by anything done in a post.
//
// NOR DOES THE LETTER SHEET (editor_letters.js). It clears the canvas for
// every letter and keeps its letters in a store of its own, so the slot would
// have been overwritten by whichever letter was last on the canvas, and the
// sheet would have opened on the owner's drawing.
// NOR DOES WRAP IT AGAIN (lib/rewrap.js): the drawing on the canvas is one
// already posted, opened to change its wrap, and it must never take the place
// of the author's own Pad draft. NOR EDIT (lib/reedit.js), for the same reason:
// the drawing is the posted one, opened to change it.
const PAD_DRAFT_OFF = (typeof window !== 'undefined' &&
  (window.SKRIBL_MODE === 'compose' || window.SKRIBL_LETTERS === true || !!window.SKRIBL_REWRAP || !!window.SKRIBL_REEDIT));

// THE SLOT IS SHARED WITH OTHER TABS, SO IT IS WRITTEN THROUGH lib/othertab.js
// (SK-AUD-006, T1): a save never replaces another tab's drawing, it moves it
// aside, and the next visit offers it. Compose keeps no draft, so no slot.
const padSlot = (window.SkriblOtherTab && !PAD_DRAFT_OFF) ? window.SkriblOtherTab.slot(AUTOSAVE_KEY) : null;
// THE DRAFT'S SHAPE, NOTED BESIDE IT (the calm open, part 2; lib/chromefit.js
// note, which the head loads): its size and whether there is ink, small enough
// to read before anything paints, so _skribl_fit_early.html lays a draft you
// come back to out in its own shape and keeps the words off a canvas that has
// a drawing coming, and app.js starts the Pad in that shape. Kept and dropped
// with the draft.
const shapeNote = window.SkriblChromeFit;
function slotWrite(text) {
  if (PAD_DRAFT_OFF) return;   // the last word for every writer (PAD_DRAFT_OFF)
  if (padSlot) padSlot.write(text); else localStorage.setItem(AUTOSAVE_KEY, text);
  if (shapeNote) shapeNote.note('pad', { w: authoredW, h: authoredH, ink: !!hasContent });
}
function slotRemove() {
  if (padSlot) padSlot.remove(); else localStorage.removeItem(AUTOSAVE_KEY);
  if (shapeNote) shapeNote.note('pad', null);
}

// ---- The durability model (external review P0-2 / #19) ----------------------
// Every mutating edit bumps draftRev (in scheduleAutosave — the same triggers
// that always meant "something changed"). A write that SUCCEEDS records the
// revision it serialized as durableRev. "Is this work safe to walk away from"
// is then draftRev === durableRev && media durable — a comparison against what
// actually happened, never an inference from what kind of content is attached.
// The old guard asked "is media present"; localStorage disabled, full, or in a
// private mode made that answer wrong in exactly the case that mattered.
let draftRev = 0;
let durableRev = 0;
// A DRAWING THAT OPENS IS A CHANGE TOO (the developer audit of Dec 24, its
// fourteenth: a file opened with the storage full; the pill said so, and Menu
// > Flip left without a word, the opened drawing kept nowhere). The two
// numbers above say "nothing changed since the last write that took", and a
// drawing just opened had changed nothing: they were equal with nothing of it
// written. It counts as a change where it opens (the loadSkribl hook, below),
// so the numbers are apart until its own write takes, and stay apart if that
// write is refused. (A flag for "the last write was refused" was written
// beside it, and came out: with the count, no row could find a case it
// changed, and a second write of a copy already kept, refused, would have
// called kept work unkept.)
// Per-slot media durability: 'none' (nothing attached), 'saving' (IndexedDB
// write in flight), 'durable' (bytes confirmed stored), 'failed' (store
// rejected — private mode, quota, no IndexedDB). 'failed' keeps the amber
// pill up PERSISTENTLY and arms the leave guard.
const mediaDraft = { photo: 'none', music: 'none' };
// The attached File itself, per slot, so a failed store write can be RETRIED
// on a later save. Until v294 the bytes went to IndexedDB exactly once, at
// attach time, and that verdict stood for the whole session: one rejected or
// hung write (WebKit on iOS can accept a multi-megabyte put and never settle
// it) was a permanent "Saved without media" over media that was loaded and in
// front of the user. Flip re-spills its whole payload on every save and heals
// by itself; the Pad's per-file write now heals the same way.
const _mediaFile = { photo: null, music: null };
// ONE WRITE OWNS A SLOT AT A TIME, and a superseded write must go quiet. The
// deadline below fires twelve seconds after a put is issued; if the file was
// removed, replaced, or the draft discarded in the meantime, that timer used
// to land on a slot it no longer described and mark it 'failed' — amber, and
// the leave guard armed, on a page with no media at all, with no way back
// because the retry needs a file the session no longer has (v294 bug check).
// Every path that ends a slot's life bumps this, and both arms check it.
const _mediaSeq = { photo: 0, music: 0 };
const MEDIA_STORE_TIMEOUT_MS = 12000;   // Flip's SPILL_TIMEOUT_MS, for the same reason
/* EACH FILE'S OWN KEY (the developer audit of Dec 24, its fifth: "a drawing
   can come back over another tab's photo"). The store kept one photo and one
   song for every tab ('pad:photo', 'pad:music'), and a restore took whichever
   was there when its name matched, as a phone's photos' names do: tab B's
   photo took the place of tab A's, and A's drawing, opened again, came back
   over B's photo, or with none.
   Now a file is given a key of its own as the drawing takes it
   ('pad:photo:<id>'), the drawing's copy names it (`photoMeta.id`,
   `musicMeta.id`, `wrap.id`), and a restore asks for that key. What is under
   an id never changes: another file is another id.
   NOTHING HERE DELETES BYTES, ON ANY PAGE. What no drawing names and no open
   page holds is the sweep's to take (lib/othertab.js bytes(), which says the
   rule: every copy is asked, and every page's own note of what it holds). A
   page that keeps no draft of the Pad's (a post's own Pad, the letter sheet,
   a posted drawing opened again: PAD_DRAFT_OFF) has no keeper: it writes
   nothing there, lets nothing go and sweeps nothing. (Until Dec 25 the bin on
   such a page deleted the Pad's own stored photo.)
   A COPY FROM BEFORE THIS names a file and no id: its bytes are read from the
   old one key, by name, as they always were, or from where that key's bytes
   were moved to (bytes().find). They are given a key of their own quietly
   once they are back (ownKeyFor: one try a visit, three seconds after the
   file is taken), and the copy names it once it has landed (nameSoon). A
   song whose length has not come yet goes on being said by its old record
   until it has (currentMusicMeta). */
const _mediaId = { photo: null, music: null };
/* A PICK IS THE DRAWING'S ONCE THE EDITOR HAS TAKEN IT, AND NOT BEFORE (Dec
   25; the first build of this took it at the pick and handed it back on a
   refusal). The listener below runs first, on the pick itself, before the
   editor has looked at the file (not a picture; a song that will not play):
   the editor asks the browser to open it, which can take seconds. So the
   pick is held aside here, and everything the drawing's copy says goes on
   being about the file the page still shows: its name AND its key, one
   file's. (Taken at the pick, a copy written while the editor looked named
   the old photo's name with the new file's key, which leads to no photo.)
   The editor then says which (editor_photo.js, editor_music.js):
     padPickTaken    the file is the drawing's from here: a key of its own,
                     its bytes on their way to the store, a save to name it
     padPickRefused  nothing was taken, nothing written, and what the pick
                     took the place of on the page comes back (below)
   { file, at, id, fromStore, record }: `id` only for a file the store handed
   back (reAddMediaFromStore), which is kept already under it; `record`, the
   drawing's record of a file that was not on the page as the pick came (one
   still coming back from the store, or asked for again). */
const _picked = { photo: null, music: null };
const _refusedFirst = { photo: null, music: null };   // a refusal heard before the pick's own listener ran (an older engine's order)
/* A FILE RE-ADDED FOR THE DRAWING'S OWN RECORD GOES ON BEING NAMED AS THE
   RECORD NAMED IT UNTIL ITS OWN BYTES HAVE LANDED (Dec 25; the fix's second
   cold read). The Pad asks for a file again when it could not have it back
   (the store answered nothing that visit; the browser could not open it).
   The file picked for it, by the same name, was given a key of its own and
   named by it at once: if that write did not land either, the copy led to
   nothing, and the bytes that WERE kept, under the key the record named, were
   then nobody's and went. So { id }: what the record named (none: a record
   from before the keys, found by its name). The copy says that until the new
   key's bytes are in the store (idNamed); then it names the new one, and the
   one before is nobody's. A file of another name is another file: it is
   named by its own key from the start, as any pick is. */
const _mediaWas = { photo: null, music: null };
function idNamed(kind) {
  const was = _mediaWas[kind];
  return (was && mediaDraft[kind] !== 'durable') ? was.id : _mediaId[kind];
}
const _ownPending = new Set();   // keys of their own being written for files from before ids (ownKeyFor)
/* THE STORE IS ASKED AGAIN (Dec 25; the third cold read of the drawing's own
   bytes). The Pad asked for a drawing's photo and its song once, as the page
   opened, and for its paper once. When that one answer was late, or refused
   (a phone's store can take its time), "Media missing" stood for the whole
   visit over bytes that were kept, and a paper was gone from the sheet with
   nothing said at all. So while something of the drawing is still owed, the
   store is asked again: three times by itself, after a save (half a minute
   apart), when the page is looked at again, and as somebody goes to see about
   it (the pill, a drawer, the Post sheet). Once the store has ANSWERED that it
   has none, it is not asked by itself any more (_none). */
const _missed = { photo: false, music: false, wrap: false };   // asked for in this visit, and it did not come: the pill says so while it is asked for again
const _none = { photo: false, music: false, wrap: false };     // the store answered, and has none
let _lent = [];                  // keys of what the store still owed a drawing New has just put away: its Undo brings them back (padOwed)
let _againN = 0, _againAt = -1e12, _againTimer = 0;
// `sure`: somebody is looking, so it is asked whatever it said before.
function askStoreAgain(sure, timed) {
  if (PAD_DRAFT_OFF || !padBytes || document.body.classList.contains('player-mode')) return;
  if (!sure && !timed && performance.now() - _againAt < 30000) return;
  _againAt = performance.now();
  const owed = (kind, meta, there) => !!(meta && meta.name && !there && !_restoring[kind] && !_picked[kind] && (sure || !_none[kind]));
  if (owed('photo', pendingPhotoMeta, photoAttached())) reAddMediaFromStore('photo', _MEDIA_INPUTS.photo, pendingPhotoMeta);
  if (owed('music', pendingMusicMeta, !!(audioEl && audioEl._fileName))) reAddMediaFromStore('music', _MEDIA_INPUTS.music, pendingMusicMeta);
  if (wrapOwed() && !_wrapSeek && (sure || !_none.wrap)) seekWrap();
}
function askLater() {
  if (_againN >= 3 || _againTimer) return;
  _againTimer = setTimeout(() => { _againTimer = 0; askStoreAgain(false, true); }, [2000, 8000, 30000][_againN++]);
}
function wrapLost() { return wrapOwed() && _missed.wrap; }
// Another document: what was missed was the last one's.
function owesNothing() {
  clearTimeout(_againTimer); _againTimer = _againN = 0;
  _missed.photo = _missed.music = _none.photo = _none.music = false;
}
const _legacyTexts = (base, texts) => texts.some((t) => {
  const d = JSON.parse(t);   // a copy that will not read throws: the old key is kept (bytes(), `legacy`)
  if (base === 'pad:wrap') return !!(d.wrap && d.wrap.paper && d.wrap.paper.left && !d.wrap.id && !d.wrap.to);
  const m = base === 'pad:photo' ? d.photoMeta : d.musicMeta;
  return !!(m && m.name && !m.id);
});
const padBytes = (padSlot && window.SkriblOtherTab.bytes && window.SkriblDraftStore) ? window.SkriblOtherTab.bytes({
  name: AUTOSAVE_KEY,
  store: window.SkriblDraftStore,
  bases: ['pad:photo', 'pad:music', 'pad:wrap'],
  texts: () => padSlot.texts(),
  // What this page holds, written yet or not: a file in hand, one the store handed back that the editor is still
  // looking at, a record on its way back in or waiting behind a pick, the wrap's paper kept, owed or on its way.
  live: () => {
    const pend = (m) => (m && m.id) || null;
    return [_mediaId.photo, _mediaId.music,
            _picked.photo && _picked.photo.id, _picked.music && _picked.music.id,
            pend(_picked.photo && _picked.photo.record), pend(_picked.music && _picked.music.record),
            pend(typeof pendingPhotoMeta !== 'undefined' ? pendingPhotoMeta : null),
            pend(typeof pendingMusicMeta !== 'undefined' ? pendingMusicMeta : null),
            pend(_inFlight.photo),
            _wrapKept && _wrapKept.id, _wrapPut && _wrapPut.id, _wrapOwed && _wrapOwed.id,
            ..._ownPending, ..._lent].filter(Boolean);
  },
  legacy: _legacyTexts,
  // A paper has no name: one a copy says with no key is found among the papers kept, so none goes meanwhile.
  loose: ['pad:wrap'],
  hold: (ids) => padSlot.hold(ids),
  held: () => padSlot.held(),
  unhold: () => padSlot.unhold()
}) : null;
/* WHAT THE PAGE HOLDS IS NOT YET THE WHOLE DRAWING while a file is still on
   its way in: a photo or a song the Pad is asking for again or still
   bringing back (its record waits, the page has no file), or a paper still
   owed (being read back, or the store would not give it: wrapOwed). "Open it" keeps
   this tab's drawing in Drafts as the page holds it, so it must not while
   that is so (Dec 25, the second cold read: pressed in a reload's first
   moments, it filed the drawing without its song or its paper, wrote the
   other over its copy, and their bytes were then nobody's). It waits whole
   instead, its copy naming their keys (lib/othertab.js swap, `aside`). */
function padStillComing() {
  // ...or one the Pad is asking for again: its record is the drawing's, the page does not hold the file (Dec 25,
  // the third cold read: filed without it, and its bytes were then nobody's). One still on its way back from the
  // store is the drafts sheet's own to wait for (editor_menu.js busy).
  const asked = typeof pendingPhotoMeta !== 'undefined' && (pendingPhotoMeta || pendingMusicMeta);
  return !!asked;
}
function padKeepShown() {
  if (padStillComing() || wrapOwed()) return false;
  return window.SkriblOtherTab.keepShown();
}
function bytesKey(kind) { return padBytes ? padBytes.key('pad:' + kind, _mediaId[kind]) : null; }
function newBytesId(kind) { _mediaWas[kind] = null; _mediaId[kind] = padBytes ? padBytes.mint() : null; }
// Said again: what this page holds (never from the player: a post viewed on the editor's page holds nothing of
// the author's). A key is this page's from the moment it is made (bytes().mint says so itself), and a sweep says
// its own page's first; so this is for a save, which also keeps the note from growing old, and for waking.
function noteBytes() {
  if (padBytes && !PAD_DRAFT_OFF && !document.body.classList.contains('player-mode')) padBytes.note();
}
let _sweepTimer = 0;
function sweepSoon() {
  if (!padBytes || PAD_DRAFT_OFF || document.body.classList.contains('player-mode')) return;
  clearTimeout(_sweepTimer);
  _sweepTimer = setTimeout(() => { padBytes.sweep(); }, 5000);
}
// This page holds no file of this kind any more. Its bytes stay until no copy names them and no page holds them (the sweep).
function letBytesGo(kind) {
  _mediaId[kind] = null;
  _mediaWas[kind] = null;
  sweepSoon();
}
/* A KEY THAT HAS JUST LANDED IS NAMED AT ONCE (Dec 25: it was named "from the
   next save", and nothing made one, so a page closed then left a copy that
   led only to the old one key). Unless the slot is another tab's newer
   drawing by now and nothing here is new: a save would make this older
   drawing the newest (flushPadDraft says the same). Then its own copy, if
   it waits, is said again where it waits, naming the key (slot.amend: Dec
   25, the second cold read; it went on naming what it had named, and a
   first paper's copy had named nothing, so the paper was nobody's once
   this tab had gone). */
function nameSoon() {
  if (PAD_DRAFT_OFF || !padSlot) return;
  if (draftRev === durableRev && padSlot.wouldMove()) {
    // ...and where its own copy waits it is said again, naming the key: the slot is left as it is (slot.amend).
    try { if (!padSlot.frozen()) padSlot.amend(JSON.stringify(serializeAutosave())); } catch (e) { console.error('[skribl] a waiting copy could not be said again: ' + _errName(e)); }
    return;
  }
  scheduleAutosave();
}
/* A file from before ids, back from the old one key: a key of its own, written
   quietly behind everything (the pill says nothing of it: its bytes are kept
   already, where they were). Named as soon as it has landed; a file changed
   or removed meanwhile leaves a key nothing names, which the sweep takes. */
function ownKeyFor(kind) {
  const file = _mediaFile[kind];
  if (!padBytes || PAD_DRAFT_OFF || !file || _mediaId[kind]) return;
  const id = padBytes.mint(), seq = _mediaSeq[kind];
  // Held as this page's own while it is written: a sweep in that moment sees a
  // key no copy names yet, and would take it.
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
  if (!c || c.file !== file) return;   // another pick, a removal or a document since: theirs stands
  _picked[kind] = null;
  _missed[kind] = _none[kind] = false;
  _mediaSeq[kind]++;                   // a write of the file before this one describes nothing the page holds now
  _mediaFile[kind] = file;
  _mediaAt[kind] = c.at;
  if (c.fromStore) {
    // Kept already, under the key it came back from: nothing is written again (v294).
    _mediaId[kind] = c.id;
    _mediaWas[kind] = null;
    mediaDraft[kind] = 'durable';
    _refreshMediaPill();
    // ...and a copy that named no key for it (its bytes were found where an old one key's were moved to) names this one.
    if (c.id && !(c.record && c.record.id === c.id)) nameSoon();
    if (!c.id) setTimeout(() => ownKeyFor(kind), 3000);   // from the old one key: a key of its own, behind everything
    return;
  }
  mediaDraft[kind] = 'none';           // a fresh file is a fresh attempt, never a hung one's shadow
  newBytesId(kind);
  // Picked for the drawing's own record, by its name: named as the record named it until these bytes have landed
  // (A FILE RE-ADDED FOR THE DRAWING'S OWN RECORD, above). A song's record still waiting for its length goes on
  // being what the copy says meanwhile (currentMusicMeta), key and all: it is given this file's key as it lands.
  _mediaWas[kind] = (c.record && c.record.name === file.name) ? { id: c.record.id || null } : null;
  storeMediaBytes(kind);
  sweepSoon();                         // the file this one took the place of, once no copy names it
  _refreshMediaPill();
  // THE COPY NAMES IT FROM HERE. The pick's own save may have gone already, while the editor was still looking
  // (on every page: a drawing kept over a host's page is saved by the same call).
  scheduleAutosave();
}
function padPickRefused(kind, file) {
  const c = _picked[kind];
  if (!c || c.file !== file) {
    // Not this page's pick, or the editor's listener ran before the pick's own: that one stands down as it comes.
    _refusedFirst[kind] = file;
    setTimeout(() => { if (_refusedFirst[kind] === file) _refusedFirst[kind] = null; }, 0);
    return;
  }
  _picked[kind] = null;
  /* WHAT THE PICK TOOK THE PLACE OF COMES BACK. The file the page shows was
     never touched. But a pick also ends whatever was still on its way in: the
     drawing's own photo, handed over by the store a moment ago and still being
     opened, is superseded by the editor as any earlier pick is. Its record is
     the drawing's still: it waits again, and the store is asked for it once
     more (it has it, if the pick came while the store's own file was on its
     way in; over a card that was showing because the store had none, it is
     asked and answers none again). One the store's own file was refused for
     is asked of the person, as it was. */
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
    // (Not while the page's own asking as it opened is still out: that answer brings it. Asked again then, the
    // store handed the photo back twice, and the second landed as a new photo, its settings gone: Dec 25.)
    if (_restoring[kind]) { /* on its way */ }
    else if (!c.fromStore && !PAD_DRAFT_OFF) reAddMediaFromStore(kind, _MEDIA_INPUTS[kind], rec);
    else _mediaAlarm();
  }
  _refreshMediaPill();
}
/* A HOLDER PUTS BACK WHAT IS MISSING. A page with a file in hand may find its
   bytes gone: its own note of what it holds a week old (it was asleep that
   long) or never written (no room), and another page's sweep; or the browser
   emptying one store and not the other. So after a save that names them, now
   and then, and when the page is looked at again, the store is asked, and
   what is not there is written again from what is in hand: a photo, a song,
   and the paper, each under the key it had.
   THE ASKING IS SPACED BY A CLOCK THAT ONLY GOES FORWARD, counted from when
   the last answer came (it was the wall clock, stamped before anything was
   asked: set back, the page never asked again). AND A STORE THAT DOES NOT
   ANSWER IS "COULD NOT ASK", NEVER "NOT THERE" (bytes().has rejects): read as
   gone, a photo safely kept was written again into a store that would not
   take it, and the pill said "Saved without media" over it. */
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
  const kept = _wrapKept;
  if (kept && kept.id && _wrapState === 'durable' && !_wrapPut) asks.push(padBytes.has('pad:wrap', kept.id).then((there) => {
    if (!there && _wrapKept === kept && !_wrapPut) storeWrapBytes(true);   // at once: a page that goes makes no next save
  }));
  if (!asks.length) return;
  _bytesAsking = true;
  Promise.all(asks).then(() => { _bytesAskedAt = performance.now(); }, () => { /* could not ask: asked again at the next save */ })
    .then(() => { _bytesAsking = false; });
}
function storeMediaBytes(kind) {
  const file = _mediaFile[kind];
  if (!file || PAD_DRAFT_OFF) return;
  if (!window.SkriblDraftStore || !padBytes) { mediaDraft[kind] = 'failed'; return; }
  if (mediaDraft[kind] === 'saving') return;   // one write in flight at a time; a hung one is given up below
  if (!_mediaId[kind]) newBytesId(kind);       // never the old one key: that is a page of the code before this's
  // A write given up at the deadline may still be running when the next save
  // starts another, so two can overlap. That is chosen, not missed (v317
  // review): a write that is truly hung may never settle, and a retry that
  // waited for it would wait for ever.
  const seq = ++_mediaSeq[kind];
  const current = () => seq === _mediaSeq[kind];
  mediaDraft[kind] = 'saving';
  // A put that never settles is not a put that is still working. Past the
  // deadline the bytes are treated as not durable — the truthful reading — and
  // the next save tries again. A late resolve is ignored: `settled` guards
  // both arms, and the retry is what confirms the bytes.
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
    // Landed: a file that went on being named as its record named it is named by its own key from here, and the
    // key before is nobody's (A FILE RE-ADDED FOR THE DRAWING'S OWN RECORD, above).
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
                    // NAMED, because there is no console on a phone and lib/report.js
                    // carries this line: two screenshots from the owner's iPhone showed
                    // the failure and nothing about its cause (v294).
                    console.error('[skribl] ' + kind + ' bytes: store write failed: ' + _errName(e)); });
}
/* THE WRAP IS THE DRAWING'S TOO (Dec 21; Flip's autosave has carried it since
   Dec 4, and a reload unwrapped the Pad's). The moment shown before Play
   (app.js wrapAt) and the wrapping paper ride in the quick record, and what a
   paper weighs (a new one's picture and recording, its tune) goes to IndexedDB
   beside the photo. Read back, it is laid on the paper it was left out of
   (lib/wrappaper.js merge), and until it is, that module says the paper as it
   was kept, so a save in between writes the same. */
/* ITS BYTES HAVE A KEY OF THEIR OWN TOO, AND THE KEY FOLLOWS THE BYTES (the
   audit's fifth; and, Dec 25, its fix's own cold read). What a paper weighs
   is what is left out of the quick record (`paper.left` says how much:
   lib/wrappaper.js keep({ media: false })); how see-through it is, how it
   comes off and what it does before Play ride IN the quick record. The first
   build made a key for every change of the whole text. So a slider moved was
   megabytes written again under a new name (eleven papers in the store after
   ten touches); and the copy named the new key before anything was under it,
   so a write that failed, or a page that went first, left a copy that led to
   nothing while the paper it had kept lay unnamed, for the sweep.
   Now A KEY IS MADE ONLY FOR BYTES THAT HAVE CHANGED (one for each try at
   writing them: a write that failed is tried again under a new one, and what
   the failed one may have left is nobody's), and THE COPY NAMES A KEY ONLY
   ONCE ITS BYTES HAVE LANDED. Until a new paper's have, the copy goes on
   naming the last that did, with the paper as it was kept then
   (_wrapKept.lite); when they land a save names them (nameSoon), and only
   then is the one before nobody's. The bytes set out as soon as the paper
   changes (scheduleAutosave), so by the save that follows they have usually
   landed. A write that fails leaves the last good paper named, the pill says
   so as it does of a photo's (_wrapState), and it is tried again at every
   change and every save. Read
   back, the settings are the quick record's and the bytes the store's
   (bringWrapBack). */
let _wrapKept = null;      // { id, sig, lite }: the paper whose bytes are in the store, and what a copy says of it
                           // (id null: under the old one key, where a copy with no key finds it)
let _wrapPut = null;       // { id, sig, lite, quiet }: one on its way there
let _wrapState = 'none';   // 'none' | 'saving' | 'durable' | 'failed', as a photo's (mediaDraft)
let _wrapOwed = null;      // { gen, id }: a paper restored and still waiting for its bytes (the wrap as it stood then)
let _wrapSeek = null;      // the read that is looking for them: Save draft waits for it (editor_menu.js busy)
/* THE QUICK RECORD'S SETTINGS, THE STORE'S BYTES. The record in the store is
   the paper whole as it stood when its bytes were written; how it is set may
   have changed since without a new write (above). So a paper laid back, or
   filed with a drawing kept for later, is the quick record with the store's
   picture, recording and tune. Null when the stored text will not read. */
function wrapWhole(lite, json) {
  let full = null;
  try { full = json ? JSON.parse(json) : null; } catch (e) { full = null; }
  if (!full || !lite) return null;
  const whole = Object.assign({}, lite);
  delete whole.left;
  if (full.fresh) whole.fresh = full.fresh;
  if (full.tune) whole.tune = full.tune;
  return whole;
}
/* A PAPER IS ONE DOCUMENT'S. A draft, a file or Undo's snapshot opened brings
   its own wrap whole; what was kept for the drawing that made way is not the
   new one's to name while its own bytes are on their way (it would come back
   wrapped in the other drawing's paper). Unless it is the very same paper. */
function wrapForget() {
  if (_wrapKept && sameSig(_wrapKept.sig, wrapSig())) {
    if (_wrapPut && !sameSig(_wrapPut.sig, _wrapKept.sig)) _wrapPut = null;   // a write still out was another paper's
    return;
  }
  _wrapKept = null; _wrapPut = null; _wrapOwed = null; _wrapState = 'none';
  sweepSoon();
}
// What the paper weighs, as it stands: the same while its bytes are the same.
function wrapSig() {
  const W = window.SkriblWrapPaper, p = W ? W.keep() : null, f = p && p.fresh;
  return p ? { picture: (f && f.picture) || null, thumb: (f && f.thumb) || null, drawing: (f && f.drawing) || null, tune: p.tune || null } : null;
}
function sameSig(a, b) {
  return !!a && !!b && a.picture === b.picture && a.thumb === b.thumb && a.drawing === b.drawing && a.tune === b.tune;
}
function wrapOwed() {
  const W = window.SkriblWrapPaper;
  return !!(_wrapOwed && W && W.gen() === _wrapOwed.gen);
}
function wrapKept() {
  const W = window.SkriblWrapPaper, at = wrapPoints();
  let paper = W ? W.keep({ media: false }) : null, id = null, to = null;
  if (paper && paper.left && padBytes && !PAD_DRAFT_OFF) {
    if (wrapOwed()) { id = _wrapOwed.id; to = _wrapOwed.to; }                    // as it was kept: the key the copy named, or none
    else if (_wrapKept && sameSig(_wrapKept.sig, wrapSig())) id = _wrapKept.id;  // its bytes are there; how it is set rides here
    else if (_wrapKept && !_wrapKept.away) { paper = _wrapKept.lite; id = _wrapKept.id; }   // another's have not landed: the one that is kept, as it was kept
    /* ...else a first paper, its bytes not landed yet: the copy says the key
       they are GOING TO (`to`), and names it (`id`) once they have. A paper has
       no name: a copy that said no key at all was found its paper by two
       lengths, among the papers kept, the newest first, and two gift tunes of
       one length are two papers of one length (Dec 25, the third cold read).
       Only the version before, put back, writes a paper with no key now. */
    else if (_wrapPut && sameSig(_wrapPut.sig, wrapSig())) to = _wrapPut.id;
  }
  return at || paper ? { ...(at ? { at: at } : {}), ...(paper ? { paper: paper } : {}), ...(id ? { id: id } : (to ? { to: to } : {})) } : undefined;
}
// `again`: the same bytes under the same key once more (bytesStillThere found them gone).
function storeWrapBytes(again) {
  const W = window.SkriblWrapPaper, S = window.SkriblDraftStore;
  if (!S || !W || !padBytes || PAD_DRAFT_OFF || document.body.classList.contains('player-mode') || wrapOwed()) return;
  const text = W.whole();
  /* NO PAPER WITH BYTES ON THE SHEET (a ready-made one, or none). The paper
     that is kept is not forgotten for that: the person may tap back to it,
     and its bytes are there. It is put AWAY (no copy says it; this page goes
     on holding it, and it goes when the page does or when another paper's
     bytes land). Forgotten at the tap, it was let go, and megabytes were
     written afresh under another key at the tap back (Dec 25, the third cold
     read's fourth, the same slip). A write still out is nobody's. */
  if (!text) {
    if (_wrapKept) _wrapKept.away = true;
    if (_wrapPut || _wrapState !== 'none') {
      _wrapPut = null; _wrapState = 'none';
      sweepSoon(); _refreshMediaPill();
    }
    return;
  }
  const sig = wrapSig();
  if (_wrapPut && sameSig(_wrapPut.sig, sig)) return;   // on its way
  const kept = !!(_wrapKept && sameSig(_wrapKept.sig, sig));
  if (kept) _wrapKept.away = false;
  // One from the old one key (bringWrapBack) is given a key of its own behind everything, as a photo is.
  const own = kept && !_wrapKept.id;
  if (own && Date.now() < _wrapKept.ownAt) return;
  // (Found gone, and the write that would have put it back refused: not "kept" until one lands.)
  if (kept && !own && !again && !_wrapKept.missing) {
    /* BACK TO THE PAPER THAT IS KEPT, WITH ANOTHER'S WRITE STILL OUT (tapping
       between papers on a slow store): that write is nobody's when it lands.
       Left standing, it became "the kept paper" as it landed: the copy named
       a paper that was not on the sheet, and the one on the sheet was let go. */
    if (_wrapPut) { _wrapPut = null; sweepSoon(); }
    if (_wrapState !== 'durable') { _wrapState = 'durable'; _refreshMediaPill(); }
    return;
  }
  const put = { id: (kept && !own) ? _wrapKept.id : padBytes.mint(), sig: sig, lite: W.keep({ media: false }), quiet: own };
  _wrapPut = put;
  if (!own) _wrapState = 'saving';   // (its bytes are kept already, where they were: the pill says nothing of it)
  S.put(padBytes.key('pad:wrap', put.id), { json: text }).then(() => {
    if (_wrapPut !== put) return;      // another paper since: this one is nobody's, and the sweep's
    _wrapPut = null; _wrapKept = put; _wrapState = 'durable';
    _refreshMediaPill();
    nameSoon();                        // the copy names it now; then the one before is nobody's
    sweepSoon();
  }, (e) => {
    if (_wrapPut !== put) return;
    _wrapPut = null;
    if (_wrapKept && _wrapKept.id === put.id) _wrapKept.missing = true;   // written again because it was gone: still gone
    if (!put.quiet) _wrapState = 'failed';   // the copy goes on naming the one that is kept; the next save tries again
    _refreshMediaPill();
    console.error('[skribl] the wrapping paper: store write failed: ' + _errName(e));
  });
}
function bringWrapBack(w) {
  const W = window.SkriblWrapPaper, S = window.SkriblDraftStore, lite = w && w.paper;
  wrapAt = (w && w.at) | 0; wrapAt = wrapPoints();
  _wrapKept = null; _wrapPut = null; _wrapOwed = null; _wrapState = 'none';
  if (!W) return;
  W.restore(lite);
  if (!lite || !lite.left || !S || !padBytes) return;
  _missed.wrap = _none.wrap = false;
  _wrapOwed = { gen: W.gen(), id: w.id || null, to: (!w.id && w.to) || null, lite: lite };   // `to`: written before its bytes had landed (wrapKept)
  seekWrap();
}
function seekWrap() {
  const W = window.SkriblWrapPaper, S = window.SkriblDraftStore;
  const { gen, id, to, lite } = _wrapOwed;
  /* Laid back as wrapWhole makes it. merge() takes it only if those are the
     bytes the quick record left out (their lengths), and only if the wrap
     has not been changed since it was read. */
  const lay = (rec) => {
    const whole = wrapWhole(lite, rec && rec.json);
    return !!whole && W.merge(lite, whole, gen);
  };
  const laid = (from) => {
    _wrapOwed = null;
    _missed.wrap = false;
    _wrapState = 'durable';
    _wrapKept = { id: from || null, sig: wrapSig(), lite: W.keep({ media: false }), ownAt: Date.now() + 3000 };
    // Found under a key the copy did not name: nothing names it yet, so this page says at once that it holds it,
    // and the copy names it from the save that follows.
    if (from && from !== id) { noteBytes(); nameSoon(); }
    if (!from) setTimeout(() => storeWrapBytes(), 3100);  // from the old one key: a key of its own, behind everything
    _refreshMediaPill();
    return true;
  };
  /* A PAPER NAMED WITH NO KEY has no name to be found by. It is a copy's from
     before the keys (under the old one key, or where that key's bytes were
     moved to); or one the version before, put back, wrote again without the
     key it did not know of; or this code's own, a first paper whose bytes
     had not landed as the copy was written. The last two are among the
     papers kept, and stay there: no paper is taken while a copy names one so
     (lib/othertab.js, `loose`). Up to eight places are tried, the likeliest
     first, and the one whose bytes are the ones left out is it, by their
     lengths (bytes().places; lib/wrappaper.js merge). */
  const seek = (id || to)
    ? S.get(padBytes.key('pad:wrap', id || to)).then((rec) => lay(rec) && laid(id || to))
    : padBytes.places('pad:wrap').then((list) => list.reduce(
        (found, place) => found.then((ok) => ok || S.get(place.key).then((rec) => lay(rec) && laid(place.id), () => false)),
        Promise.resolve(false)));
  /* A PAPER THAT DOES NOT COME BACK IS SAID (Dec 25; the third cold read: the
     pill said Saved and the sheet showed no paper, and a draft opened over it
     or New then Undo then dropped it for good). Amber, as for bytes that are
     not kept, and asked for again. */
  const mine = _wrapSeek = seek.then((ok) => { if (!ok) _none.wrap = true; }, (e) => { console.error('[skribl] the wrapping paper: could not be read: ' + _errName(e)); })
    .then(() => {
      if (_wrapSeek !== mine) return;
      _wrapSeek = null;
      if (!wrapOwed()) return;
      _missed.wrap = true;
      showAutosaveStatus('saved-no-media');
      if (!_none.wrap) askLater();
    });
}
/* A DOCUMENT OPENED IS THE ONLY DOCUMENT (v317 review). Opening a saved draft,
   a backup, or Undo's snapshot went through loadSkribl, which reset the canvas
   and the media on screen but not this file's book-keeping: the old session's
   pending metas, the file in hand, the slot states, the bytes in the store. So
   a reload could re-attach the PREVIOUS photo (phones name picked photos alike),
   or ask about a file the opened draft never had. Called by loadSkribl in the
   editor; the opened document's own media becomes the stored copy. */
/* A PHOTO SWITCHED OFF IS STILL THE DRAWING'S (the developer audit of Dec 24,
   its third: a photo added, its switch turned off, a reload, and the panel
   said "Add a photo"; How it works calls the switch a way to hide it). Is
   there one, and does it show, were one question here, asked of the
   picture's display. photoAttached() is the first alone: a file named and in
   the picture, on or off (the row's own truth, editor_photo.js padPhotoRow).
   OFF STAYS OUT OF WHAT OTHERS SEE. A post, a link and a drawing handed to a
   host are built from what shows, as they were (captureCurrentFrame with no
   `draft`). Only this browser's own copies and the person's drafts and files
   keep a photo that is off, marked so (`enabled: false`: Flip's word, and
   the track's), and it comes back off. */
function photoAttached() { return !!(photoBgImg && photoBgImg._fileName && photoBgImg.getAttribute('src')); }
function photoOff() {   // a photo brought back, put as it was left
  photoEnabled = false;
  if (typeof syncLayerToggle === 'function') syncLayerToggle(document.getElementById('photoToggle'), false);
  if (photoBgImg) photoBgImg.style.display = 'none';
  if (typeof updateRepositionUI === 'function') updateRepositionUI();
  if (typeof padPhotoRow === 'function') padPhotoRow();
}
function padAdoptLoadedMedia(data) {
  // The player keeps no draft: a post viewed on the editor template must never
  // touch the author's stored media (v317 review).
  if (PAD_DRAFT_OFF || document.body.classList.contains('player-mode')) return;
  pendingPhotoMeta = null; pendingMusicMeta = null;
  owesNothing();
  _inFlight.photo = null;
  _dropStaleReapply();
  // A restore decode still running belongs to the document that was replaced.
  if (typeof photoSelectionSeq !== 'undefined') photoSelectionSeq++;
  if (typeof musicSelectionSeq !== 'undefined') musicSelectionSeq++;
  const src = { photo: data && data.photo, music: data && data.music };
  const fallback = { photo: 'Photo from draft', music: 'Music from draft' };
  ['photo', 'music'].forEach((kind) => {
    _mediaSeq[kind]++;
    _restoring[kind] = false;
    mediaDraft[kind] = 'none';
    _mediaFile[kind] = null;
    _picked[kind] = null;   // a file the editor was still looking at was the document's that made way
    const m = src[kind];
    if (!(m && m.data)) {
      letBytesGo(kind);
      return;
    }
    // The opened document's own file, under a key of its own from here: the
    // copy written while its bytes are still being read names that key already.
    newBytesId(kind);
    // ON ITS WAY FROM HERE, not from when it has been read (Dec 25; the third cold read's ninth): a big song takes
    // longer to read than the first save waits, and that save said "Saved" over bytes that were nowhere yet.
    mediaDraft[kind] = 'saving';
    const name = m.name || fallback[kind];
    const mine = _mediaSeq[kind];
    fetch(m.data).then((r) => r.blob()).then((blob) => {
      if (mine !== _mediaSeq[kind]) return;   // replaced again before the bytes arrived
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
/* NEW SKRIBL IS A NEW DOCUMENT TOO (v317 review). resetAll clicks the media
   removers only when they are showing, so a photo still decoding, a pending
   record or an in-flight restore outlived it -- and 15 s later could raise a
   "Media missing" about a Skribl that had been discarded, or land its photo on
   the new one. The same reset an opened document gets: nothing is carried. */
if (typeof resetAll === 'function') {
  const _resetAll = resetAll;
  resetAll = function () {   // eslint-disable-line no-global-assign
    const r = _resetAll.apply(this, arguments);
    try { padAdoptLoadedMedia({}); } catch (e) { console.error('[skribl] ' + _errName(e)); }
    if (window.SkriblWrapPaper) window.SkriblWrapPaper.none();   // a new drawing starts unwrapped
    return r;
  };
}
/* Hooked here rather than called from app.js: the player downloads app.js and
   keeps no draft, and its JavaScript is a ratchet (verify_player_isolation).
   loadSkribl is a global function binding, so every caller in app.js -- the
   backup file, a saved draft, Undo's snapshot, the composer -- reaches this. */
if (typeof loadSkribl === 'function') {
  const _loadSkribl = loadSkribl;
  loadSkribl = function (data) {   // eslint-disable-line no-global-assign
    // A TAKE STILL RECORDING ENDS FIRST (FUTURE 6z: a file opened over one
    // came up without its Keep drawing pill). Opening reset the drawing but
    // not the take: `recording` stayed on, so the opened drawing was neither
    // locked nor offered Keep drawing, and the take's readout ran on over it.
    // Ended the way Done ends it, before the load, so the drawing that opens
    // comes up as every opened drawing does; only for a document the load
    // will take (its own first test), so a refused file leaves the take be.
    if (recording && data && (data.version != null || data.schemaVersion != null || data.frames)) endRecordingTake();
    const before = skriblLoadSeq;
    const r = _loadSkribl.apply(this, arguments);
    // Only a document that actually opened: a refused file changes nothing.
    if (skriblLoadSeq !== before) {
      if (padSlot) padSlot.leave();   // (what was kept here may still be on another tab: lib/othertab.js)
      // WHAT IS ON THE CANVAS IS NOT WHAT IS KEPT, until its write (a moment
      // on) takes: counted as a change, so leaving before then writes it
      // first, and a write that is refused leaves it known for unkept.
      // Only where a copy is kept at all: a post's Pad, Your hand and a
      // posted drawing opened again keep none, and there a drawing handed in
      // and not touched is not work at risk (the way to Flip asks only of
      // what was drawn since: atRisk, below).
      if (!PAD_DRAFT_OFF) draftRev++;
      if (window.SkriblKeep) window.SkriblKeep.changed();   // over a host's page: the host's own `load` settles it
      // The media only, read where readers read it (app.js currentFrameMedia),
      // not the whole document normalised a second time: for a long drawing
      // that was every point rewritten again, a tenth of opening its file.
      try {
        const media = window.SkriblPayload.currentFrameMedia(data);
        padAdoptLoadedMedia(media);
        // ...and a photo that was off comes back off (photoAttached, above):
        // a draft's, a file's, Undo's, one kept over a host's page. Never the
        // player's business: nothing published carries one.
        if (media.photo && media.photo.data && media.photo.enabled === false
            && !document.body.classList.contains('player-mode')) photoOff();
      } catch (e) { console.error('[skribl] ' + _errName(e)); }
      // ...and it is not the saved draft that was open (third review): a
      // backup file kept that id, so Save overwrote the draft with it. The
      // callers that ARE a saved draft -- opening one, Undo -- name it again
      // after this returns.
      if (window.SkriblSavedDrafts) window.SkriblSavedDrafts.forget();
      // ITS WRAPPING PAPER COMES WITH IT (Wrap, step 2): a draft, a backup or
      // Undo's snapshot opens wrapped as it was saved; one with none, unwrapped.
      if (window.SkriblWrapPaper) window.SkriblWrapPaper.restore(data && data.wrap && data.wrap.paper);
      wrapForget();   // ...and the paper kept for the drawing that made way is not this one's (above)
    }
    return r;
  };
}
/* OPENING A .SKRIBL FILE, IN TWO TASKS (from app.js, Oct 30: only the editor
   has #draftInput, and app.js is the link page's script, a ratchet). Reading
   the file's words is one task and taking the drawing in is the next, so the
   page can answer between them. Under Chrome 153 a long drawing's file was one
   task of both, about 600 ms with the CPU 4x slower (357 under Chrome 141),
   when the paint after it is laid in slices of about 100 (verify_padopen). */
bindEl('draftInput', 'change', (e) => {
  const file = e.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  const unreadable = () => showToast('Couldn\'t read that draft file', menuBtn);
  reader.onload = () => {
    let data;
    try { data = JSON.parse(reader.result); } catch (err) { unreadable(); return; }
    // WHAT THE FILE IS, ASKED BEFORE ANYTHING IS TOUCHED (lib/savedrafts.js
    // fileKind; the developer audit of Dec 24). A flip is a flipbook, not a
    // replay: refused with directions, whether it says so or has two pages
    // and does not (it opened here as its first page alone, saying "Opened
    // your file"). A file that is no drawing's is refused in the words
    // loadSkribl always had for one, and the drawing that is there, its take,
    // its name and its kept copy are as they were. No rule to ask (the drafts'
    // file has not come): refused too, never taken on trust.
    const kind = window.SkriblSavedDrafts && window.SkriblSavedDrafts.fileKind ? window.SkriblSavedDrafts.fileKind(data) : null;
    if (kind === 'flip') return showToast((window.SKRIBL_WORDS || {}).any === 'drawing' ? 'That\u2019s a flip — open it in Flip' : 'That\'s a Flip Skribl — open it in Flip', menuBtn);
    if (kind !== 'pad' && kind !== 'either') return showToast('That file isn\'t a valid draft', menuBtn);
    setTimeout(() => {
      // THE DRAWING THAT WAS THERE IS KEPT UNTIL THE NEW ONE IS IN. A file can
      // be a drawing's and still not open (a point that is no point): the load
      // has cleared the canvas by then, and the next save would keep the
      // wreck over the copy that was kept. So what is on the canvas is written
      // down first, as Save as a file writes it, and laid back if the load
      // stops; its Undo's history is the one thing that does not come back.
      let was = null;
      try { if (hasContent || strokes.length || _mediaPresent()) was = serializeSkribl({ draft: true }); } catch (err) { was = null; }
      let opened = false;
      try { loadSkribl(data, 'Opened your file'); opened = true; }
      catch (err) {
        try { if (was) loadSkribl(was, false); } catch (err2) { console.error('[skribl] ' + _errName(err2)); }
        unreadable();
      }
      // WORDS TYPED FOR A POST ARE THE DRAWING'S THEY WERE TYPED FOR (the
      // audit's twelfth: a title and a caption written for one drawing sat on
      // the Post sheet of the file opened over it, and were kept with it).
      // They go with the drawing that made way, as New takes them
      // (lib/postsheet.js forget); a file refused, or one that did not go in,
      // leaves them where they are.
      if (opened && padSheet()) padSheet().forget();
    }, 0);
  };
  reader.readAsText(file);
  e.target.value = '';
});
function _errName(e) { return e ? ((e.name || 'Error') + (e.message ? ': ' + e.message : '')) : 'unknown'; }
// For lib/report.js: the media store as this session sees it.
window.skriblMediaStoreState = () => 'photo ' + mediaDraft.photo + ', music ' + mediaDraft.music + ', paper ' + _wrapState;
// One id per page load, stamped into every record this tab writes. Autosave is
// a single slot per mode (review #20); full multi-draft arbitration needs a
// project model this tree does not have, but the cheapest and worst clobber —
// a tab with an EMPTY canvas silently deleting a draft another tab wrote after
// this one loaded — costs one comparison to refuse, so it is refused below.
const WRITER_ID = Math.random().toString(36).slice(2) + Date.now().toString(36);
const PAGE_LOADED_AT = new Date().toISOString();
// True once THIS session has written a non-empty save — i.e. the draft slot
// holds this session's work, so a later empty state is a deliberate clear.
// A session that never owned the slot must not clear it: a fresh tab flushes
// on visibilitychange (tab switch) while its canvas is still empty, and
// without this gate that flush deleted whatever draft was already in storage
// — with the restore banner still on screen offering it. Found by the v222
// release aggregate: verify_strokegroups plants a draft and reloads, and the
// flush ate the plant the same way it would eat a user's draft.
let sessionOwnedDraft = false;
function mediaDurabilityOk() {
  // ...and the wrapping paper's bytes, which are the drawing's too (THE WRAP, above).
  return mediaDraft.photo !== 'failed' && mediaDraft.music !== 'failed' &&
         mediaDraft.photo !== 'saving' && mediaDraft.music !== 'saving' &&
         _wrapState !== 'failed' && _wrapState !== 'saving';
}
function draftIsDurable() { return durableRev === draftRev && mediaDurabilityOk(); }
let autosaveTimer = null;

function padSheet() { return window.SkriblPostSheet && window.SkriblPostSheet.current; }
/* What was typed and not yet written or posted, back in its boxes: the Post
   sheet's, and Text's where this tab has none of its own (a reload has). */
function wordsBack(d) {
  if (padSheet()) padSheet().typed(d.post);
  if (d.text && window.SkriblText && !window.SkriblText.words()) window.SkriblText.restore(d.text);
}
/* THE WORDS FIRST (Dec 22; an outside review typed a line of a poem in Text's
   box on a blank canvas and closed the tab: "The words disappeared. When I
   drew a single stroke first, the words survived"). Words typed and not yet
   written are a line of the drawing being made (lib/textwrite.js, NEW TAKES
   THE WORDS IN THE BOX), so a canvas with only them on their way is not an
   empty one. It is written down, read back and kept over a page as a drawing
   is: each "nothing here" below asks this too. Flip's are its own (flip.js). */
function wordsWaiting() {
  return !!(window.SkriblText && window.SkriblText.words && window.SkriblText.words());
}
function serializeAutosave() {
  let baseSnapshot = null;
  try {
    if (hasContent && strokes.length === 0) {
      baseSnapshot = drawingPixels().toDataURL();
    } else if (preRecordSnapshot && strokes.length) {
      // The base under a take, only while the take has lines on it: an empty
      // canvas's is the blank it began on, and a restore read that as ink
      // (unwindEmptyTake, editor_draw.js; forgetBlankBase, below).
      baseSnapshot = preRecordSnapshot;
    }
  } catch (e) {
    baseSnapshot = null;
  }
  // Persist the deepest undone state too — redoStack[0] is the maximal drawing
  // (most strokes). With it plus the applied strokes above, a refresh can rebuild
  // the redo stack, so undone strokes aren't lost on reload.
  //
  // POINTS ARE WRITTEN THE WAY POSTS WRITE THEM (lib/pointwrite.js): 0.01px,
  // whole milliseconds, no `erase: false`. Flip's autosave always went through
  // the rule and the Pad's printed every double in full: 115 bytes a point
  // against 64, measured on a long drawing, so about half an hour of drawing
  // filled the origin's shared ~5 MB here (v322 plan, step 1). Same schema,
  // same readers: the rule changes how a number is spelled, never what the
  // draft holds.
  const W = window.SkriblPointWrite, P = window.SkriblPointPack;
  const written = (list) => (W ? list.map(W.point) : list.slice());
  // A RECOLOUR AMONG THE UNDONE STEPS leaves no deepest drawing to rebuild
  // from: the restore below rebuilds history as the applied strokes plus more
  // strokes after them, and an undone recolour changed lines already drawn,
  // not the count of them. The redo is left out then, never rebuilt wrong.
  const redoTop = (redoStack.length && redoStack[0] && redoStack[0].strokes) ? redoStack[0] : null;
  const deepest = (redoTop && (redoTop.recolors || []).length === recolors.length) ? redoTop : null;
  // A LONG DRAWING IS PACKED (lib/pointpack.js, v322 plan step 1): four
  // characters a point, lossless against the rule above, so a two-hour drawing
  // is 0.69 million characters where its JSON would be eleven -- more than the
  // origin's whole localStorage. Both lists or neither; anything the packer
  // will not describe exactly falls back to the plain form.
  let pk = null, rpk = null;
  if (P && strokes.length + (deepest ? deepest.strokes.length : 0) >= PACK_FROM) {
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
  // When lines took new colours (app.js `recolors`), so a reload's replay
  // still shows each change when it was made.
  if (recolors.length) rec.recolors = recolors.slice();
  // When each take began (app.js `takes`), so a reload still knows the sittings.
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
    // THE DRAWING'S OWN CANVAS, as a post carries it (serializeSkribl) and
    // Flip's autosave always has. Without it a reload put the strokes on the
    // preset this window suggested: a square drawing came back on 4:3, low and
    // to the left, its foot cut off (the owner, on a desk).
    canvasSize: (() => {
      const lg = getCanvasLogicalSize();
      return { cssWidth: Math.round(lg.width), cssHeight: Math.round(lg.height) };
    })(),
    background: savedBackground(),
    // Metadata only — no bytes. Prefer live media; fall back to pending meta
    // (from a restore where the user hasn't re-added the file yet) so it persists.
    photoMeta: photoAttached()
      ? { name: photoBgImg._fileName, ...(idNamed('photo') ? { id: idNamed('photo') } : {}),
          fit: photoFit, opacity: photoOpacityVal_, blur: photoBlur_, offset: { x: photoOffsetX, y: photoOffsetY }, zoom: photoZoom,
          ...(photoBgImg.style.display === 'none' ? { enabled: false } : {}) }
      // ...else its record: asked for again, on its way back in, or waiting behind a pick the editor is still
      // looking at (A PICK IS THE DRAWING'S ONCE THE EDITOR HAS TAKEN IT, above).
      : (typeof pendingPhotoMeta !== 'undefined' ? (pendingPhotoMeta || _inFlight.photo || (_picked.photo && _picked.photo.record) || null) : null),
    musicMeta: currentMusicMeta(),
    // THE NAME, THE PAUSES AND THE VIEWERS' SPEED (after v326, the Pad review):
    // a reload brought the drawing back nameless, on Tight, at Auto. A post
    // carries all three (serializeSkribl) and Flip's autosave its title; the
    // TYPED name only, so a blank one still takes a fresh date name on save.
    title: ((document.getElementById('skriblName') || {}).value || '').trim() || undefined,
    pauseMode: pauseMode,
    playSpeed: authorSpeed || undefined,
    playLoop: authorLoop || undefined,   // ...and Plays, On a loop (the Post sheet)
    // ...its wrap (above), and the words typed on that sheet and not posted yet
    // (lib/postsheet.js words()), as Flip's.
    wrap: wrapKept(),
    post: (padSheet() && padSheet().words()) || undefined,
    text: (window.SkriblText && window.SkriblText.words()) || undefined   // ...and those in Text's box, not yet written
  });
}

// Past this many points (applied and undone together) the draft is packed.
// The plain form is then over a megabyte, a fifth of the origin's shared
// localStorage on a browser that counts it in characters and more on one that
// counts bytes; under it the draft stays the JSON every reader and every suite
// has always read, byte for byte.
const PACK_FROM = 20000;

// A packed draft read back into the plain form every reader expects. Throws
// on a damaged record, and the callers treat that as nothing to restore, never
// as an empty drawing: this tab does not adopt it, so its first write moves the
// record aside as a drawing it did not open (lib/othertab.js) instead of
// writing over it.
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

// The loop numbers only mean anything once loadedmetadata/decodeAudioData has
// run. Before that `trimEnd` is still its initial 0, and an autosave landing in
// that window used to persist a zero-length "loop" — which came back on re-add
// as the 0.5s minimum-loop clamp in applyPendingMusicSettings, and rendered as
// "Loop 0:00–0:00" on the pending card. While the duration is unknown we keep a
// previously saved loop for the same file if there is one, and otherwise write
// the name with null trim values so the load-time defaults apply instead of a
// bogus loop. (Flip doesn't need this: decodeForWaveform installs its 20s
// default BEFORE applying any saved meta, so a null never reaches the clamp.)
// The switch rides along, as Flip's musicMeta has always carried it: a track
// left off comes back off.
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

/* The pill itself — its five states, the wording, and the way out — is
   lib/autosavepill.js since v294, one owner for both editors. The Pad hands it
   the three facts only the Pad knows. Until v294 the Pad's copy said "Saved
   without media", did nothing when tapped, and with a pending record and no
   bytes reported plain green ("shouldn't they be unified?"). */
// A RESTORE IN FLIGHT IS NOT A LOSS (v315). The bytes come back from
// IndexedDB asynchronously, and the fresh autosave written 200 ms after a
// restore asked "is this pending file here yet?" -- on a slow phone, or with
// the store slow to answer, it was not, and the pill said "Media missing — tap
// to re-add" about a track that arrived a moment later. Reproduced with the
// store's get() delayed 800 ms. reAddMediaFromStore's missed() is the ONE place
// a restore raises that amber, as its own comment says; until it has answered,
// the file is on its way, not missing.
const _restoring = { photo: false, music: false };
const _restoreGen = { photo: -1, music: -1 };   // which restore set _restoring (reAddMediaFromStore)
/* IN HAND IS NOT MISSING (v317). The owner's iPhone, on reload: "Media
   missing" for a second, then the photo loads and the draft saves. The store
   HAD answered; the restore handed the file to the attach pipeline and stood
   down, and the pipeline was still decoding a large map image -- so for that
   moment nothing said "loading" and the pill said "lost". A file whose name is
   the draft's is on its way in, whatever stage it is at -- FOR A WHILE. A file
   whose decode fails never lands and never clears _mediaFile, so "in hand" is
   bounded by a decode window; past it, a file that is still not on the canvas
   is missing, and the pill is asked again when the window closes. */
const _DECODE_MS = 15000;
const _mediaAt = { photo: 0, music: 0 };
/* THE PHOTO'S SETTINGS WHILE ITS FILE DECODES (v317 review). A restore hands
   the file to the photo input, and the re-apply listener below takes
   pendingPhotoMeta off at once -- but the image is not on the canvas until the
   decode finishes, so an autosave in that gap wrote no photo at all, and a tab
   killed there came back without it. The settings wait here instead: autosave
   keeps writing them, the load applies them, and a file that never lands puts
   them back as pending when the window closes, card and amber and all. */
const _inFlight = { photo: null, onLoad: null, arming: null };
// The re-apply listener waits for the restored image's load; a decode that
// fails never fires it, and a later photo with the SAME name (phones call
// them all image.jpg) would then be dressed in the old one's settings.
function _dropStaleReapply() {
  if (_inFlight.onLoad && typeof photoBgImg !== 'undefined' && photoBgImg) {
    photoBgImg.removeEventListener('load', _inFlight.onLoad);
  }
  _inFlight.onLoad = null;
}
/* When the decode window closes, SAY so: a hidden pill has nothing to refine,
   so a file that never landed has to raise the amber itself. */
function _mediaAlarm() {
  if (_pendingMediaLost() || wrapLost()) showAutosaveStatus('saved-no-media');
  else _refreshMediaPill();
}
function _inHand(kind, meta) {
  // The file the editor is looking at now, else the one the drawing has.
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
// A photo or a track IS a draft (v294 audit, finding 1). The empty-state test
// below asked only about ink, so a session with media and no strokes was
// "nothing meaningful": never written, never offered back, and the bytes
// already in IndexedDB became orphans. Flip has always counted media.
function _mediaPresent() {
  return !!(photoAttached()
            || (audioEl && audioEl._fileName)
            || (typeof pendingPhotoMeta !== 'undefined' && pendingPhotoMeta)
            || (typeof pendingMusicMeta !== 'undefined' && pendingMusicMeta)
            // ...and media on its way back in (third review): a photo-only
            // document reloading is "empty" for the length of the decode, and
            // the empty branch of writeAutosave deleted it.
            || _inFlight.photo || _restoring.photo || _restoring.music
            // ...or waiting behind a pick the editor is still looking at.
            || (_picked.photo && _picked.photo.record) || (_picked.music && _picked.music.record));
}
if (window.SkriblAutosavePill) window.SkriblAutosavePill.configure({
  pending: _pendingMediaLost,
  open: () => {
    askStoreAgain(true);
    if (typeof refreshPendingCards === 'function') refreshPendingCards();
    if (typeof _padDrawerCtl !== 'undefined' && _padDrawerCtl) _padDrawerCtl.open(_pendingMusicLost() ? 'music' : 'photo');
  },
  // Only what is actually missing: a track still decoding keeps its loop and
  // crossfade when the photo beside it is dismissed (v317 review).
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

// THE NOTE NEAR THE LIMIT (the Pad plan, step 5): at 90% of what a post can
// hold, how many more minutes fit at this drawing's own pace, and at the limit,
// that it is all still saved here. lib/pointbudget.js decides when and says it;
// this says it after a save, where "Draft restored" is said, so "still saved
// here" is the save's own word. Flip's is the same note, counting pages.
// var, not const: hoisted, so a save reported before this line runs finds no note rather than throwing.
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
  // Over a host's page the drawing is kept for what it was opened for.
  if (window.SkriblKeep) { window.SkriblKeep.save(); return; }
  // Player mode is read-only — never mutate the editor's autosave.
  if (document.body.classList.contains('player-mode') || PAD_DRAFT_OFF) return;
  // "Open it" on a waiting drawing (lib/othertab.js) is reloading this page.
  if (padSlot && padSlot.frozen()) { durableRev = draftRev; return; }
  // What this page holds, said again at every save: one that is written, one that is refused, one of nothing.
  noteBytes();
  // Nothing meaningful on the canvas AND nothing undone to preserve → clear any
  // stale save. (Keep it when redo is pending, so undoing to blank then reloading
  // can still redo the undone strokes.) Words waiting in Text's box are
  // something on their way to it (wordsWaiting, above).
  if (!hasContent && strokes.length === 0 && redoStack.length === 0 && !_mediaPresent() && !wordsWaiting()) {
    try {
      // Two fences before an empty state may clear the slot:
      //   1. OWNERSHIP — this session must have written real work here first.
      //      Without it, an idle fresh tab's visibilitychange flush deleted
      //      the stored draft while the restore banner was still offering it.
      //      (Explicit discard is untouched: the banner's Discard button calls
      //      clearAutosave(), not this path.)
      //   2. LIVENESS — even an owning tab must not delete a record another
      //      tab wrote AFTER this page loaded; that is someone else's live
      //      draft, not a stale copy of ours.
      if (!sessionOwnedDraft) { durableRev = draftRev; return; }
      const raw = localStorage.getItem(AUTOSAVE_KEY);
      if (raw) {
        const rec = JSON.parse(raw);
        if (rec && rec.writerId && rec.writerId !== WRITER_ID &&
            rec.savedAt && rec.savedAt > PAGE_LOADED_AT) {
          durableRev = draftRev;  // our (empty) state needs nothing stored
          return;
        }
      }
      slotRemove(); durableRev = draftRev;
    } catch (e) {}
    return;
  }
  // Capture the revision BEFORE serializing: an edit landing between serialize
  // and the durableRev assignment must leave the draft marked not-durable.
  const rev = draftRev;
  try {
    // MAKE ROOM RATHER THAN GIVE UP. The origin's ~5MB is shared with Flip's
    // autosave and with every local save's payload, and a full store used to
    // mean the drawing in front of the user was simply not written -- for every
    // stroke, forever, however small the drawing.
    //
    // Two passes, cheapest first. SkriblPosted.reclaim() sweeps orphaned
    // payloads (unreachable: no tray entry can open them, so nothing is lost)
    // and only then evicts the OLDEST local save, which is destructive and is
    // why it is second and why it says so in the console. An old saved copy is
    // worth less than the work on screen.
    const payload = JSON.stringify(serializeAutosave());
    try {
      slotWrite(payload);
    } catch (quotaErr) {
      if (!window.SkriblPosted || !window.SkriblPosted.reclaim) throw quotaErr;
      const freed = window.SkriblPosted.reclaim(payload.length);
      if (!freed) throw quotaErr;
      console.warn('[skribl] storage was full — reclaimed',
                   Math.round(freed / 1024) + 'KB from saved Skribls to autosave this drawing');
      slotWrite(payload);   // still throws if it is not enough
    }
    durableRev = rev;
    sessionOwnedDraft = true;   // real work written: later empty = deliberate clear
    storeWrapBytes();     // the paper's bytes, if they have changed and are not on their way already
    bytesStillThere();
    askStoreAgain();      // ...and what the store still owes the drawing
    // A slot whose bytes failed to store gets another write with every save
    // (v294). The amber below is then a report on THIS save, not a verdict
    // carried from attach time.
    Object.keys(mediaDraft).forEach((kind) => { if (mediaDraft[kind] === 'failed' && _mediaFile[kind]) storeMediaBytes(kind); });
    const hasPhoto = !!(photoAttached()
                        || (typeof pendingPhotoMeta !== 'undefined' && pendingPhotoMeta)
                        || _inFlight.photo);
    const hasMusic = !!((audioEl && audioEl._fileName)
                        || (typeof pendingMusicMeta !== 'undefined' && pendingMusicMeta));
    // The amber pill used to be a designed limitation ("bytes never fit in
    // localStorage"). With IndexedDB holding the bytes it is a FAILURE signal:
    // media attached, and its store write failed or hasn't settled. When the
    // bytes are confirmed durable, the truthful pill is plain "Saved".
    // ...and amber too while a pending record has no bytes behind it: the
    // session has LOST that file, and a green light over a re-add card in a
    // shut drawer was the Pad's state until v294.
    // ...and a paper's bytes are media too: one that has not landed is not "Saved" (until Dec 25 only the console said).
    showAutosaveStatus(((hasPhoto || hasMusic || _wrapState !== 'none') && !mediaDurabilityOk()) || _pendingMediaLost() || wrapLost()
                       ? 'saved-no-media' : 'saved');
  } catch (e) {
    // Quota or private-mode failure — the pill says so, persistently, and
    // draftIsDurable() stays false, which is what arms the leave guard (for a
    // drawing just opened too: it counted as a change where it opened).
    //
    // TELL THE CONSOLE WHAT ACTUALLY HAPPENED. This catch covers the whole
    // expression, serializeAutosave() included, so a TypeError in there looked
    // identical to a full disk and a bug report of "autosave failed" could not
    // be told apart from "your browser is out of room". Names differ by engine
    // (QuotaExceededError on Chromium/Firefox, NS_ERROR_DOM_QUOTA_REACHED on
    // older Gecko, code 22) so the test is deliberately loose.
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

// Write NOW, synchronously, and report whether the draft is durable. Called
// before intentional navigation and on pagehide/visibilitychange — the 1.2s
// debounce is a batching convenience, and it must never be a loss window
// (review P0-2: draw a stroke, tap Flip inside 1.2s, work gone).
function flushPadDraft() {
  clearTimeout(autosaveTimer);
  if (window.SkriblKeep) return window.SkriblKeep.flush();
  // Nothing new since the last save, and the slot now holds another tab's
  // newer drawing: leave it the newest (lib/othertab.js, T1). This page's waits
  // beside it if nothing of it is there (ONE DRAWING IN TWO TABS).
  if (draftRev === durableRev && padSlot && padSlot.wouldMove()) { padSlot.aside(); return draftIsDurable(); }
  try { writeAutosave(); } catch (e) {}
  return draftIsDurable();
}

// Debounced: batch a flurry of edits into one write ~1.2s after activity stops.
function scheduleAutosave() {
  // Same triggers as ever, one new fact: something changed, so the draft on
  // disk no longer matches the document. draftRev is that fact as a number.
  draftRev++;
  if (window.SkriblKeep) window.SkriblKeep.changed();
  // A paper's bytes set out now, if this change was to them: the save that follows then finds them landed, and
  // names them (THE WRAP, above). Nothing is written when they are as they were.
  storeWrapBytes();
  clearTimeout(autosaveTimer);
  autosaveTimer = setTimeout(autosaveWhenLifted, 1200);
}

// NEVER WITH THE PEN DOWN (after v326, the owner's iPhone, T1: "If I draw back
// and fast on iPhone it stops and waits to catch up. Flip is fine. Saving
// pop?"). The timer starts at a lift, so it went off 1.2s later whether or not
// the next stroke had begun: the write and its Saved pill landed in the middle
// of that stroke, and the line stood still until they were done. A stroke in
// progress now puts the write off until the finger is up. A flush (pagehide,
// leaving for Flip) still writes at once: that path is about not losing work,
// and nothing is being drawn then.
function autosaveWhenLifted() {
  if (drawing) { autosaveTimer = setTimeout(autosaveWhenLifted, 250); return; }
  writeAutosave();
}

function clearAutosave() {
  clearTimeout(autosaveTimer);
  if (window.SkriblKeep) { window.SkriblKeep.changed(); window.SkriblKeep.save(); }
  if (PAD_DRAFT_OFF) durableRev = draftRev;
  else try { slotRemove(); durableRev = draftRev; } catch (e) {}
  // The draft is being deliberately discarded (posted, or cleared) — the
  // media bytes belong to it and go with it. UNLESS THE MEDIA IS STILL ON THE
  // PAGE (after v326, the Pad review): a post keeps the photo and the track
  // on screen, and the next drawing's autosave names them; with their bytes
  // gone, a reload said "Media missing" under a pill that had said Saved.
  // New Skribl removes the media before it gets here, so its bytes still go.
  // (Let go, not deleted: lib/othertab.js bytes(). Another tab that opened
  // this drawing may still hold them, and the sweep asks every copy and
  // every page first.)
  // ITS WRAP'S BYTES ARE NOT FORGOTTEN HERE: a wrap still on the sheet is the
  // next drawing's, whose copy names the same key, and until then this page
  // holds it (a paper still owed, its bytes not read yet, too: forgotten
  // here, its key was swept before the next drawing could name it). A wrap
  // that has gone is let go at the next change (storeWrapBytes).
  if (!PAD_DRAFT_OFF) sweepSoon();
  if (_mediaPresent()) return;
  if (!PAD_DRAFT_OFF) { letBytesGo('photo'); letBytesGo('music'); }
  mediaDraft.photo = 'none'; mediaDraft.music = 'none';
  _mediaFile.photo = null; _mediaFile.music = null;
  _mediaSeq.photo++; _mediaSeq.music++;   // a write still in flight no longer describes this session
}

function readAutosave() {
  try {
    const raw = localStorage.getItem(AUTOSAVE_KEY);
    if (!raw) return null;
    const data = unpackDraft(JSON.parse(raw));
    const hasDrawing = (data.strokes && data.strokes.length) || data.baseSnapshot;
    const hasMedia = (data.photoMeta && data.photoMeta.name) || (data.musicMeta && data.musicMeta.name);
    // ...or the words of one not begun yet (wordsWaiting): theirs to come back to.
    const hasWords = typeof data.text === 'string' && !!data.text;
    // ...or lines that were all undone (the developer audit of Dec 24, its
    // second): the writer keeps them so that Redo still has them after a
    // reload (writeAutosave: "Keep it when redo is pending"), and this
    // reader took a copy with nothing ON the canvas for no copy at all, so
    // undoing everything and reloading lost what one Undo fewer kept.
    const hasUndone = Array.isArray(data.redoStrokes) && data.redoStrokes.length > 0;
    return (hasDrawing || hasMedia || hasWords || hasUndone) ? data : null;
  } catch (e) {
    // Not silent: a draft that will not read is a drawing the person cannot
    // see. It is not adopted, so it is moved aside, never written over (above).
    console.error('[skribl] the saved drawing could not be read:', e);
    return null;
  }
}

// Reconstruct the per-stroke undo AND redo history for a restored drawing. The
// autosave persists the drawing plus the deepest undone state (the maximal stroke
// set) and how many strokes are currently applied — not the stacks themselves.
// Each rebuilt state is a stroke-boundary slice over the maximal set (pixel-less
// — see stateAt below), exactly the shape startDraw pushes live. States before
// the applied cut become the undo stack; states after it become the redo stack.
// Result — a restored Skribl undoes AND redoes stroke by stroke, identical to
// one edited this session. Undo is bounded to the last 30 (the in-session cap).
// Fully guarded: any failure falls back to the applied drawing with no history,
// never a broken stack.
//   maxStrokes/maxGroups — the maximal drawing (applied + undone strokes)
//   appliedCount         — how many strokes are currently on the canvas (prefix)
/* UNDO REACHES THE LINES IT CAME WITH (Edit post: the owner's "all yes, build
   it", Dec 9, its third answer: "Undo reaches the posted lines too, so a fixed
   mistake leaves the replay"). A drawing a host hands back to edit (compose
   mode's `load`: a post's drawing opened by Edit post, or Make's own drawing
   again) is laid in by loadSkribl, which keeps no history, so Undo stopped at
   what was loaded. Its history is built as a restored draft's is
   (rebuildHistoryForRestore, the editor's own depth of thirty lines): Undo
   takes a line out of the drawing, and so out of its replay, and Redo puts it
   back. editor_compose.js calls this once the drawing is in. */
function padUndoAfterLoad() {
  if (!strokeGroups.length) return;
  rebuildHistoryForRestore(strokes.slice(), strokeGroups.slice(), strokeGroups.length, !!preRecordSnapshot);
}
window.padUndoAfterLoad = padUndoAfterLoad;

function rebuildHistoryForRestore(maxStrokes, maxGroups, appliedCount, baseHasContent) {
  undoStack = [];
  redoStack = [];
  const total = maxGroups.length;
  appliedCount = Math.max(0, Math.min(appliedCount, total));
  // starts[k] = point index where stroke k begins; starts[total] = all points.
  const starts = [];
  let acc = 0;
  for (let k = 0; k <= total; k++) { starts.push(acc); if (k < total) acc += maxGroups[k]; }

  // States are PIXEL-LESS: {base + strokes} is the whole truth of a restored
  // drawing (renderPrefix below paints exactly that), so each state is two
  // array slices and a reference — no per-state render, no per-state
  // full-canvas snapshot. The old build rendered AND snapshotted every stroke
  // boundary: on a 1,000-stroke drawing that was 30 multi-MB canvases plus
  // 30 near-full repaints in one synchronous burst at restore time — the
  // owner's "it seemed fine until all of a sudden it just slowed down".
  // restoreHistoryState (app.js) repaints these states on undo/redo.
  //
  // ONE COPY, ON THE WAY (a floor under Undo, editor_draw.js): a busy drawing
  // is painted up to the deepest state its Undo reaches, the canvas kept there
  // as that state's floor, and the last strokes painted on it. The first Undo
  // after a reload then paints those few; it painted the whole drawing, 7 s
  // on the two-hour piece with the CPU 4x slower.
  // Split only where the first part lays its see-through ink as the whole
  // would (the layering budget counts the drawing it is handed), so the
  // picture is the one-paint picture exactly.
  const renderPrefix = (k) => clearAndRestore(() => {
    const at = starts[Math.max(0, k - 30)], deepest = undoStack[0], seq = restoreSeq;
    const all = maxStrokes.slice(0, starts[k]);
    if (at < PAD_KEEP_MIN_POINTS || at >= starts[k] || !deepest || deepest.strokes.length !== at
        || _padOverBudget(maxStrokes.slice(0, at)) !== _padOverBudget(all)) {
      padPaint(all);
      return;
    }
    padPaint(maxStrokes.slice(0, at), () => {
      if (seq !== restoreSeq) return;   // a newer paint has the canvas
      padFloorAt(deepest);
      padPaintAbove(maxStrokes.slice(at, starts[k]), all);
    });
  });
  // Each state keeps the recolours made by then (`n`, the points there were).
  // Its lines carry the colours they ended with, as every rebuilt state's
  // strokes always have; a later one is left out rather than kept for a
  // moment past the state's end, which a stroke drawn after an undo would
  // otherwise reach.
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
      // Undo: the state before each applied stroke = state(0)..state(appliedCount-1),
      // capped to the most recent 30.
      const undoFirst = Math.max(0, appliedCount - 30);
      for (let k = undoFirst; k < appliedCount; k++) undoStack.push(stateAt(k));
      // Redo: the undone future states = state(appliedCount+1)..state(total), pushed
      // deepest-first so pop() yields the next redo (appliedCount+1) first.
      for (let k = total; k > appliedCount; k--) redoStack.push(stateAt(k));
    } catch (e) {
      undoStack = [];
      redoStack = [];
    }
    // Leave the applied state on the canvas as the live drawing.
    renderPrefix(appliedCount);
    undoBtn.disabled = undoStack.length === 0;
    redoBtn.disabled = redoStack.length === 0;
  };

  // Warm the base-image cache once (async only on the first load), then build the
  // snapshots synchronously inside the callback.
  clearAndRestore(build);
}

/* The swatch for a RESTORED background. Both restore paths (a Skribl file,
   the autosave) compared data-bg to the stored colour exactly, so an
   upper-case hex lit no swatch, and a custom colour lit none and left the
   custom swatch without its colour (the pick-one census). Flip's setBg
   already did both; this is the same rule. */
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

/* THE PAPER, THE EDITOR'S HALF (the papers, A; app.js keeps bgGrain and lays
   it on the screen, which the link page does too). The drawer's Paper row
   (lib/grainrow.js): a pick is the drawing's paper. */
window._skriblGrainRow = window.SkriblGrainRow ? SkriblGrainRow.attach({
  ground: () => bgColor,
  pick: (id) => { bgGrain = id; layGrain(); penPaperRepaint(); scheduleAutosave(); }
}) : null;
// A PEN'S LINES MEET THE NEW PAPER (the pens on the papers, B; app.js penOn):
// a drawing with Ink or Pencil in it is painted again on the paper just
// picked, as the mock painted it again ("pick another paper to watch it paint
// itself again on that one"). Not mid-replay, and not over ink the strokes do
// not hold (unrecordedInk: it would be lost).
function penPaperRepaint() {
  if (playing || unrecordedInk || !strokes.some(p => p.pen)) return;
  clearAndRestore(() => padPaint(strokes));
}
// A paper nobody picked: a drawing opened, a new one, the original's under a
// draw-back (lib/drawback.js). The row says it.
function setCanvasGrain(id) {
  bgGrain = String(id || '');
  if (window._skriblGrainRow) _skriblGrainRow.show(bgGrain);
  layGrain();
}
// The ground as a drawing keeps it: its colour, and its paper when it is on one.
function savedBackground() { return bgGrain ? { color: bgColor, grain: bgGrain } : { color: bgColor }; }
// THE PAPER IN A PICTURE made from the drawing: 'under' after the ground's
// fill, 'over' after the ink, into `c` over w x h of its own units (a file, a
// video's frame, the card a post rests on: editor_export.js, editor_post.js).
// Nothing on Plain.
function grainInto(c, which, w, h) {
  if (!bgGrain || !window.SkriblGrain || !c) return;
  const lg = getCanvasLogicalSize();
  c.save();
  c.scale(w / lg.width, h / lg.height);
  SkriblGrain.draw(c, bgGrain, which, lg.width, lg.height, bgColor);
  c.restore();
}

/* A ground nobody picked: the theme's, for a new drawing (lib/canvasground.js).
   Its swatch is marked as a restored one is. */
function setCanvasGround(hex) {
  bgColor = hex;
  canvasWrap.style.backgroundColor = hex;
  markBgSwatch(hex);
  markGround();
}

// A DRAWING THAT COMES BACK WITHOUT ITS OWN SIZE -- an autosave written by a
// page older than canvasSize, say one still open in another tab -- goes on the
// canvas this window chose when every point fits, as it always did. When that
// would cut it off, it goes on the preset that holds it most closely
// (lib/canvassizes.js). The owner's iPhone, after a reload: Bloom, square, came
// back on the phone's 9:16 at 0.76, off to the right and its right side gone.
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

/* A LONG DRAWING OPENS WITHOUT A FREEZE (the posting mock's 2b: "Opening a
   long drawing in Pad stops freezing too"). Opening the two-hour piece held
   the page twice on a desk, about a second each: the paint, then the canvas
   growing to the screen a moment later and painting the whole drawing again;
   once on a phone, 1.5 s, and 6.2 s with the CPU 4x slower.

   ONE PAINT: growBeforePaint gives the bitmap the growth its new size asks
   for before anything is laid on it (the canvas is still empty, so growing
   costs nothing), where the timer grew it after the paint and painted again.

   IN SLICES: past PAD_SLICE_FROM points the paint is laid a slice a frame
   (paintStrokesStatic's `whole`, as the link page lays it). The first press
   or key anywhere on the page before the ink is whole lays the rest at once,
   in that press, before anything it does: a new take's base, the post's
   card, an export, an undo, all of them meet the whole drawing, never half
   of it. Under the threshold the paint is the one call it always was. */
const PAD_SLICE_FROM = 20000;
// `then`, when given, runs once the ink is whole, or once a newer paint has
// taken the canvas (it asks restoreSeq which).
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

/* A BLANK BASE IS NOT INK (the owner, Nov 6, after Undo all the way through
   a take: words and strokes "not recorded until I click record"). A take
   undone to nothing kept the blank canvas it began on as its base, saves wrote
   that base, and a restore read it as ink left out of any take, so an empty
   canvas came back as one the Pad thought was drawn on: no take armed on the
   first stroke, and a Record button over nothing. Saves leave such a base out
   now (serializeAutosave, captureCurrentFrame in app.js); one saved before is
   read here, from the autosave and from a file or saved draft (loadSkribl). A
   base with nothing on it, under no line, on a canvas with nothing drawn on it
   since, is no content, and the Pad is a fresh one. Any ink, in the base or
   drawn while it decoded, and the Pad is left as it is. */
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
    if (!blankPixels(img) || !blankPixels(drawingPixels())) return;   // ink: it stays
    hasContent = false;
    unrecordedInk = false;
    preRecordSnapshot = null;
    updateEmptyHint();
    updateClearVisibility();
  };
  img.src = src;
}

/* THE SITTINGS' TAKES (app.js `takes`), as a drawing is written: the editor's
   alone, so the link page, which loads app.js too, pays nothing for them. */
/* Takes as stored: each {at, from} a whole number, from ascending and inside
   the points there are, one per first point (the later of two at one point:
   an empty take that was continued). */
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
/* What the drawing holds now: the takes that laid down points still there
   (an undone take's go with its points). */
function liveTakes() { return cleanTakes(takes).filter(k => k.from < strokes.length); }
/* WHERE EACH SITTING BEGAN (round four's A, the owner's "Yes", Dec 13), for
   the Pad's own replay: the takes grouped as a post's line groups them
   (skribl/validation.py _payload_sittings: no more than half an hour from one
   take's end, its start and its last point's time, to the next one's start
   is one sitting; points from before the first take are one sitting more),
   each sitting after the first as the point it began at. */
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
  // The drawing's name, its pauses and its viewers' speed, as loadSkribl adopts
  // a post's (serializeAutosave says why).
  if (data.title && window.SkriblName) window.SkriblName.set(data.title);
  if (data.pauseMode) { setPauseMode(data.pauseMode); if (window._skriblSyncPauseSeg) window._skriblSyncPauseSeg(); }
  if (data.playSpeed) authorSpeed = data.playSpeed;
  authorLoop = data.playLoop === true;
  takes = cleanTakes(data.takes);   // when each take began (the sittings)
  // Its own canvas before anything is painted, as loadSkribl and Flip's restore
  // do, so every stroke lands where it was drawn. An autosave from before it
  // carried one keeps the size this window chose, unless that would cut the
  // drawing off (holdStrokes, below).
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
  bgGrain = grainOf(data.background);   // its paper (app.js), laid by markGround
  if (window._skriblGrainRow) _skriblGrainRow.show(bgGrain);
  markGround();
  strokes = (data.strokes || []).slice();
  strokeGroups = (data.strokeGroups || []).slice();
  recolors = Array.isArray(data.recolors) ? data.recolors.slice() : [];
  if (!(size && size.cssWidth > 0 && size.cssHeight > 0)) {
    // AN OLDER PAGE'S DRAFT holds no size, and the shape noted beside the
    // slot is this page's last save's, which the older page then saved over:
    // the canvas this window chose is a new drawing's, as it always was, not
    // that note's (lib/chromefit.js padShape, fresh). Then holdStrokes looks.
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
  // The autosave stores the *applied* strokes in strokes/strokeGroups and, if any
  // strokes were undone (redo pending), the *maximal* drawing in redoStrokes/
  // redoStrokeGroups. Rebuild both stacks around the applied cut so undo AND redo
  // survive the refresh.
  const hasRedo = !!(data.redoStrokes && data.redoStrokes.length);
  const maxStrokes = hasRedo ? data.redoStrokes.slice() : strokes.slice();
  const maxGroups = (hasRedo && data.redoStrokeGroups) ? data.redoStrokeGroups.slice() : strokeGroups.slice();
  const appliedCount = strokeGroups.length;   // strokes currently on canvas (a prefix of maximal)
  if (strokes.length || hasRedo) {
    preRecordSnapshot = data.baseSnapshot || null;
    unrecordedInk = false;   // the restored canvas is exactly base + strokes
    hasContent = strokes.length > 0 || !!preRecordSnapshot;
    // The pre-stroke base only counts as content if a photo was baked into it.
    rebuildHistoryForRestore(maxStrokes, maxGroups, appliedCount, !!(data.photoMeta && data.photoMeta.name));
  } else if (data.baseSnapshot) {
    // Base image with no strokes (e.g. a saved photo background): just draw it.
    // With preRecordSnapshot deliberately null, these pixels are exactly the
    // ink the stroke list can't rebuild — history states must carry snapshots
    // until the next fresh-take capture bakes them into a base.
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
    // v269 changed Post's posture: it ships in the header DISABLED from first
    // paint and every path that produces a postable take clears the flag. This
    // path predates that and only un-hid the button — which was the whole
    // reveal back when Post was hidden-until-take — so a restored drawing sat
    // behind a dimmed Post until the user recorded a NEW take on top of it.
    // Reported from the live demo the day v269 shipped.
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

  // Set pending media and show the placeholder cards with their saved settings.
  pendingMusicMeta = (data.musicMeta && data.musicMeta.name) ? data.musicMeta : null;
  pendingPhotoMeta = (data.photoMeta && data.photoMeta.name) ? data.photoMeta : null;
  refreshPendingCards();

  // The wrap, and the words typed for it, now that its lines and its name are in.
  bringWrapBack(data.wrap);
  wordsBack(data);

  // The bytes are asked for next (reAddMediaFromStore, below). The route amber
  // is shown by the store lookup when it MISSES, not here: shown at this
  // moment it was a false alarm flashed on every healthy restore (v294 audit,
  // finding 3), teaching the user to ignore the real one. "Draft restored" is
  // said by the boot below, once no question is showing.
}

/* KEPT WHILE IT IS DRAWN, OVER A HOST'S PAGE (lib/composekeep.js; loaded in
   compose mode alone). The drawing is written as the autosave above writes it,
   and laid in as a host lays one in (loadSkribl, saying nothing), so it comes
   up under every rule Edit drawing already has: finished, Keep drawing on its
   canvas, Undo reaching its lines. What was undone comes back as undone, as a
   reload of the Pad's own page brings it. A line the page went in the middle
   of is closed where it stopped. A photo or a song whose bytes did not come
   back is asked for again by its card in the drawer, as on that page.
   ANOTHER TAB'S, WAITING FOR THE SAME DOOR, is offered as the Pad's own page
   offers one (`later`, `keepShown`, `fresh`, `note`: lib/composekeep.js
   offer; lib/othertab.js keepLater, keepShown, wordsAway, the two editors'
   one way), and kept for later with its photo and its song, which that
   keeper holds. */
function keptAsSkribl(text, media) {
  const d = unpackDraft(JSON.parse(text)), pm = d.photoMeta, mm = d.musicMeta;
  const pts = d.strokes || [], groups = (d.strokeGroups || []).slice();
  const open = pts.length - groups.reduce((n, g) => n + g, 0);
  if (open > 0) groups.push(open);
  return { d, pts, groups, payload: {
    version: 2, schemaVersion: 2, playbackMode: 'replay', fps: null, title: d.title, canvasSize: d.canvasSize,
    pauseMode: d.pauseMode, playSpeed: d.playSpeed || 'auto', playLoop: d.playLoop, takes: d.takes,
    post: d.post,   // ...and the words typed for its post, not posted yet: Drafts lays them back (editor_menu.js load)
    // (The paper as the copy sets it, with the bytes it left out: wrapWhole.)
    wrap: media.wrap ? Object.assign({}, d.wrap, { paper: wrapWhole(d.wrap && d.wrap.paper, media.wrap) || JSON.parse(media.wrap), id: undefined }) : d.wrap,
    frames: [{ strokes: pts, strokeGroups: groups, baseSnapshot: d.baseSnapshot, background: d.background, recolors: d.recolors,
               photo: media.photo ? Object.assign({}, pm, { data: media.photo, id: undefined }) : null,
               music: media.music ? Object.assign({}, mm, { data: media.music, id: undefined }) : null }]
  } };
}
if (window.SkriblKeep) window.SkriblKeep.attach({
  editor: 'pad',
  empty: () => !hasContent && !strokes.length && !redoStack.length && !_mediaPresent() && !wordsWaiting(),
  busy: () => mediaBusy > 0,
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
    if (pm && !media.photo) pendingPhotoMeta = pm;
    if (mm && !media.music) pendingMusicMeta = mm;
    refreshPendingCards();
    wordsBack(d);
  }
});

// ---------- Autosave wiring ----------
(function initAutosave() {
  // Player mode is read-only: no restore prompt, no autosave triggers. Covers
  // both the Flask path player (SKRIBL_MODE==='player', no hash) and the local
  // #skribl=<id> hash player.
  if ((typeof window !== 'undefined' && window.SKRIBL_MODE === 'player') ||
      /^#skribl=/.test(location.hash || '')) return;
  // ONE RESTORE MODEL, AND IT IS FLIP'S (v294 audit, finding 5; owner:
  // "Restore is your recommendation"). The Pad used to ASK — a banner offering
  // "Unsaved drawing found / Discard / Restore" — while Flip applied its draft
  // at boot and said so with a chip. The asking had a reason: the Pad's
  // autosave held strokes but not media BYTES, so a silent restore would have
  // presented a partial drawing as the whole one. The bytes come back from
  // IndexedDB since v222, so the reason is gone, and what remained was two
  // editors that felt like two products on the one screen a returning user
  // sees first.
  //
  // So: the draft is applied, the toast says "Draft restored", and the media
  // follows from the store. Discarding is Clear all in the ⋯ menu, which
  // clears the canvas, the media and the autosave — the same thing the
  // banner's Discard did, in the place a person looks for it rather than in a
  // prompt they must answer before they can draw.
  //
  // OWNERSHIP: a restore claims the slot, exactly as the banner's Restore did
  // and as Flip's tryRestore() does. A later empty canvas is then a deliberate
  // clear rather than a fresh tab's flush, which is what the fence in
  // writeAutosave() protects.
  //
  // SAFE AT PARSE TIME: app.js calls resizeCanvas() synchronously while it
  // loads, so the canvas has its real size before this file runs.
  const saved = PAD_DRAFT_OFF ? null : readAutosave();
  if (saved) {
    restoreAutosave(saved);
    // A restored drawing already near the limit was told so before the reload.
    if (_lengthNote) _lengthNote.prime(SkriblPointBudget.padShare(strokes.length, strokeGroups.length));
    sessionOwnedDraft = true;
    if (padSlot) padSlot.adopt();   // this drawing is ours to write over now
    // Media bytes come back from IndexedDB by driving the SAME pipeline a
    // manual re-add uses: put the stored File on the real <input> and dispatch
    // a real change event. Validation, the drawer handlers, and the
    // pendingPhotoMeta/pendingMusicMeta settings-reapply wiring all run exactly
    // as if the user had picked the file — because as far as the app can tell,
    // they did. No second attach path to keep correct.
    reAddMediaFromStore('photo', 'photoInput', saved.photoMeta);
    reAddMediaFromStore('music', 'musicInput', saved.musicMeta);
    // Write a fresh autosave reflecting the restored state.
    setTimeout(writeAutosave, 200);
  }
  // A shape noted with no drawing to bring back (one left behind) is dropped,
  // so the next open lays out a new drawing's shape. A post box and the letter
  // sheet keep no draft, and leave the Pad's note alone.
  else if (!PAD_DRAFT_OFF && shapeNote) shapeNote.note('pad', null);
  // What no drawing names and nobody holds is taken away a little after the
  // page has opened (lib/othertab.js bytes()). Its own drawing's photo and
  // song are named by the copy it opened; its paper may be named by no key
  // at all, and while a copy says a paper so, no paper is taken (`loose`).
  // What this page holds is said with its first save, a moment on.
  sweepSoon();
  // The canvas shows, laid out early or not (_skribl_fit_boot.html; the early
  // script's own mark comes first): here, with a draft back in its own shape.
  document.documentElement.classList.add('skribl-fit');

  // ANOTHER TAB'S DRAWING IS WAITING (lib/othertab.js, T1): offered once the
  // newest has opened. "Keep for later" files it under Drafts whole: its
  // lines and ground, and its photo, its song and its paper, read by the keys
  // its copy names (`later`, below); one that cannot be filed whole stays
  // waiting. "Open it" keeps the drawing on screen in Drafts as Save draft
  // would, media and all (D2), unless something of it is still on its way
  // in: then it waits whole (padKeepShown).
  //
  // "Draft restored" is the offer's to say, once no question is showing: said
  // here at boot it sat on the question's words. The same words Flip says,
  // because it is the same event (v294 audit, finding 5). "Drawing restored"
  // belongs to Clear's undo, in app.js. And a draft on its way from the
  // Library (?draft=) says nothing of the autosave: that draft is what was
  // asked for, and the question about it may be showing (lib/savedrafts.js
  // ask), where "Draft restored" sat on its words too.
  const draftAsked = /[?&]draft=/.test(location.search);
  // ...and nothing is said of a copy that brought back only lines to Redo:
  // the canvas is blank, as it was left, and "Draft restored" over it would
  // say there was something to see.
  const onlyUndone = !!saved && !hasContent && !strokes.length && !_mediaPresent() && !wordsWaiting();
  // ...a photo or a track alone is a drawing begun too (the audit's
  // seventh: "Open it" over a photo with no line yet kept nothing of it,
  // and its bytes stayed in the store with nothing to open them).
  const shownNow = () => (hasContent || strokes.length || redoStack.length || wordsWaiting() || _mediaPresent()) ? serializeAutosave() : null;
  if (padSlot) padSlot.watch(shownNow);
  if (padSlot) padSlot.offer({
    restored: !!saved && !draftAsked && !onlyUndone,
    note: (words) => showToast(words, null),
    current: () => { const d = shownNow(); return d && JSON.stringify(d); },
    keep: () => padKeepShown(),
    fresh: () => window.SkriblOtherTab.wordsAway(),
    later: (text, at) => {
      /* THE WHOLE DRAWING, OR IT STAYS WAITING (the developer audit of Dec
         24, its sixth). This built a thin draft of its own: the lines, the
         ground and the wrap, and nothing of the name, the speed, the pauses,
         the loop, the sittings or the recolours; a photo and a song were
         dropped outright, and the waiting copy, the only whole one, was then
         removed. It is made as a drawing kept over a host's page is made
         (keptAsSkribl, above), which carries all of those.
         A PHOTO OR A SONG was another matter while their bytes were the
         store's one copy for every tab (pad:photo, pad:music) and nothing
         said whose they were: a waiting drawing that named one was not filed
         without it, and stayed waiting, whole, in the words there already are
         for that. It still does where its bytes cannot be had (below). */
      let k;
      try { k = keptAsSkribl(text, {}); } catch (e) { console.error('[skribl] a waiting drawing could not be read:', e); return false; }
      const STAYS = 'Couldn\u2019t keep it \u2014 it stays waiting', say = (w) => showToast(w, null);
      const pm = k.d.photoMeta, mm = k.d.musicMeta, wr = k.d.wrap, wants = [];
      if (pm && pm.name) wants.push(['photo', pm.id, pm.name]);
      if (mm && mm.name) wants.push(['music', mm.id, mm.name]);
      if (wr && wr.paper && wr.paper.left) wants.push(['wrap', wr.id, null]);
      if (!wants.length) return window.SkriblOtherTab.keepLater('pad', k.payload, at, k.d.text, say);
      /* WITH ITS OWN BYTES, NOW THAT THEY ARE ITS OWN (its fifth, above): read
         by the keys the waiting copy names, and filed whole. One from before
         ids names none, and whose the old one key's bytes are nothing says:
         it stays waiting, as it did. So does one whose bytes are not there. */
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

  // No draft to come back to is a new drawing: it starts on the theme's
  // ground, Paper in the light theme (lib/canvasground.js). A restored draft
  // kept its own above, and a backup or a post opened later brings its own.
  // While it is still blank, it follows the theme if that changes, and
  // Watercolor's Paper as that brush is picked and put down.
  if (window.SkriblCanvasGround) {
    if (!saved) setCanvasGround(window.SkriblCanvasGround.open());
    window.SkriblCanvasGround.follow({
      ground: () => bgColor,
      // A face's photo is a guide, never part of it (editor_face.js); words
      // typed and not yet written are on the canvas already (New Skribl's test).
      blank: () => !hasContent && !strokes.length && (!photoBg || !!window.SKRIBL_FACE) && !pendingPhotoMeta
        && !(window.SkriblText && window.SkriblText.words && window.SkriblText.words()),
      past: () => [...undoStack, ...redoStack, clearBackup],
      set: setCanvasGround
    });
    // "Undo clear" (app.js restoreClear) brings a drawing back on its ground too.
    const undoClear = document.getElementById('clearUndoBtn');
    let cleared = null;
    if (undoClear) {
      undoClear.addEventListener('click', () => { cleared = clearBackup; }, true);
      undoClear.addEventListener('click', () => window.SkriblCanvasGround.turned(null, cleared));
    }
  }

  // Triggers: schedule an autosave whenever the drawing meaningfully changes.
  // pointerup (v315): Pad draws on Pointer Events and prevents the pointerdown,
  // so a canvas mouseup never fires after a mouse stroke.
  canvas.addEventListener('pointerup', scheduleAutosave);
  // Authoring controls, absent from the player's template. bindEl() already
  // exists for exactly this and null-checks; these three predate it.
  bindEl('recordBtn', 'click', scheduleAutosave);
  bindEl('undoBtn', 'click', scheduleAutosave);
  bindEl('redoBtn', 'click', scheduleAutosave);
  bindEl('bgGroup', 'click', scheduleAutosave);
  customBgInput.addEventListener('input', scheduleAutosave);

  // Media triggers — so adding/adjusting music or photo is captured too.
  bindEl('musicInput', 'change', scheduleAutosave);
  bindEl('photoInput', 'change', scheduleAutosave);
  bindEl('musicRemove', 'click', scheduleAutosave);
  bindEl('photoRemove', 'click', scheduleAutosave);
  bindEl('photoOpacity', 'input', scheduleAutosave);
  bindEl('photoBlur', 'input', scheduleAutosave);
  // The loop's changes (its edges, nudges, Match Drawing Time, Crossfade and
  // the switch) save themselves: lib/musicdrawer.js calls this when each lands.
  // The strip's own mouseup and touchend here missed a drag let go past it.
  document.querySelectorAll('.photo-fit-btn').forEach(b => b.addEventListener('click', scheduleAutosave));
})();


// ---------- Media bytes: IndexedDB capture, removal, and restore ----------
// Bytes are written when the editor TAKES a picked file (padPickTaken), and
// written AGAIN on later saves while that write has failed (storeMediaBytes,
// above) — never on every autosave, which would be pure waste, and never for
// a file the store handed back under a key of its own, whose bytes came out
// of it a moment ago. (One back from the old one key is written once more,
// under a key of its own: ownKeyFor. One found gone is written again:
// bytesStillThere.) Capture-phase listeners see the File before any other
// handler can clear the input's value. A put that resolves marks the slot
// durable; one that rejects or hangs marks it failed, which keeps the amber
// pill up and arms the guard.

const _MEDIA_INPUTS = { photo: 'photoInput', music: 'musicInput' };
const _MEDIA_REMOVES = { photo: 'photoRemove', music: 'musicRemove' };
// Set by reAddMediaFromStore for the one change event it dispatches: the File
// on the input CAME FROM the store, so the slot is durable by definition and
// the attach pipeline's write is skipped. Until v294 a restore re-wrote a
// multi-megabyte blob that was already there — on a phone, the write that
// hangs — and sat amber for the deadline over a session that was fine.
const _fromStore = { photo: false, music: false };
const _storeId = { photo: null, music: null };   // ...and the key that File came back from (none: the old one key)
let _broughtBack = null;   // the record the store is putting back right now (reAddMediaFromStore), else null

function _refreshMediaPill() {
  // Only speak when a save has already spoken — this refines the pill the
  // last write showed, it never conjures one before the first save. An amber
  // you dismissed has spoken too (hidden, still .partial): when the bytes it
  // was about land, the green is news. It was always said by a second save;
  // since the save waits for the pen to lift (T1, after v326) the save that
  // retries the bytes is often the only one, so the landing says it.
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
    // Refused already, by an editor whose listener ran before this one: nothing was picked.
    if (_refusedFirst[kind] === file) { _refusedFirst[kind] = null; return; }
    // HELD ASIDE UNTIL THE EDITOR HAS LOOKED AT IT (A PICK IS THE DRAWING'S
    // ONCE THE EDITOR HAS TAKEN IT, above): nothing the drawing has is
    // touched here, and nothing is written.
    const c = { file: file, at: Date.now(), id: null, fromStore: false, record: null };
    if (_fromStore[kind]) { _fromStore[kind] = false; c.fromStore = true; c.id = _storeId[kind]; }
    // The drawing's record of a file that is not on the page as this comes: still on its way back in, or asked
    // for again. (Read here, before the re-apply listener below moves it.)
    if (kind === 'photo' && !photoAttached()) c.record = _inFlight.photo || (typeof pendingPhotoMeta !== 'undefined' ? pendingPhotoMeta : null) || null;
    if (kind === 'music' && !(audioEl && audioEl._fileName)) c.record = (typeof pendingMusicMeta !== 'undefined' ? pendingMusicMeta : null) || null;
    _picked[kind] = c;
    setTimeout(_mediaAlarm, _DECODE_MS + 50);   // the in-hand window closing is news
  }, true);  // capture: run even if a later handler clears the input
  const rm = document.getElementById(_MEDIA_REMOVES[kind]);
  if (rm) rm.addEventListener('click', () => {
    mediaDraft[kind] = 'none';
    _mediaFile[kind] = null;
    _picked[kind] = null;   // a file the editor was still looking at goes with it (the editor's own counter says so too)
    if (kind === 'photo') _inFlight.photo = null;   // removed, not waiting
    _mediaSeq[kind]++;   // a put still in flight is about a file that is gone
    // WRITE THE DRAFT FIRST, LET THE BYTES GO SECOND (v294 audit, finding 8).
    // The draft was rewritten by the 1.2 s debounce while the bytes went at
    // once, so a tab that died in that window came back offering a re-add card
    // for a file the user had removed. This listener is registered after
    // editor_music.js's and editor_photo.js's, so the media globals are
    // already cleared and the flush writes a record that names no file.
    // THE BYTES ARE LET GO, NOT DELETED (the audit's fifth): another tab that
    // opened this drawing may hold them still, and the sweep asks every copy
    // and every page. On a page that keeps no Pad draft there is nothing of
    // the Pad's to let go, and nothing is (EACH FILE'S OWN KEY, above).
    _mediaId[kind] = null;
    _mediaWas[kind] = null;
    flushPadDraft();
    letBytesGo(kind);
  });
});

/* THE BIN'S WAY BACK (editor_music.js putSongBack): a song the bin took and
   its Undo put back is the attached file again, its bytes back in the store,
   as when it was picked; the remove listener above had let them go. The file
   is asked for before that listener lets it go (padMediaFile). Without it (an
   opened draft's file still being read), the bytes are the song's own. */
function padMediaFile(kind) { return _mediaFile[kind]; }
function padMediaBack(kind, file, data, name) {
  if (PAD_DRAFT_OFF) return;
  const mine = ++_mediaSeq[kind];
  // Its bytes may have gone with the sweep the bin asked for: written again, under a key of their own.
  const back = (f) => { _mediaFile[kind] = f; _mediaAt[kind] = Date.now(); mediaDraft[kind] = 'none'; newBytesId(kind); storeMediaBytes(kind); };
  if (file) { back(file); return; }
  if (!data) return;
  fetch(data).then((r) => r.blob()).then((blob) => {
    if (mine !== _mediaSeq[kind]) return;   // removed or replaced again first
    back(new File([blob], name || 'Music from draft', { type: blob.type || '' }));
  }).catch((e) => { console.error('[skribl] ' + kind + ' bytes: could not read the song put back: ' + _errName(e)); });
}

function reAddMediaFromStore(kind, inputId, meta) {
  if (!meta || !meta.name) return;
  // Every way the bytes can fail to come back ends here: the pending record
  // stays, and the pill says so and is the route to the re-add card. This is
  // the ONE place the route amber is raised on restore.
  const missed = (why, none) => {
    _restoring[kind] = false;
    _missed[kind] = true;
    _none[kind] = !!none;
    console.error('[skribl] ' + kind + ' bytes: not restored from the store: ' + why);
    showAutosaveStatus('saved-no-media');
    if (!none) askLater();
  };
  if (!window.SkriblDraftStore) { missed('no store', true); return; }
  _restoring[kind] = true;
  // A document opened (or New Skribl) while this read was out owns the slot
  // now: a late answer must not put the previous session's file on it.
  const gen = _mediaSeq[kind];
  // ...and a superseded restore STANDS DOWN (fix review): left "restoring",
  // Save draft read the slot as busy and refused until the next document.
  // Only this restore's own flag: a newer one started since keeps its own.
  _restoreGen[kind] = gen;
  const standDown = () => { if (_restoreGen[kind] === gen) _restoring[kind] = false; };
  // ITS OWN KEY, which the copy names (the audit's fifth, above). A copy from
  // before ids names none: the old one key, or where that key's bytes were
  // moved to, by the same name (bytes().find); and the name check below is
  // all that says whose bytes those are, as it always was.
  if (!padBytes) { missed('no keeper', true); return; }
  padBytes.find('pad:' + kind, meta.id || null, meta.name).then((found) => {
    if (gen !== _mediaSeq[kind]) { standDown(); return; }
    const rec = found && found.rec;
    // The stored bytes must be THE file the metadata describes — a name
    // mismatch means the draft and the blob are from different sessions,
    // and re-attaching the wrong file is worse than the amber pill.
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
    _storeId[kind] = found.id || null;   // kept already, under the key it came back from: nothing is written again
    _broughtBack = meta;        // ...as it was left (a photo that was off comes back off: the re-apply below)
    input.dispatchEvent(new Event('change', { bubbles: true }));
    _fromStore[kind] = false;   // consumed by the capture listener above; never left armed
    _broughtBack = null;
    _restoring[kind] = false;   // handed to the attach pipeline, which says so itself from here
  }).catch((e) => { if (gen === _mediaSeq[kind]) missed(_errName(e)); else standDown(); });
}

// ---------- Re-add: settings back onto a file that comes back --------------
// Carved from app.js in v294 (PR 4b): the player downloads app.js and never
// re-adds anything, and this block — with the photo re-apply that v294, 5 made
// load-based — is what pushed the player's JavaScript past its ratchet. The
// music half re-applies in editor_music.js's loadedmetadata handler
// (applyPendingMusicSettings, app.js); this is the photo half and the cards'
// buttons. Globals it reads (pendingPhotoMeta, photoBgImg, photoFit,
// refreshPendingCards, the sliders) are app.js's, as before the move.
// Reapply saved media settings when the user re-adds a file after a restore.
if (typeof pendingMusicMeta !== 'undefined') {
  const musicInputEl = document.getElementById('musicInput');
  // Music trim reapply is handled in the main loadedmetadata handler
  // (applyPendingMusicSettings) to avoid a listener-timing race.

  const photoInputEl = document.getElementById('photoInput');
  // Absent on the player, which has no photo picker.
  if (photoInputEl) photoInputEl.addEventListener('change', () => {
    // A pick the editor has refused already (not a picture: it says so in this same turn, before this listener)
    // supersedes nothing. What it ended is put back where it is refused (padPickRefused).
    if (!_picked.photo) return;
    // Any new photo supersedes a restore still in flight, and its listener. Its record is kept with the pick
    // (`record`) until the editor has said whether it takes the file.
    _dropStaleReapply();
    if (_inFlight.photo) _inFlight.photo = null;
    if (!pendingPhotoMeta) return;
    const meta = pendingPhotoMeta;
    // Put back by the store, it comes back as it was left, off if it was off;
    // picked again by hand, it shows: the person has just chosen it.
    const asLeft = _broughtBack === meta;
    pendingPhotoMeta = null;
    _inFlight.photo = meta;
    // THIS PICK'S OWN (Dec 25, the second cold read). A record asked of the store a second time, after a pick for
    // it was refused, is the same record: the refused pick's fifteen seconds ran out on the photo that was still
    // opening, which was called missing and then landed as a new photo, its settings gone.
    const arming = _inFlight.arming = {};
    setTimeout(() => {
      if (_inFlight.photo !== meta || _inFlight.arming !== arming) return;   // applied, removed, reset, replaced, or asked for again
      _inFlight.photo = null;
      _dropStaleReapply();
      // Any photo on the canvas now -- this one, or another the person picked
      // meanwhile -- means there is nothing missing to report.
      if (photoAttached()) return;
      pendingPhotoMeta = meta;                       // it never landed: missing again
      refreshPendingCards();
      _mediaAlarm();
    }, _DECODE_MS);
    const pCard = document.getElementById('photoPending');
    if (pCard) pCard.hidden = true;
    photoUploadBtn.hidden = false;
    // The dot stays AMBER without this. Amber means "remembered but missing —
    // re-add it"; the user has just re-added it, so it must go green. This
    // path cleared the meta and the card by hand but never the dot's .pending
    // class, and refreshPendingCards is the only function that owns it.
    refreshPendingCards();
    // WHEN THE IMAGE LOADS, not 140 ms later. Attach is async — a decode
    // check, a FileReader, normalisation — and this listener runs on the change
    // event before any of it; a timer fired before the image was showing and
    // the saved fit, opacity, blur and zoom were dropped without a word (v294
    // audit, finding 4; the music side has always re-applied in
    // loadedmetadata). The name guard keeps a stale listener from dressing a
    // different photo if this attach was refused.
    const apply = () => {
      if (!photoBgImg || photoBgImg.style.display === 'none') return;
      if (_inFlight.photo === meta) _inFlight.photo = null;   // landed
      if (meta.fit) {
        photoFit = normalPhotoFit(meta.fit);
        const fitMap = { cover: 'cover', contain: 'contain', stretch: 'fill' };
        photoBgImg.style.objectFit = fitMap[photoFit] || 'cover';
        markPhotoFit(photoFit);   // the pill follows the class (lib/segslider.js)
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
      applyPhotoFilter();   // in the drawing's own pixels, once its zoom is known (lib/photofit.js)
      updateRepositionUI();
      // The file row says the fit this just brought back (editor_photo.js).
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

  // Pending card buttons: "Re-add" opens the file picker; "✕" dismisses.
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


// ---------- Flush on leave: the debounce is never a loss window ----------
// pagehide covers reload, tab close, and real navigation; visibilitychange
// covers mobile app-switch and the lifecycle states where pagehide is not
// guaranteed to run. Both are best-effort by nature — which is exactly why the
// IN-APP navigation path (the guard above and the Flip link) flushes
// explicitly and can still stop the user; these two are the net under it.
window.addEventListener('pagehide', () => { flushPadDraft(); });
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden') { flushPadDraft(); return; }
  // Back in sight, perhaps after days asleep: what this page holds is said again, and the store is asked for it
  // (bytesStillThere: at most once in half a minute of this page's own running clock).
  noteBytes();
  bytesStillThere();
  askStoreAgain(true);
});
// A drawer or a sheet opened: somebody may be going to see about it (lib/opensurfaces.js).
document.addEventListener('skribl:opened', () => askStoreAgain(true));

// Flip was a bare <a href>, so leaving Pad was a plain navigation with nothing
// in its way: one tap and an unposted drawing was gone. Deliberately NOT
// beforeunload — that fires on reload and tab-close too, where the browser
// shows its own untranslatable string and cannot say WHICH work is at risk.
(function guardFlipNavigation() {
  const flipBtn     = document.getElementById('flipBtn');
  const leaveSheet  = document.getElementById('leaveSheet');
  const leaveGo     = document.getElementById('leaveGo');
  const leaveCancel = document.getElementById('leaveCancel');
  if (!flipBtn || !leaveSheet || !leaveGo || !leaveCancel) return;

  // Guard what is ACTUALLY at risk — which is now a MEASURED fact, not an
  // inference from content type. History of this predicate, because each form
  // was wrong in a way the next one fixed:
  //   v1: recording || hasContent — fired on work that was never at risk, so
  //       people learned to dismiss it without reading.
  //   v2: photoBg || currentAudioBuffer — right while media bytes COULDN'T be
  //       stored, and wrong twice once they could: it kept warning after
  //       IndexedDB made media durable, and it stayed SILENT when localStorage
  //       itself was broken and the drawing was the thing at risk (external
  //       review #19: "navigation safety is keyed to 'media present', not to
  //       whether the current revision is actually durable").
  //   v3 (this): flush synchronously, then ask whether the flush left the
  //       draft durable. With working storage the guard never fires — the
  //       direction doc's intended end state. With broken storage it fires
  //       for exactly the work that would be lost.
  //   compose (v316): the Pad in a host's composer keeps no draft at all, so
  //       every drawing on the canvas is at risk when Flip Mode is chosen —
  //       and the sheet says so in those words, not the storage ones.
  //   kept (Dec 21): over a page that keeps it (lib/composekeep.js) the
  //       drawing waits for the Pad to come back, so nothing is at risk and
  //       nothing is asked; a host that keeps nothing asks as before.
  const atRisk = () => (PAD_DRAFT_OFF ? !!(hasContent || strokes.length) : true) && !flushPadDraft();
  if (PAD_DRAFT_OFF) {
    const t = document.getElementById('leaveSheetTitle'), bd = leaveSheet.querySelector('.leave-body');
    if (t) t.textContent = 'Switch to Flip?';
    if (bd) bd.textContent = 'Flip starts fresh. Anything you haven\u2019t added to your post yet will be lost.';
    leaveGo.textContent = 'Switch';
  }
  // A store write still in flight is not yet at risk and not yet safe: it gets
  // this long to land before the sheet is the answer (v294 audit, finding 6).
  // "Not durable" used to include 'saving', so the sheet opened for up to the
  // twelve-second deadline after every attach on a phone — a false alarm on
  // the common path, which teaches people to tap Leave unread.
  const GUARD_WAIT_MS = 1500;
  // (A paper's write in flight is not counted: the sheet opens at once for it, which is the careful side.)
  const writeInFlight = () => mediaDraft.photo === 'saving' || mediaDraft.music === 'saving';
  let released = false, waiting = false;   // `waiting`: a tap is polling an in-flight write
  const openSheet = () => {
    leaveSheet.hidden = false;
    const scrim = document.getElementById('leaveScrim');
    if (scrim) scrim.hidden = false;
    // The trap and the opener memory come from the shared utility; the
    // explicit focus that follows overrides its choice of first control,
    // because here the SAFE choice must be the one under the user's thumb
    // rather than whichever button the markup happens to list first.
    if (window.SkriblModal) window.SkriblModal.open(leaveSheet, flipBtn);
    leaveCancel.focus();   // focus the SAFE choice
  };
  const leave = () => { released = true; window.location.href = flipBtn.getAttribute('href'); };

  flipBtn.addEventListener('click', (e) => {
    if (released) return;
    // A SECOND TAP WHILE THE FIRST IS WAITING must not start a second decision:
    // the poll can still resolve to leave(), and it would then navigate out
    // from under the sheet this tap opened (v294 bug check).
    if (waiting) { e.preventDefault(); return; }
    if (!atRisk()) return;
    e.preventDefault();
    // Flip now lives IN the overflow menu, so that menu is open at this moment.
    // Leaving it up would stack the confirm on top of it.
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
  // Navigate directly rather than re-clicking the anchor: a synthetic click
  // re-enters this handler, and `released` is all that stops the loop.
  leaveGo.addEventListener('click', leave);
  leaveSheet.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { e.stopPropagation(); close(); }
  });
})();

// ---- What a draft IS, and saving it as a file (the sixth carve, after Wrap) ----
// serializeSkribl() and saveDraft() lived in app.js, which the player also
// loads, though the player never saves or posts a drawing. Wrap's moment
// (wrapAt) took the player past its byte budget (verify_player_isolation), so
// they came here, unchanged: every caller is the editor's (editor_post.js,
// editor_menu.js and this file), each running long after this script.
// Moved unchanged from app.js (the seventh carve): what the Pad's one frame
// holds now, for serializeSkribl below and the autosave.
function captureCurrentFrame(draft) {
  let baseSnapshot = null;
  try {
    if (hasContent && strokes.length === 0) baseSnapshot = drawingPixels().toDataURL();
    // The base under a take, only while the take has lines on it: an empty
    // canvas's is the blank it began on, and a restore read that as ink
    // (unwindEmptyTake, editor_draw.js).
    else if (preRecordSnapshot && strokes.length) baseSnapshot = preRecordSnapshot;
  } catch (e) { baseSnapshot = null; }
  // A track switched off stays in the draft, marked so, as Flip's does; a
  // post leaves it out (editor_post.js). Dropping it lost the song.
  const music = audioEl && audioEl._objectUrl
    ? { data: audioEl._draftData || null, name: audioEl._fileName || null, trimStart: trimStart, trimEnd: trimEnd, crossfadeMs: loopCrossfadeMs, tempo: musicTempo, cut: loopCutOnSilence, ...padFollowKept() }
    : null;
  if (music && !musicEnabled) music.enabled = false;
  const frame = {
    strokes: strokes.slice(),
    strokeGroups: strokeGroups.slice(),
    baseSnapshot: baseSnapshot,
    background: savedBackground(),
    // What shows; and, for the person's own copies alone (`draft`), a photo
    // that is switched off, marked so (photoAttached, above). A post is built
    // without `draft`: off stays out of it, as a track that is off does.
    photo: photoBgImg && photoBgImg._draftData && (photoBgImg.style.display !== 'none' || (draft && photoAttached()))
      ? { data: photoBgImg._draftData, name: photoBgImg._fileName || null, fit: photoFit, opacity: photoOpacityVal_, blur: photoBlur_, offset: { x: photoOffsetX, y: photoOffsetY }, zoom: photoZoom,
          ...(photoBgImg.style.display === 'none' ? { enabled: false } : {}) }
      : null,
    music: music
  };
  // Only a drawing with recolours carries the key (see `recolors`).
  if (recolors.length) frame.recolors = recolors.slice();
  return frame;
}

function serializeSkribl(opts) {
  // A frame captures the live drawing (base layer + recorded strokes + media).
  // Frame-format: the drawing lives under frames[] only — no legacy top-level
  // mirror — so the payload stays lean (no duplicated photo/audio blobs). Every
  // reader goes through normalizeSkribl(), which surfaces frame 0 on read.
  // `opts.draft`: one of the person's own copies (a draft, a file, Undo's), which keeps a photo that is off.
  const frame = captureCurrentFrame(!!(opts && opts.draft));
  return {
    version: 2,             // format marker: drawing lives under frames[]
    schemaVersion: 2,
    playbackMode: 'replay', // 1 frame ⇒ timed replay
    pauseMode: pauseMode,   // how idle gaps replay; see PAUSE_CAPS
    playSpeed: authorSpeed || 'auto',   // where a viewer starts; see lib/replayline.js fromPost
    // PLAYS, ON A LOOP (the Post sheet's pick, lib/postsheet.js): only when
    // picked, so Once is what every drawing without it already is.
    ...(authorLoop ? { playLoop: true } : {}),
    // What shows before Play: the moment (wrapAt) and the wrapping paper
    // (lib/wrappaper.js keep(): a ready-made one by name, one of yours by id,
    // a new one whole), so a draft reopens wrapped. A post sends the paper's
    // own words in its place (editor_post.js wrapPaperOut).
    ...((w) => (w.at || w.paper) ? { wrap: w } : {})({
      ...(wrapPoints() ? { at: wrapPoints() } : {}),
      ...(window.SkriblWrapPaper && window.SkriblWrapPaper.keep() ? { paper: window.SkriblWrapPaper.keep() } : {}) }),
    // WHEN EACH TAKE BEGAN (app.js `takes`, the sittings): a draft keeps
    // them; a post's server counts them and keeps only what they add up to.
    ...((k) => k.length ? { takes: k } : {})(liveTakes()),
    fps: null,              // replay Skribls don't use fps
    // The same rule Flip writes through — lib/pointwrite.js, so the two
    // surfaces cannot drift on how a point is spelled.
    frames: (window.SkriblPointWrite ? SkriblPointWrite.frames([frame]) : [frame]),
    draftId: 'draft_' + Date.now() + '_' + Math.random().toString(36).slice(2, 8),
    userId: null,               // server stamps this later
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
    title: currentSkriblTitle(),
    canvasSize: (() => {
      // The authored logical size (backing store in CSS px), NOT the fitted
      // display rect — otherwise a post made while rotated would record the
      // shrunken display size and the player would misplace the strokes.
      const lg = getCanvasLogicalSize();
      return { cssWidth: Math.round(lg.width), cssHeight: Math.round(lg.height), dpr: window.devicePixelRatio || 1 };
    })()
  };
}

function saveDraft() {
  // Real guard (not just the disabled menu item) so any caller is protected.
  if (mediaBusy > 0) {
    showToast('Preparing media — try again in a moment', menuBtn);
    return;
  }
  const draft = serializeSkribl({ draft: true });
  // A PLAIN DOWNLOAD, NOT JSON (owner, iPhone: Save a backup came out as
  // "blooby-card.skribl.json" in Safari's preview, "Open in...", instead of a
  // saved .skribl). Safari names a download after its type, so a JSON blob
  // gained ".json" and was shown rather than saved. The file is the same JSON
  // inside; Open a backup reads it whatever it is labelled. Flip's saveDraft too.
  const blob = new Blob([JSON.stringify(draft)], { type: 'application/octet-stream' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  // lib/nametab.js names it; without the lib, a fixed name, as the exports do.
  // The player loads this file, and a copy of the lib's slug here was its bytes.
  a.download = window.SkriblName ? window.SkriblName.filename(draft.title) : 'skribl.skribl';
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  showToast('Saved as a file', menuBtn);
}
