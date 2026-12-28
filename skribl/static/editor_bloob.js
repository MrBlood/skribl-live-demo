// Editor-only: the Pad's half of the paper's back (lib/bloobside.js has the other; Flip's half is flip_bloob.js).
// What only the Pad knows: its paper and its layer, its drawers, its Play and its take's clock. The words are kept by the page
// itself (_skribl_bloob_keep.html). It comes after the page, with the rest of the words' side (_skribl_sides.html).
//
// THE TAKE STANDS STILL WHILE THE WORDS ARE WRITTEN. Bloob pressed in the middle of a take leaves it recording, as putting
// the pen down does; but the time spent on the words is not the drawing's, and with Pauses on Keep it would be a hole in its
// replay. So the take's clock is held where it was, its readout with it, and goes on from there when the paper is turned back.
//
// LOAD ORDER: classic script reading globals app.js, editor_draw.js and editor_draft.js declare. Never on the player.
(function () {
  'use strict';
  const tabs = document.getElementById('modeTab'), layer = document.getElementById('zoomLayer');
  if (!window.SkriblBloobSide || !window.SkriblBloob || !window.SkriblTextLook || !tabs || !layer || !tabs.classList.contains('mode-pair') || !_padDrawerCtl) return;

  let held = 0, holding = 0;
  function hold(on) {
    clearInterval(holding); holding = 0;
    if (!recording) return;
    if (!on) return;
    held = Date.now() - startTime;
    holding = setInterval(() => { if (recording) startTime = Date.now() - held; else { clearInterval(holding); holding = 0; } }, 40);
  }

  window.SkriblSides = window.SkriblBloobSide({
    frame: canvasWrap, layer: layer, tabs: tabs,
    bar: document.querySelector('.header'), stage: canvasArea, dock: document.getElementById('toolBar'),
    places: () => ['penToolBtn', 'eraserToolBtn', 'shapeToolBtn', 'undoBtn', 'redoBtn', 'mediaOpenBtn'].map((id) => document.getElementById(id)),
    drawers: _padDrawerCtl, after: document.getElementById('txSheet'),
    play: { wrap: playWrap, button: playBtn, face: (on) => setPlayBtn(on) },
    // Watched as the drawing is: the speed picked for Play here (app.js replayChoice).
    rate: (ms) => (window.SkriblReplayLine ? SkriblReplayLine.rate(replayChoice, ms) : 1) || 1,
    size: getCanvasLogicalSize,
    paper: () => bgColor,
    grain: () => bgGrain,
    leaves: (to) => {
      if (drawing) return false;                      // (a line under the finger: it is finished first)
      if (to !== 'bloob') { hold(false); return true; }
      if (playing) stopPlayback();
      if (previewingLoop) stopLoopPreview();          // (its button goes away with the music drawer)
      if (pickingColor) stopPicking();
      if (typeof exitReposition === 'function') exitReposition();
      if (window._skriblClosePadTune) window._skriblClosePadTune();
      bloob.side(true);
      hold(true);
      return true;
    },
    turned: (to) => { if (to !== 'bloob') bloob.side(false); },
    changed: (b) => bloob.typed(b),
    rests: () => bloob.rests(),
    full: (n) => showToast('A Bloob holds ' + n.toLocaleString() + ' letters, and this one is full.', null),
    hand: (back) => {
      const at = document.getElementById('txSheet').getAttribute('data-hand');
      if (window.SkriblHandOver && window.SkriblHandOver.open(at, back)) return true;      // (in a post: over it, as Text goes there)
      flushPadDraft(); window.location.href = at;
      return false;
    },
    free: (t) => !!(window.SkriblCanvasZoom && window.SkriblCanvasZoom.ownsSpace(t))
  });
  SkriblSides.put(bloob.kept());
  document.addEventListener('skribl:opened', () => bloob.rests());
})();
