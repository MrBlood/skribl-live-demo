// Flip-only: Flip's half of the paper's back (lib/bloobside.js has the other; the Pad's half is editor_bloob.js). ONE BLOOB FOR THE
// WHOLE FLIP, never one a page (the owner's yes to it drawn, Dec 27). What only Flip knows: its paper and its layer, its pages under it,
// its drawers, its Play, what has to end before the paper is turned over, and where the words are kept (flip.js, THE BLOOB).
// It comes after the page, with the rest of the words' side (_skribl_sides.html).
//
// THE PAGES STEP ASIDE WITH THE DRAWING, and their place under the paper stays theirs: nothing is laid out again for the words, so the paper is
// the same size in the same place on both sides, and the pages are there again as they were.
//
// LOAD ORDER: classic script reading globals flip.js declares. Never in a post's Flip, and never on the player.
(function () {
  'use strict';
  const tabs = document.getElementById('modeTab'), layer = document.getElementById('zoomLayer'), at = (q) => document.querySelector(q);
  if (!window.SkriblBloobSide || !window.SkriblBloob || !window.SkriblTextLook || !tabs || !layer || !tabs.classList.contains('mode-pair')) return;
  // Something under a finger is finished first: a line, a rub, a pinch, a page or a photo being dragged.
  const held = () => drawing || pinching || fieldActive || liquifying || selecting || moveDragging || reposActive || !!_rv;

  window.SkriblSides = window.SkriblBloobSide({
    frame: at('.flip-wrap'), layer: layer, tabs: tabs, along: [at('.strip-wrap')],
    bar: at('.header'), stage: at('.flip-stage'), dock: at('.flip-tools'),
    places: () => [...document.querySelectorAll('#toolGroup > .tool-btn, #undo, #redo, #mediaOpenBtn')],
    drawers: _flipDrawerCtl, after: document.getElementById('txSheet'),
    play: { wrap: document.getElementById('flipPlayWrap'), button: playBtn, face: (on) => setPlayFace(on) },
    // Watched as the pages are: at the speed picked for watching them here.
    rate: () => flipRate,
    size: () => ({ width: CW, height: CH }),
    paper: () => bgColor,
    grain: () => bgGrain,
    leaves: (to) => {
      if (held()) return false;
      if (to !== 'bloob') return true;
      if (playing) stop();
      if (previewingLoop) stopLoopPreview();
      if (picking) setPicking(false);
      if (moveMode) commitMove();      // (where the page's drawing was dragged to is where it is, as Done has it)
      if (reposMode) { reposMode = false; syncPhotoUI(); }
      closePageOps();
      if (tuneIsOpen()) setTune(false);
      hideCursors();
      bloobSide(true);
      return true;
    },
    turning: () => updateToolState(),      // (Play is lit where there is something to play on the side that is coming)
    turned: (to) => { if (to !== 'bloob') bloobSide(false); },
    changed: (b) => bloobTyped(b),
    rests: () => bloobRests(),
    full: (n) => chip('A Bloob holds ' + n.toLocaleString() + ' letters, and this one is full.'),
    hand: () => { flushFlipDraft(); window.location.href = document.getElementById('txSheet').getAttribute('data-hand'); },
    free: (t) => !!(window.SkriblCanvasZoom && window.SkriblCanvasZoom.ownsSpace(t))
  });
  SkriblSides.put(bloobKept());
  document.addEventListener('skribl:opened', () => bloobRests());
})();
