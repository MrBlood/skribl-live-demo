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
  const layer = document.getElementById('zoomLayer');
  if (!window.SkriblBloobSide || !window.SkriblBloob || !window.SkriblTextLook || !document.getElementById('sidePill') || !layer || !_padDrawerCtl) return;

  let held = 0, holding = 0;
  function hold(on) {
    clearInterval(holding); holding = 0;
    if (!recording) return;
    if (!on) return;
    held = Date.now() - startTime;
    holding = setInterval(() => { if (recording) startTime = Date.now() - held; else { clearInterval(holding); holding = 0; } }, 40);
  }

  /* THE PAPER'S SIZE (FUTURE.md 6az; the owner's "canvas size should be pickable or expandable too", and their yes to how, Dec 31). A PAPER THAT IS ITS WORDS' ALONE,
   * with nothing drawn on it, is as tall as they are, or as it was pulled or picked (lib/bloobside.js has the edge, and the shapes in Size). Its width never changes, in
   * the drawing's own units, so no letter does and no line breaks anywhere else: what moves is its lower edge. It stands at the top of its room, as wide as a 4:3 one
   * would be there. Opened to be written on (_skribl_words_first.html, a door of a host's) it is one from the start; draw a line on its other side and it keeps the
   * size it has. A blank canvas is made again at no cost, but not at every move of a finger: until the edge is let go of, only the frame follows it. */
  const sized = (() => {
    // WHOSE PAPER IT IS IS SAID WITH IT, never read off its size (an older drawing has an odd one of its own). And a page opened before its keeper could say so
    // (_skribl_bloob_keep.html; a site being updated) goes on as it was.
    const knows = typeof bloob.own === 'function';
    const first = knows && !!document.getElementById('bloobPaper'), calm = matchMedia('(prefers-reduced-motion: reduce)');
    let at = 0, run = null;      // (how tall, while a finger has its edge; the edge on its way)
    const on = () => knows && canvasArea.classList.contains('words-paper');
    const bare = () => !strokes.length && !unrecordedInk && !(typeof photoAttached === 'function' && photoAttached());
    const named = () => SkriblCanvasSizes.SIZES.find((p) => p.w === authoredW);
    const px = () => canvasWrap.clientWidth / authoredW;
    // (256px on a phone and 320 on a computer, as they were shown, said in the paper's own units, so that it is one height whatever screen it is opened on.)
    const LEAST = (w) => Math.round(w * (w < 612 ? .678 : .35));
    const wide = () => canvasArea.clientWidth - parseFloat(getComputedStyle(canvasArea).paddingLeft) * 2 >= 500;      // (a computer's or a tablet's room, and not a phone's)
    function begin(yes) { canvasArea.classList.toggle('words-paper', yes); window.skriblLeastTall = yes ? authoredW * .75 : 0; }
    function room() {
      const c = getComputedStyle(canvasArea), w = canvasArea.clientWidth - parseFloat(c.paddingLeft) - parseFloat(c.paddingRight), h = canvasArea.clientHeight - parseFloat(c.paddingTop) - parseFloat(c.paddingBottom);
      const k = Math.min(w / authoredW, h / (authoredW * .75));
      return { least: LEAST(authoredW), most: Math.round(Math.min(authoredW * 16 / 9, h / k)) };
    }
    function grow(h, smooth, then) {      // (`then`: it is there. Never before this has returned: the words ask for a line's room in the middle of being laid out.)
      const was = canvasWrap.offsetHeight;
      const side = Math.min(authoredW, authoredH);
      at = 0;
      establishEditorCanvas(authoredW, h); layoutEditorCanvas();
      bloob.resized(side / Math.min(authoredW, authoredH));
      if (run) { run.onfinish = null; run.cancel(); }
      run = null;
      if (!smooth || calm.matches || !canvasWrap.animate || was === canvasWrap.offsetHeight) return then && Promise.resolve().then(then);
      run = canvasWrap.animate([{ height: was + 'px' }, { height: canvasWrap.style.height }], { duration: 220, easing: 'cubic-bezier(.2, .85, .25, 1)' });
      run.onfinish = function () { run = null; if (then) then(); };
    }
    return {
      on, grow, first,
      // (In whole units, as it is asked for: its canvas says them by its own dots, a hair off.)
      size: () => { const p = named(); return on() ? { width: authoredW, height: at || authoredH, held: !!at, share: p ? Math.min(p.w, p.h) : Math.round(authoredW * .75) } : getCanvasLogicalSize(); },
      tall: () => (on() && bare() ? Object.assign(room(), { as: at ? 0 : bloob.grows() }) : null),
      pull: (h) => { at = h; canvasWrap.style.height = canvas.style.height = Math.round(h * px()) + 'px'; },
      moving: () => !!(at || run),
      // Words come to this paper, or a new one is begun on it (`anew`): whether it is theirs alone from here.
      // (One that was drawn on since keeps its size, and stands as it did.)
      begins: (b, anew) => {
        if (!knows) return;
        // (A new one is the width of the paper a phone draws on, or a computer, whatever this window would begin a drawing in: so a letter is as large on one as on the next.)
        if (anew) { authoredW = SkriblCanvasSizes.byId(wide() ? 'classic' : 'tall').w; bloob.grows(1); }
        // (Words alone, kept before they had a paper of their own and come back to by their own door: it is theirs, in the shape it has.)
        else if (b && first && bare() && !bloob.own()) bloob.grows(0);
        begin(!!anew || !!b && bloob.own());
        if (anew) grow(room().least); else layoutEditorCanvas();
      },
      // Turned back with not a word on it, it is a paper to draw on, in the shape a drawing is begun in here.
      back: () => { if (!on() || bloob.kept() || !bare()) return; begin(false); bloob.own(false); const p = SkriblChromeFit.padShape(canvasArea, true); if (p) { authoredW = p.w; grow(p.h, true); } }
    };
  })();
  window.SkriblSides = window.SkriblBloobSide({
    frame: canvasWrap, layer: layer,
    bar: document.querySelector('.header'), stage: canvasArea, dock: document.getElementById('toolBar'),
    mist: document.getElementById('canvasEmptyHint').getAttribute('data-mist'),
    places: () => ['penToolBtn', 'eraserToolBtn', 'shapeToolBtn', 'undoBtn', 'redoBtn', 'mediaOpenBtn'].map((id) => document.getElementById(id)),
    drawers: _padDrawerCtl, after: document.getElementById('txSheet'),
    play: { wrap: playWrap, button: playBtn, face: (on) => setPlayBtn(on) },
    // Watched as the drawing is: the speed picked for Play here (app.js replayChoice).
    rate: (ms) => (window.SkriblReplayLine ? SkriblReplayLine.rate(replayChoice, ms) : 1) || 1,
    size: sized.size, tall: sized.tall, grow: sized.grow, pull: sized.pull, grows: bloob.grows || (() => 0), sizing: sized.moving, begins: sized.begins,
    paper: () => bgColor,
    grain: () => bgGrain,
    // Its lines and its paint, as they stand (a replay has ended: may), and its photo as it lies.
    ink: (c) => {
      const s = getCanvasLogicalSize();
      if (PW.wc) PW.wc.draw(c);
      c.drawImage(canvas, 0, 0, s.width, s.height);
    },
    photo: (c, a) => { const s = getCanvasLogicalSize(); skriblPhotoInto(c, s.width, s.height, a); },
    may: () => {
      if (drawing) return false;                      // (a line under the finger: it is finished first)
      if (playing) stopPlayback();
      return true;
    },
    leaves: (to) => {
      if (to !== 'bloob') { sized.back(); return hold(false); }
      if (previewingLoop) stopLoopPreview();          // (its button goes away with the music drawer)
      if (pickingColor) stopPicking();
      if (typeof exitReposition === 'function') exitReposition();
      if (window._skriblClosePadTune) window._skriblClosePadTune();
      if (bloob.door && bloob.door()) SkriblSides.put(null, true);      // (a door of a host's that begins with words, pressed where nothing had been begun)
      bloob.side(true);
      hold(true);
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
  SkriblSides.put(bloob.kept(), sized.first && !bloob.kept() && !strokes.length);
  document.addEventListener('skribl:opened', () => bloob.rests());
})();
