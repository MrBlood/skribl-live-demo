// Editor-only: the overflow menu, clear-all, sheet gestures, help drawer.
//
// Lifted VERBATIM out of app.js. The player has no menu button, no clear-all and
// no help drawer, but it was downloading this and RUNNING initClearAllMenu() and
// setupSheetGestures() on every shared link to attach handlers to elements it
// never paints.
//
// BOUNDARY. The obvious cut — the whole span from the "Overflow menu" comment to
// the next section — was WRONG: it swallowed initBrandFit(), whose inner fit()
// the player genuinely executes (the header brand collapses on the player too).
// Chrome's coverage profile reports function NAMES, so a nested fit() inside
// initBrandFit is indistinguishable from any other fit() until you look. The cut
// stops at 1784, before initBrandFit begins.
//
// The only name referenced from outside is closeMenu, and that call site already
// guards with `typeof closeMenu === 'function'` — so it is inert on the player
// rather than a thrown error.
//
// LOAD ORDER MATTERS: classic script, reads globals app.js declares. Keep it
// after app.js, and out of skribl_player.html.
// ---------- Overflow menu ----------
const menuBtn = document.getElementById('menuBtn');
const menuOverlay = document.getElementById('menuOverlay');
// The dialog node itself, at module scope. setupSheetGestures() below has
// its own local `sheet`; referencing that from openMenu/closeMenu would be
// a ReferenceError, so the focus calls need this binding.
const menuSheet = document.getElementById('menuSheet');
let menuCloseTimer = null;

function openMenu() {
  clearTimeout(menuCloseTimer);
  if (window.SkriblSheetSwipe) window.SkriblSheetSwipe.cancelSlide(menuSheet);   // reopened mid-close: from where it is
  updateClearVisibility();
  if (window.SkriblMenuPages) window.SkriblMenuPages.reset();   // every opening starts on the main page
  // Re-read the stored state on every open. It is shared with Flip and can be
  // changed in another tab, and a switch showing the opposite of what is
  // stored is worse than no switch.
  if (window._skriblSyncHintToggle) window._skriblSyncHintToggle();
  if (window._skriblSyncThemeToggle) window._skriblSyncThemeToggle();
  menuOverlay.hidden = false;
  if (menuBtn) menuBtn.setAttribute('aria-expanded', 'true');   // the popup contract (v292): the opener says so
  requestAnimationFrame(() => {
    menuOverlay.classList.add('open');
    // AFTER the unhide, or focus() lands on a hidden node and does nothing.
    // The sheet declares aria-modal="true" and until now did nothing about
    // focus at all — see lib/modalfocus.js.
    if (window.SkriblModal) window.SkriblModal.open(menuSheet, menuBtn);
  });
}

function closeMenu(instant) {
  menuOverlay.classList.remove('open');
  if (menuBtn) menuBtn.setAttribute('aria-expanded', 'false');
  clearTimeout(menuCloseTimer);
  // Return focus to whatever opened it. Before this, closing left focus
  // wherever it had been when the sheet appeared — usually nowhere.
  if (window.SkriblModal) window.SkriblModal.close(menuSheet);
  if (instant) {
    menuOverlay.hidden = true;   // dismiss with no slide (e.g. when opening another panel)
  } else {
    menuCloseTimer = setTimeout(() => { menuOverlay.hidden = true; }, 350);
  }
}

menuBtn.addEventListener('click', (e) => {
  e.stopPropagation();
  // A menu easing away is closed, so a second tap brings it back (as Flip's
  // and the page menus do, v317). The overlay stays unhidden for the slide.
  if (!menuOverlay.classList.contains('open')) openMenu(); else closeMenu();
});

menuOverlay.addEventListener('click', (e) => {
  // Close if the tap is not inside the sheet itself
  if (!e.target.closest('.menu-sheet')) closeMenu();
});

// Full reset for the overflow menu's "Clear all": the drawing AND the music,
// photo, and background all back to a fresh start. Reuses each item's existing
// removal (via its own control) so behavior can't drift from the single-item
// remove buttons. clearCanvas() intentionally keeps media, so we clear those
// explicitly here, then return the background to the default swatch.
// The drawers' bins ask before they remove (lib/pendingcards.js): a plain
// click() would only arm them. "New Skribl" has already asked, on its own
// two-tap arm, so it goes through removeNow -- the same control and every
// listener on it, past the question.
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
  // A new drawing starts on the theme's ground: Paper in the light theme
  // (lib/canvasground.js). Undo brings the old one back with the rest.
  bgColor = window.SkriblCanvasGround ? window.SkriblCanvasGround.start() : '#0d0f14';
  document.querySelectorAll('.bg-swatch').forEach(b => b.classList.toggle('active', b.dataset.bg === bgColor));
  canvasWrap.style.backgroundColor = bgColor;
  // ...on Plain (the papers, A); markGround lays it.
  bgGrain = '';
  if (window._skriblGrainRow) _skriblGrainRow.show('');
  if (typeof markGround === 'function') markGround();
  // ...with a paint in the brush, never clear water (lib/brushes.js fresh).
  if (window.SkriblPaintRow) SkriblPaintRow.fresh();
  // ...and plays once (the Post sheet's Plays), as every new drawing does.
  authorLoop = false;
  if (typeof clearAutosave === 'function') clearAutosave();
  document.dispatchEvent(new CustomEvent('skribl:new'));   // (its paper says "Draw anything" again: lib/handwords.js)
}

// Clear everything, then offer a one-tap way back. Snapshotting goes through the
// SAME serialize/apply pair the draft and autosave paths use (serializeSkribl /
// loadSkribl), so media returns too and there is no parallel restore logic.
// Skipped while mediaBusy > 0 — the same guard saveDraft() uses — because the
// snapshot would capture a half-loaded photo or track. New asks nobody to do
// without it: it is not pressed until they are in (initNewSkribl, below).
function clearAllWithUndo(again) {
  // A new Skribl is a new draft: the next Save must not overwrite the old one.
  const prevDraft = window.SkriblSavedDrafts ? window.SkriblSavedDrafts.forget() : null;
  let snap = null;
  if (mediaBusy === 0) {
    try { snap = serializeSkribl({ draft: true }); } catch (err) { snap = null; }
  }
  const owed = typeof padOwed === 'function' ? padOwed() : null;   // what the store still owed it (editor_draft.js)
  resetAll();
  const prevName = window.SkriblName && window.SkriblName.reset ? window.SkriblName.reset() : null;
  // ...and the words typed in Text's box, not yet written (lib/textwrite.js forget).
  const prevWords = window.SkriblText && window.SkriblText.forget ? window.SkriblText.forget() : '';
  const prevPost = padSheet() ? padSheet().forget() : null;   // ...and the Post sheet's title and caption
  if (!snap || !window.SkriblNewUndo) return;
  // The offer, its words and its Redo are lib/newundo.js's, Flip's too. Redo
  // is Start again (`again`, the new shape with it), or the clear alone.
  window.SkriblNewUndo.offer({
    say: (msg, action) => showToast(msg, null, action),
    undo: () => {
      loadSkribl(snap);
      if (owed) padOwedBack(owed);
      if (window.SkriblName) window.SkriblName.restore(prevName);   // its names come back with it
      if (prevWords && window.SkriblText) window.SkriblText.restore(prevWords);   // the words in Text's box
      if (prevPost) padSheet().typed(prevPost);   // and the Post sheet's
      if (window.SkriblSavedDrafts) window.SkriblSavedDrafts.resume(prevDraft);   // and its saved draft
    },
    redo: again || clearAllWithUndo
  });
}

// NEW SKRIBL, from its page in the ⋯ menu (owner, after v323; lib/menupages.js).
// The page is the question the two-tap arm used to ask: pick the shape, then
// Start. Undo brings the old drawing back, its shape with it (loadSkribl sets
// the canvas from the drawing). An empty canvas only takes the new shape.
(function initNewSkribl() {
  const item = document.getElementById('clearMenuItem');
  if (!item) return;
  item.addEventListener('click', () => {
    if (recording) { showToast('Tap Done to finish this take first', item); return; }
    // (A photo or a song still being read is in no snapshot, so there would be no Undo to bring anything back: it waits, as Save does.)
    if (mediaBusy > 0) { showToast('Preparing media \u2014 try again in a moment', item); return; }
    const want = window.SkriblMenuPages ? window.SkriblMenuPages.chosenSize() : null;
    const seg = want && document.querySelector('#canvasSeg button[data-size="' + want + '"]');
    const reshape = !!(seg && !seg.classList.contains('on'));
    // A photo, a track or a picked ground on its own is work too (after v326,
    // the Pad review: a photo alone met "Already a fresh one" and stayed),
    // as the drafts count it below and How it works promises.
    // ...and so are words typed in Text's box and not yet written (the
    // owner's iPhone, Nov 22: "Already a fresh one", the words still there).
    const work = hasContent || recorded || (typeof _mediaPresent === 'function' && _mediaPresent())
      || (window.SkriblCanvasGround && bgColor !== window.SkriblCanvasGround.start()) || !!bgGrain
      || !!(window.SkriblText && window.SkriblText.words && window.SkriblText.words())
      || !!(typeof bloob !== 'undefined' && (bloob.kept() || bloob.told()));      // ...and the words on its back, and those that said what the last one showed
    // Redo after an Undo is this Start again, the shape it picked included.
    // It kept the old drawing's shape, so a Redo was not the new drawing.
    const again = () => {
      clearAllWithUndo(again);
      if (seg && !seg.classList.contains('on')) seg.click();
    };
    if (work) clearAllWithUndo(again);
    closeMenu();
    if (reshape) seg.click();   // free now: the canvas is empty
    if (!work && !reshape) showToast('Already a fresh one');
  });
})();

// Name it as part of saving: the drawer opens with the current/auto name and
// its button reads "Save as a file", the ⋯ menu's own words (the owner: one
// name for the button that makes a .skribl file) — confirming runs the actual
// download. Named, because the Post sheet offers the same file when a drawing
// is too long to post.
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

// Swipe down or tap the grabber to close: lib/sheetswipe.js, the same gesture
// every bottom sheet has (v317). This sheet had its own, passive, so the page
// scrolled -- and at its top, reloaded -- under the finger doing the swipe.
(function setupSheetGestures() {
  const sheet = document.getElementById('menuSheet');
  if (!sheet || !window.SkriblSheetSwipe) return;
  window.SkriblSheetSwipe.attach(sheet, { handle: sheet.querySelector('.menu-handle'), close: closeMenu });
})();

// Close menu on Escape
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && !menuOverlay.hidden) closeMenu();
  if (e.key === 'Escape' && helpDrawer && !helpDrawer.hidden) closeHelpDrawer();

  // Undo / redo shortcuts (desktop). Ignore while typing in a field.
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

// A REPLAY ENDS FIRST, as Record ends it (after v326, the Pad review). The
// toolbar takes no pointer during a replay, but Ctrl+Z and Ctrl+Y reach these
// through the keyboard: the canvas jumped to the earlier drawing while the
// replay kept painting the old one over it, and undoing a one-stroke drawing
// took Play/Stop away with the replay still running, leaving its ink behind.
undoBtn.addEventListener('click', () => {
  if (undoStack.length === 0) return;
  if (playing) stopPlayback();
  if (pickingColor) stopPicking();   // the drawing under the lens is about to change
  const felt = window.SkriblTakeBack && SkriblTakeBack(-1);   // what goes is seen to go (lib/takeback.js, felt() below)
  redoStack.push(makeHistoryState());
  redoBtn.disabled = false;
  const prev = undoStack.pop();
  // Pixel states restore their snapshot; ordinary states repaint base +
  // strokes — see restoreHistoryState (app.js) for why both are exact. A
  // drawing the canvas held a moment ago comes back from its kept copy
  // instead (padUndoRestore, editor_draw.js), with no repaint, and one
  // further back from a floor under the history, with only the strokes
  // above it painted; else the repaint (padUndoRepaint) takes a floor.
  if (!padUndoRestore(prev)) padUndoRepaint(prev);
  strokes = prev.strokes.slice();
  strokeGroups = prev.strokeGroups.slice();
  recolors = (prev.recolors || []).slice();
  // A colour still running along a line ends where it was going: the drawing
  // under it has just changed (lib/recolor.js).
  if (window.SkriblPadRecolor) SkriblPadRecolor.settle();
  // A take undone to nothing ends there (unwindEmptyTake, editor_draw.js): an
  // empty canvas with nothing in its take is a fresh one. Before the sync, so
  // the header it lays out is the fresh Pad's.
  const restored = prev.hasContent === undefined ? strokes.length > 0 : prev.hasContent;
  if (recording && !strokes.length && !restored) unwindEmptyTake();
  syncStateAfterHistoryChange(restored);
  if (undoStack.length === 0) undoBtn.disabled = true;
  // What comes back is on the ground it was on, should Watercolor's Paper or the
  // theme have moved the blank canvas in between (lib/canvasground.js turned()).
  if (window.SkriblCanvasGround) window.SkriblCanvasGround.turned(redoStack[redoStack.length - 1], prev);
  if (felt) felt();
});

redoBtn.addEventListener('click', () => {
  if (redoStack.length === 0) return;
  if (playing) stopPlayback();   // as undo, above
  if (pickingColor) stopPicking();   // the drawing under the lens is about to change
  const felt = window.SkriblTakeBack && SkriblTakeBack(1);   // as undo, above
  undoStack.push(makeHistoryState());
  undoBtn.disabled = false;
  const next = redoStack.pop();
  // Same restore as undo — a kept copy, a floor, a pixel state or a repaint.
  if (!padUndoRestore(next)) padUndoRepaint(next);
  strokes = next.strokes.slice();
  strokeGroups = next.strokeGroups.slice();
  recolors = (next.recolors || []).slice();
  if (window.SkriblPadRecolor) SkriblPadRecolor.settle();   // as undo, above
  syncStateAfterHistoryChange(next.hasContent === undefined ? strokes.length > 0 : next.hasContent);
  if (redoStack.length === 0) redoBtn.disabled = true;
  if (window.SkriblCanvasGround) window.SkriblCanvasGround.turned(undoStack[undoStack.length - 1], next);   // as undo, above
  if (felt) felt();
});

const helpItem = document.getElementById('helpItem');     // "How it works" — moved into the ⋯ menu
const helpDrawer = document.getElementById('helpDrawer');
const helpClose = document.getElementById('helpClose');
const helpBackdrop = document.getElementById('helpBackdrop');

let helpCloseTimer = null;

/* HOW IT WORKS' OWN SCRIPTS COME ONCE THE PAGE IS UP (_skribl_vendor.html,
   skriblLoadHelp; Dec 23), so a first open does not wait for a drawer nobody
   opens before they can draw. Opened sooner than they are in, it opens as
   they arrive, so every part of it finds itself opened as it always was; and
   where they cannot come (no signal, and never fetched before) it opens all
   the same, its pages there to read. `now`: they were waited for. */
function openHelpDrawer(now) {
  if (now !== true && window.skriblLoadHelp && !window.SkriblHelpReady) {
    const open = () => openHelpDrawer(true);
    window.skriblLoadHelp().then(open, open);
    return;
  }
  clearTimeout(helpCloseTimer);
  document.documentElement.classList.add('help-open');   // lock page scroll (one scrollbar)
  helpDrawer.hidden = false;
  helpDrawer.classList.remove('closing');
  requestAnimationFrame(() => {
    helpDrawer.classList.add('open');
    // aria-modal="true" is declared on this node; this is the half that makes
    // it true. See lib/modalfocus.js.
    if (window.SkriblModal) window.SkriblModal.open(helpDrawer);
  });
}

if (helpItem) helpItem.addEventListener('click', () => { closeMenu(true); openHelpDrawer(); });

function closeHelpDrawer() {
  clearTimeout(helpCloseTimer);
  // WAS blur(). That does drop the lingering :focus-visible ring, and it also
  // drops focus on <body> — the user's place in the page is gone and the next
  // Tab starts from the top. Returning focus to the opener achieves the ring's
  // purpose (it moves off whatever had it) without the cost.
  if (window.SkriblModal) window.SkriblModal.close(helpDrawer);
  helpDrawer.classList.add('closing');
  helpDrawer.classList.remove('open');
  helpCloseTimer = setTimeout(() => {
    helpDrawer.hidden = true;
    helpDrawer.classList.remove('closing');
    document.documentElement.classList.remove('help-open');   // restore page scroll after it's gone
  }, 250);
}

helpClose.addEventListener('click', closeHelpDrawer);
helpBackdrop.addEventListener('click', closeHelpDrawer);

// Show the "Skribl Pad" wordmark whenever the header has room for it, and drop
// to logo-only when it doesn't (after a take, while recording, on tiny screens)
// — measured, not a fixed breakpoint, so it adapts to every state and width.


// Saved drafts (v316): ⋯ "Save draft" / "Open a draft…". lib/savedrafts.js owns
// the list and the storage; the Pad hands it its own serialise and load, the
// same pair a .skribl backup uses. A Flip draft opens in Flip, through the
// Flip Mode row's own link (so a composer session stays one).
document.addEventListener('DOMContentLoaded', function () {
  if (!window.SkriblSavedDrafts) return;
  window.SkriblSavedDrafts.init({
    kind: 'pad',
    // One of the person's own copies: it keeps a photo that is switched off (editor_draft.js photoAttached).
    // AND THE WORDS TYPED FOR A POST (Dec 25; the developer audit's twelfth, at Drafts' door): the title and the
    // caption on the Post sheet, not posted yet, are the drawing's they were typed for. They go to Drafts with it, by
    // Save, by "Open it" and by a draft opened over it, and are on the sheet again as it opens; a drawing opened from
    // there brings its own or none. Never in a post, nor in a file (lib/savedrafts.js saveFile).
    serialize: function () {
      var d = serializeSkribl({ draft: true }), w = padSheet() && padSheet().words();
      if (w) d.post = w;
      return bloob.always(d);   // (and what is on the back of the paper, none said as none)
    },
    load: function (d) {
      loadSkribl(d);
      if (padSheet()) { padSheet().forget(); padSheet().typed(d.post); }
    },
    // A photo or a track on its own is work too: a draft opened over it keeps
    // it in Drafts first, and it can be saved (v317 review).
    // ...and so is media still on its way: a pending record, a restore still
    // reading the store, a photo still decoding. Counting only what had landed
    // let a draft opened from the Library replace the autosaved photo mid-
    // restore without asking (v317 review).
    hasContent: function () {
      return !!(hasContent || (typeof strokes !== 'undefined' && strokes.length)
                || (typeof photoAttached === 'function' && photoAttached())
                || (audioEl && audioEl._fileName)
                || (typeof _mediaPresent === 'function' && _mediaPresent())
                || (typeof bloob !== 'undefined' && bloob.kept())      // (words on its back, before a line is drawn)
                || (typeof _inFlight !== 'undefined' && _inFlight.photo)
                || (typeof _restoring !== 'undefined' && (_restoring.photo || _restoring.music)));
    },
    // A photo or track still being read: its name is already the new file's
    // and its bytes are still the old one's (third review).
    // ...or the wrapping paper still being read back from the store (Dec 25:
    // Save draft in a reload's first moments filed the paper without its picture).
    busy: function () {
      return !!((typeof mediaBusy !== 'undefined' && mediaBusy > 0)
                || (typeof _inFlight !== 'undefined' && _inFlight.photo)
                // (...the first time it is asked for: one that did not come is asked for again behind everything,
                // and Save saves the drawing as it stands meanwhile, as it always has.)
                || (typeof _restoring !== 'undefined' && ((_restoring.photo && !_missed.photo) || (_restoring.music && !_missed.music)))
                || (typeof padWrap !== 'undefined' && !!padWrap.seeking() && !_missed.wrap));
    },
    // ...and media still on its way back from the store, or named by the
    // autosave and not yet put back: what Open it keeps over a Library draft
    // waits for it (lib/savedrafts.js keepFirst), so it is kept, not lost.
    pending: function () {
      return !!((typeof _restoring !== 'undefined' && (_restoring.photo || _restoring.music))
                || (typeof _inFlight !== 'undefined' && _inFlight.photo)
                || (typeof mediaBusy !== 'undefined' && mediaBusy > 0)
                || (typeof pendingPhotoMeta !== 'undefined' && pendingPhotoMeta)
                || (typeof pendingMusicMeta !== 'undefined' && pendingMusicMeta));
    },
    // The store has answered, and has no paper of this drawing's (editor_draft.js _none).
    gone: function () { return typeof _none !== 'undefined' && _none.wrap; },
    paperOwed: function () { return wrapOwed(); },
    // Something of the piece would be in no post: its words, where the posts made here take none (_skribl_bloob_keep.html). Released, it stays in the Studio too.
    unposted: function () { return typeof bloob !== 'undefined' && bloob.stays(); },
    thumbnail: function () { return bloob.small() || (window.skriblPreviewCanvas ? window.skriblPreviewCanvas() : document.getElementById('canvas')); },
    otherUrl: function () { var a = document.getElementById('flipBtn'); return a ? a.getAttribute('href') : null; },
    closeMenu: function () { if (typeof closeMenu === 'function') closeMenu(true); },
    toast: function (m) { showToast(m, document.getElementById('menuBtn')); }
  });
});

/* A MESSAGE ALREADY UP STEPS ASIDE WHEN SOMETHING OPENS OVER THE PAGE, as a
   tip does (lib/hints.js) and Flip's chip does (flip.js chip()). "Draft
   restored" was still up when Tune opened on a phone, on Tune's first row;
   on Flip, on its Speed buttons (main's verify_contrast after #782). Whatever
   just opened is what the person is looking at. lib/opensurfaces.js says
   when. Here, not in app.js: the player opens no sheet, and app.js is the
   player's to download (verify_player_isolation's ratchet).
   It fades the way it fades at the end of its hold (app.js still hides it
   then). A message said with the surface, in the same moment, is about it
   and stays: app.js puts .show on a message on the frame after it is said,
   so that frame brings it back, and nothing here has to tell the two apart.
   And an Undo in one that has stepped aside takes no taps it cannot be seen
   to take, over the sheet that just opened. */
document.addEventListener('skribl:opened', function () {
  var t = document.getElementById('toast');
  if (!t || t.hidden || !t.classList.contains('show')) return;
  t.classList.remove('show');
  requestAnimationFrame(function () {
    if (t.classList.contains('show')) return;   // said again as the surface opened: it stays
    t.querySelectorAll('.toast-action').forEach(function (b) { b.style.pointerEvents = 'none'; });
  });
});
