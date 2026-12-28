// Flip-only: Flip's half of the paper's back (lib/bloobside.js has the other; the Pad's half is editor_bloob.js). ONE BLOOB FOR THE
// WHOLE FLIP, never one a page (the owner's yes to it drawn, Dec 27). What only Flip knows: its paper and its layer, its pages under it,
// its drawers, its Play, and what has to end before the paper is turned over. The words are kept by the page itself
// (_skribl_bloob_keep.html). It comes after the page, with the rest of the words' side (_skribl_sides.html).
//
// THE PAGES STEP ASIDE WITH THE DRAWING, and their place under the paper stays theirs: nothing is laid out again for the words, so the paper is
// the same size in the same place on both sides, and the pages are there again as they were.
//
// LOAD ORDER: classic script reading globals flip.js declares. In a post's Flip only where its posts take the words, and never on the player.
(function () {
  'use strict';
  const layer = document.getElementById('zoomLayer'), at = (q) => document.querySelector(q);
  if (!window.SkriblBloobSide || !window.SkriblBloob || !window.SkriblTextLook || !document.getElementById('sidePill') || !layer) return;
  // Something under a finger is finished first: a line, a rub, a pinch, a page or a photo being dragged.
  const held = () => drawing || pinching || fieldActive || liquifying || selecting || moveDragging || reposActive || !!_rv;

  window.SkriblSides = window.SkriblBloobSide({
    frame: at('.flip-wrap'), layer: layer, along: [at('.strip-wrap')],
    bar: at('.header'), stage: at('.flip-stage'), dock: at('.flip-tools'),
    places: () => [...document.querySelectorAll('#toolGroup > .tool-btn, #undo, #redo, #mediaOpenBtn')],
    drawers: _flipDrawerCtl, after: document.getElementById('txSheet'),
    play: { wrap: document.getElementById('flipPlayWrap'), button: playBtn, face: (on) => setPlayFace(on) },
    // Watched as the pages are: at the speed picked for watching them here.
    rate: () => flipRate,
    size: () => ({ width: CW, height: CH }),
    paper: () => bgColor,
    grain: () => bgGrain,
    // The page you are on, as it is in a picture (none of the pages behind it), and the photo as it lies.
    ink: (c) => { _flipFile++; try { paintFrame(c, frame().strokes); } finally { _flipFile--; } },
    photo: (c, a) => { const had = photoOpacity; photoOpacity = had * a; try { drawPhoto(c); } finally { photoOpacity = had; } },
    may: () => { if (held()) return false; if (playing) stop(); return true; },
    leaves: (to) => {
      if (to !== 'bloob') return;
      if (previewingLoop) stopLoopPreview();
      if (moveMode) commitMove();      // (where the page's drawing was dragged to is where it is, as Done has it)
      if (reposMode) { reposMode = false; syncPhotoUI(); }
      if (tuneIsOpen()) setTune(false);
      bloob.side(true);
    },
    turning: () => updateToolState(),      // (Play is lit where there is something to play on the side that is coming)
    turned: (to) => { if (to !== 'bloob') bloob.side(false); },
    changed: (b) => bloob.typed(b),
    rests: () => bloob.rests(),
    full: (n) => chip('A Bloob holds ' + n.toLocaleString() + ' letters, and this one is full.'),
    hand: (back) => {
      const at = document.getElementById('txSheet').getAttribute('data-hand');
      if (window.SkriblHandOver && window.SkriblHandOver.open(at, back)) return true;      // (in a post: over it, as Text goes there)
      flushFlipDraft(); window.location.href = at;
      return false;
    },
    free: (t) => !!(window.SkriblCanvasZoom && window.SkriblCanvasZoom.ownsSpace(t))
  });
  SkriblSides.put(bloob.kept());
  document.addEventListener('skribl:opened', () => bloob.rests());
})();
