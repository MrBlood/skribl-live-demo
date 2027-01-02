// CSRF: echo the token the server issued. Empty when the deployment is
// unauthenticated, in which case no header is sent and nothing changes.
function skriblPostHeaders(){
  const h = {'Content-Type':'application/json'};
  if (window.SKRIBL_CSRF_TOKEN) { h['X-Skribl-CSRF'] = window.SKRIBL_CSRF_TOKEN; }
  return h;
}
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
const canvasWrap = document.querySelector('.canvas-wrap');
const canvasArea = document.querySelector('.canvas-area') || (canvasWrap && canvasWrap.parentElement);
const toolSlider = document.getElementById('toolSlider');

// Create eraser cursor early so setTool() can reference it safely
const eraserCursor = document.createElement('div');
eraserCursor.id = 'eraserCursor';
eraserCursor.style.cssText = `
  position: absolute;
  border: 2px solid rgba(255,255,255,0.6);
  border-radius: 50%;
  pointer-events: none;
  display: none;
  transform: translate(-50%, -50%);
  z-index: 10;
  box-shadow: 0 0 0 1px rgba(0,0,0,0.3);
`;
canvasWrap.appendChild(eraserCursor);

// A small badge that follows the pointer while the Shape tool is active, so the
// kind you are about to draw is visible at the point you are drawing it. The
// shape picker lives on the toolbar button, and once you have drawn a few and
// looked away there is otherwise nothing on screen saying whether the next drag
// makes a line, a rectangle or an oval.
const shapeCursor = document.createElement('div');
shapeCursor.id = 'shapeCursor';
shapeCursor.style.cssText = `
  position: absolute;
  pointer-events: none;
  display: none;
  transform: translate(14px, 14px);
  z-index: 11;
  opacity: .85;
`;
canvasWrap.appendChild(shapeCursor);

const _SHAPE_GLYPH = {
  line:    '<line x1="3" y1="15" x2="15" y2="3"/>',
  rect:    '<rect x="3" y="4.5" width="12" height="9" rx="1.5"/>',
  ellipse: '<ellipse cx="9" cy="9" rx="6.5" ry="5"/>',
  // A pentagon: enough sides to read as "polygon" at 18px, few enough that the
  // corners survive. The glyph is deliberately not redrawn per `sides` -- a
  // cursor that changes shape as a slider moves is noise under the hand.
  poly:    '<path d="M9 3l6 4.4-2.3 7H5.3L3 7.4z"/>'
};
function updateShapeCursor(x, y) {
  const kind = (typeof shapeKind !== 'undefined') ? shapeKind : 'line';
  shapeCursor.innerHTML =
    '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="#fff" ' +
    'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" ' +
    'style="filter:drop-shadow(0 1px 2px rgba(0,0,0,.8))">' +
    (_SHAPE_GLYPH[kind] || _SHAPE_GLYPH.line) + '</svg>';
  shapeCursor.style.left = x + 'px';
  shapeCursor.style.top = y + 'px';
}

// A new drawing's ground from the first frame: the theme's (lib/canvasground.js
// first, loaded before this file; Dec 20, the Pad came up black in the light
// theme until editor_draft.js gave it Paper). The player loads no canvasground,
// and a posted Skribl brings its own ground, so there it stays the dark canvas.
let bgColor = window.SkriblCanvasGround ? SkriblCanvasGround.first : '#0d0f14';
// THE PAPER (the papers, A: the owner's "All yes", Dec 14): the grain the
// drawing is on (lib/grain.js), '' for Plain, kept beside its colour as
// background.grain. Read as it was saved, so a paper this page does not know
// comes through a save untouched; layGrain() puts it on the screen. What only
// the editor does with it (the row, saving it, pictures) is editor_draft.js's:
// the link page loads this file too.
let bgGrain = '';
function grainOf(bg) { const g = bg && bg.grain; return typeof g === 'string' ? g.slice(0, 24) : ''; }
// THE PAPER ON THE SCREEN: its grain under the photo and the ink, the valleys'
// shadow over them, each a canvas of its own on the canvas's box (lib/grain.js
// makes them), for the paper, its colour and the drawing's own size. Every new
// ground runs it (markGround, which every one runs), and so does every
// re-fit, the editor's and the link page's. Declared here, before anything
// lays out the canvas.
function layGrain() {
  layWater();   // first: a drawing on Plain has its water too
  if (typeof padWaterKick === 'function') padWaterKick();   // the Pad's, on a new box or paper (editor_draw.js)
  if (!window.SkriblGrain) return;
  const lg = getCanvasLogicalSize();
  SkriblGrain.lay(canvas, bgGrain, lg.width, lg.height, bgColor);
}

// THE WATER (lib/watercolor.js; the owner's "All yes", Dec 16): watercolor's
// paint, a canvas of its own under the ink (lib/watercolor.js layer). `water`
// is whatever paints it now, the Pad's own as you draw or a replay's track as
// it plays, or null. Its code is lib/watercolor.js's, fetched only for a
// drawing that has some, so these are the hooks alone.
let water = null;
function layWater() { if (window.SkriblWatercolor) SkriblWatercolor.layer(canvas, water, getCanvasLogicalSize()); }
function drawWater() { if (window.SkriblWatercolor) SkriblWatercolor.paint(canvas, water, getCanvasLogicalSize()); }
// A replay's water (its track), for a drawing that has watercolor in it; the
// drawing's own size, whole, so the water's grid is the same on every page.
// Given the replay's timeline, on a helper thread where there is one (X3:
// lib/watercolor.js helper); a file's (no timeline) stays on this one, exact.
function waterFor(list, tl) {
  const W = window.SkriblWatercolor, lg = getCanvasLogicalSize(), o = { w: Math.round(lg.width), h: Math.round(lg.height), paper: bgGrain || '', ground: bgColor, rate: () => replayRate };
  return W && W.has(list) ? (tl && W.helper(list, o, tl)) || W.track(list, o) : null;
}
// THE BRUSH WAITS FOR THE PAINT (X3, the owner's yes, Dec 21): as far as a
// replay's clock may go this frame, its anchor moved on by what it waits
// (`on`); a replay whose song keeps the clock does not ask.
function waterHold(tl, ms, on) { const h = SkriblWatercolor.hold(tl, ms, replayRate); if (h < ms) on((ms - h) / replayRate); return h; }
function waterStep(tl, i, ms) { if (tl.water) { SkriblWatercolor.follow(tl, i, ms); drawWater(); } }
// After a replay's last point the water dries out; true once dry.
// A Flip's page's water in this player (lib/watercolor.js pageWater, pageDraws): its size, paper and ground.
function pageWo() { const s = getCanvasLogicalSize(); return { w: Math.round(s.width), h: Math.round(s.height), paper: bgGrain || '', ground: bgColor }; }
function waterEnd(tl) { if (!tl || !tl.water) return true; const d = SkriblWatercolor.finish(tl); drawWater(); return d; }

let photoBg = null;
let photoFit = 'cover';
let photoEnabled = true;   // Image on/off toggle
let musicEnabled = true;   // Music on/off toggle
let photoOpacityVal_ = 1;
let photoBlur_ = 0;
let photoOffsetX = 0.5, photoOffsetY = 0.5; // Fill-mode crop position (0..1 each)
let photoZoom = 1;                          // Fill-mode zoom multiplier (1..3)
let repositioning = false;                  // photo-drag mode; suspends drawing

// The canvas's logical drawing size (the coordinate space strokes replay in).
// In the editor this equals the CSS display size. In player mode the canvas is
// shrunk to fit the viewport (CSS size < authored size) while the backing store
// stays at authored size × dpr, so drawing/clearing/restoring must use the
// authored logical size — otherwise the base snapshot paints at the small
// display size while strokes replay at authored coords and they don't line up.
function getCanvasLogicalSize() {
  // Both editor and player now use a FIXED authored backing store and only scale
  // the CSS display size to fit (letterbox). The logical drawing space is always
  // the backing store over its ratio, so strokes / replay / clear never distort.
  const r = canvasRatio();
  return { width: canvas.width / r, height: canvas.height / r };
}

// THE CANVAS GROWS PAST THE SIZE IT WAS DRAWN AT, AND STAYS SHARP (the owner's
// B, "All yes"). Where the window has room, layoutEditorCanvas shows the
// drawing bigger than 1:1, and the bitmap behind it grows by the same factor,
// so every line is drawn again at that size instead of stretched. canvasGrowth
// is that factor, 1 until there is room (and always 1 in the player);
// canvasRatio() is the canvas's pixels per drawing unit, the one number the
// canvas, its stroke layers and everything that reads its pixels go by.
// The drawing does not change: its coordinates are the authored ones at any
// growth, and what leaves the canvas (files, posts, drafts, thumbnails, the
// base a new take starts from) is made at the drawing's own size times the
// screen's ratio, as it was before the canvas could grow (drawingPixels()).
//
// THE RATIO IS THE ONE THE BITMAP WAS MADE AT, not the screen's as it is now.
// A browser zoom, or the window moved to another screen, changes
// devicePixelRatio under a bitmap made at the old one; read live, the drawing
// space shrank or grew with it and every stroke landed away from the pen
// until a reload. The bitmap is made again at the new ratio when the layout
// next settles (wantCanvasGrowth below compares the two).
let canvasGrowth = 1;
let _canvasRatio = 0;   // set by establishEditorCanvas; the player's stays 0
function canvasRatio() { return _canvasRatio || (window.devicePixelRatio || 1) * canvasGrowth; }
// The bitmap never holds more than a phone at 3x already carries for the same
// drawing; past that the canvas still shows bigger, a little softer.
const CANVAS_RATIO_MAX = 3;
function drawingPixelSize() {
  const dpr = window.devicePixelRatio || 1;
  return { w: Math.round(authoredW * dpr), h: Math.round(authoredH * dpr), dpr: dpr };
}
// The canvas at the drawing's own size: the canvas itself whenever it is that
// size, so nothing that left it before the canvas could grow changes by a pixel.
function drawingPixels() {
  const px = drawingPixelSize();
  if (canvas.width === px.w && canvas.height === px.h) return canvas;
  const c = document.createElement('canvas');
  c.width = Math.max(1, px.w); c.height = Math.max(1, px.h);
  const x = c.getContext('2d');
  x.imageSmoothingQuality = 'high';
  x.drawImage(canvas, 0, 0, c.width, c.height);
  return c;
}

// The editor authors at a FIXED logical size (like the player) and scales the
// display to fit the available area, letterboxing when the viewport aspect
// differs — so rotating never stretches or reflows the drawing. The authored
// size is established once from the initial available area, or from a restored
// draft's canvasSize.
let authoredW = 0, authoredH = 0;
function establishEditorCanvas(w, h) {
  const r = _canvasRatio = (window.devicePixelRatio || 1) * canvasGrowth;
  authoredW = Math.max(1, Math.round(w));
  authoredH = Math.max(1, Math.round(h));
  canvas.width = Math.round(authoredW * r);
  canvas.height = Math.round(authoredH * r);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.scale(r, r);
}

// THE BITMAP FOLLOWS THE SIZE ON SCREEN, once the page is still. A new size
// clears a canvas, so the drawing is painted again from its strokes, the same
// identity every replay's end and every undo already rests on (the base plus
// paintStrokesStatic). It waits while a stroke, a replay, a pinch, a photo
// drag or a colour pick is under way, any of which holds pixels of its own,
// and for the window to stop changing size, so dragging a window's edge
// repaints once at the end rather than every frame; the size on screen
// follows the window at once, and the lines sharpen when it settles. Ink the
// strokes cannot rebuild (drawn outside a take) is carried over as pixels.
let _growWant = 1, _growTimer = 0, _grownOnce = false;
function canvasBusy() {
  return drawing || playing || pinching || repositioning || pickingColor
    || !!(window.SkriblSelectTool && SkriblSelectTool.hasSelection());
}
// Is the bitmap already the size this growth asks for, at the screen's ratio now?
function grownTo(g) {
  const r = (window.devicePixelRatio || 1) * g;
  return Math.round(authoredW * r) === canvas.width && Math.round(authoredH * r) === canvas.height;
}
function growCanvasNow(g) {
  const keep = unrecordedInk || !baseReadyNow();
  let old = null;
  if (keep && canvas.width && canvas.height) {
    old = document.createElement('canvas');
    old.width = canvas.width; old.height = canvas.height;
    old.getContext('2d').drawImage(canvas, 0, 0);
  }
  canvasGrowth = g;
  establishEditorCanvas(authoredW, authoredH);
  if (old) {
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(old, 0, 0, canvas.width, canvas.height);
    ctx.restore();
  } else if (strokes.length || preRecordSnapshot) {
    clearAndRestore(() => paintStrokesStatic(strokes));
  }
  layoutEditorCanvas();   // and the canvas takes the bitmap's own size (below)
}
function growCanvasWhenStill() {
  clearTimeout(_growTimer);
  _growTimer = 0;
  if (grownTo(_growWant)) return;
  if (canvasBusy()) { _growTimer = setTimeout(growCanvasWhenStill, 250); return; }
  _grownOnce = true;
  growCanvasNow(_growWant);
}
// Asked by every layout. Through a timer even the first time: the first layout
// runs while this file is still loading, before the state canvasBusy() reads
// exists, and a page that has just opened has nothing to wait for.
function wantCanvasGrowth(g) {
  _growWant = g;
  clearTimeout(_growTimer);
  _growTimer = 0;
  if (grownTo(g)) return;
  _growTimer = setTimeout(growCanvasWhenStill, _grownOnce ? 150 : 0);
}

// Fit the fixed authored size into the available area with ONE uniform scale
// (aspect locked) and center it via .canvas-area. Past 1:1 the bitmap grows to
// match (above); below it the display shrinks and the bitmap stays. Either way
// this never clears the canvas on its own or distorts the drawing — rotating
// just re-fits the display.
//
// NEVER IN A PLAYER, asked here where the work is rather than by each caller
// (a turn of the phone, a new screen ratio and a load each asked; a growth
// did not): a player sizes its own canvas, and this fit, run in one, measures
// a .canvas-area the player does not lay out and sets the canvas to 1 x 1.
function layoutEditorCanvas() {
  if (!authoredW || !authoredH || document.body.classList.contains('player-mode')) return;
  if (window._skriblFullFit?.()) return;   // full screen lays it out (editor_draw.js)
  const areaEl = canvasArea || canvasWrap.parentElement || canvasWrap;
  // The row reaches past the column on a wide window (lib/chromefit.js), and
  // that is the room measured below.
  if (canvasArea && window.SkriblChromeFit && SkriblChromeFit.span) SkriblChromeFit.span(canvasArea);
  // MEASURED WITH THE DRAWING OUT OF THE WAY. Once the page outgrows the
  // window the area is as tall as what is in it, so a fitted canvas propped
  // the area up at its own height and a narrower or shorter window could not
  // shrink it: zoomed to 150% without a reload, the dock went 102px past the
  // bottom of the screen (L3). The size set below is the only one painted.
  canvasWrap.style.height = '0px';
  // As if no drawer were open below the dock (editor_bar.js, drawersAside).
  const aside = window._skriblDrawersAside ? _skriblDrawersAside() : null;
  const area = areaEl.getBoundingClientRect();
  // Subtract the padding. getBoundingClientRect() reports the BORDER box, so
  // the breathing room .canvas-area reserves was being handed straight back to
  // the canvas and the drawing still touched the column edge.
  const cs = getComputedStyle(areaEl);
  const padX = parseFloat(cs.paddingLeft || 0) + parseFloat(cs.paddingRight || 0);
  const padY = parseFloat(cs.paddingTop || 0) + parseFloat(cs.paddingBottom || 0);
  if (aside) aside.back();
  const availW = Math.max(1, area.width - padX);
  const availH = Math.max(1, area.height - padY + (aside ? aside.h : 0));
  // Not capped at 1 any more. It was, because canvas.width was authoredW x dpr
  // and any scale above 1 stretched a fixed bitmap and softened every line
  // (Flip allowed 1.4 and was visibly softer than Pad for the same drawing).
  // Now the bitmap grows with the scale, so past 1:1 the lines are drawn
  // again at the new size, up to CANVAS_RATIO_MAX. (A paper that is its words' alone is as wide as a 4:3 one: editor_bloob.js, THE PAPER'S SIZE.)
  const scale = Math.min(availW / authoredW, availH / Math.max(authoredH, window.skriblLeastTall || 0));
  const dpr = window.devicePixelRatio || 1;
  const g = Math.max(1, Math.min(scale, CANVAS_RATIO_MAX / dpr));
  wantCanvasGrowth(g);
  // Grown to what shows, the canvas then takes its bitmap's own size, so the
  // screen shows it pixel for pixel: each rounded on its own, the two were a
  // pixel apart at 1.25x and 2x, and the screen resampled the whole drawing.
  // (Up to the page's 1/64px, so a 1.25x screen gets the whole pixel too. Not a words' paper with nothing drawn on it: there is no line to be sharp, and it stays put.)
  const own = g > 1 && g === scale && grownTo(g) && !(window.skriblLeastTall && !strokes.length);
  const css = (px) => Math.ceil(px / dpr * 64) / 64;
  const dispW = own ? css(canvas.width) : Math.round(authoredW * scale);
  const dispH = own ? css(canvas.height) : Math.round(authoredH * scale);
  canvasWrap.style.width = dispW + 'px';
  canvasWrap.style.height = dispH + 'px';
  canvas.style.width = dispW + 'px';
  canvas.style.height = dispH + 'px';
  canvas.style.minHeight = '0';
  canvasWrap.style.backgroundColor = bgColor;
  if (window._skriblSyncPadGrid) window._skriblSyncPadGrid();  // no-op in player
  layGrain();
}

function resizeCanvas() {
  // Player mode sizes its canvas from the authored dimensions itself. So does
  // the Pad's own player (a #skribl=<id> post kept on this device), which is
  // this page: the call below runs before initPlayer marks it, and sized as the
  // editor it was, its canvas was then grown twice in player mode, the drawing
  // painted three times over, and on a desk laid out to 1 x 1, the editor's
  // fit measuring a .canvas-area the player does not lay out (display: contents).
  if (document.body.classList.contains('player-mode') || /^#skribl=/.test(location.hash)) return;
  // Establish the authored space once, from the initial available area. After
  // that only the DISPLAY is re-fit on resize/rotate — the backing store (and
  // therefore the drawing and every stroke coordinate) stays fixed, so rotating
  // letterboxes instead of stretching. A restored draft re-establishes it from
  // its own canvasSize (see loadSkribl).
  if (!authoredW || !authoredH) {
    // A PRESET, not the viewport. This took whatever getBoundingClientRect()
    // returned on first load, so a drawing's shape depended on how wide the
    // browser window happened to be — different on phone and desktop, different
    // between two people drawing the same thing, and never anything the user
    // chose. A restored draft still re-establishes from its own canvasSize
    // (loadSkribl), so nothing already drawn changes shape.
    //
    // WHICH preset, though, follows the device: bestFor() picks the one that
    // displays largest in the band between header and toolbar, so a portrait
    // phone starts 9:16 instead of a 4:3 letterbox floating in dead space.
    // Still a preset — two people on the same kind of screen get the same
    // shape — and the Canvas picker can change it while the canvas is empty.
    //
    // Against the column, not the page the row may reach across, so a new
    // drawing starts in the shape it always did; but a touch screen held
    // upright starts square whenever the square fits the whole row (the
    // owner's A, after the tablet mock: an iPad's column is just short of
    // it). One rule for both editors: lib/chromefit.js startShape, out of
    // this file, which the link player loads. A degenerate band (display:none
    // boot states, tests without CSS) keeps the classic default rather than
    // trusting a 0x0 measurement.
    //
    // A DRAFT YOU COME BACK TO starts in its own shape, noted beside it, as
    // the page laid it out before it painted (_skribl_fit_early.html): the
    // restore (editor_draft.js) is a later script, and on a slower phone a
    // frame was drawn between the two, showing a new drawing's shape for a
    // moment (the calm open, part 2). Both in lib/chromefit.js padShape.
    const t = window.SkriblCanvasSizes, fit = window.SkriblChromeFit;
    let d = t ? t.DEFAULT : null;
    if (fit && fit.padShape) d = fit.padShape(canvasArea || canvasWrap.parentElement || canvasWrap) || d;
    if (d) establishEditorCanvas(d.w, d.h);
    else {
      const area = (canvasArea || canvasWrap.parentElement || canvasWrap).getBoundingClientRect();
      establishEditorCanvas(area.width || 320, area.height || 320);
    }
    if (typeof window.syncCanvasSeg === 'function') window.syncCanvasSeg();
  }
  layoutEditorCanvas();
}
resizeCanvas();
window.addEventListener('resize', () => {
  resizeCanvas();
  /* A CALL TO updateTabSlider STOOD HERE and its function did not. v311 took
     out the tab-slider block as dead and left this caller behind, so every
     resize threw `updateTabSlider is not defined` -- and a throw here ABORTS
     the rest of this handler, which is the part that mattered: the photo-fit
     slider and initToolSlider() below never ran again after any resize.
     Found by verify_player_isolation's "no page errors on the player", which
     is why that row reads page errors rather than asserting a behaviour.
     (The photo-fit pill it re-placed is lib/segslider.js's now, like every
     pill: that module watches its own resize.) */
  initToolSlider();
});
// Some mobile browsers fire orientationchange without a paired resize; re-fit the
// letterbox display (backing store untouched, so the drawing is preserved).
window.addEventListener('orientationchange', () => layoutEditorCanvas());
// The screen's ratio can change with no resize at all (a window dragged to a
// sharper screen, a zoom that leaves the layout as it was). The bitmap was
// made at the old one, so the layout is asked again and the canvas is made at
// the new ratio once the page is still (wantCanvasGrowth).
(function watchScreenRatio() {
  if (!window.matchMedia) return;
  const mq = window.matchMedia('(resolution: ' + (window.devicePixelRatio || 1) + 'dppx)');
  const on = () => {
    if (mq.removeEventListener) mq.removeEventListener('change', on); else if (mq.removeListener) mq.removeListener(on);
    layoutEditorCanvas();
    watchScreenRatio();
  };
  if (mq.addEventListener) mq.addEventListener('change', on); else if (mq.addListener) mq.addListener(on);
})();

let drawing = false;
// Canvas magnify (editor only). ZoomView is assigned by initCanvasZoom() near
// the bottom; it stays null on the player (no #zoomLayer), so every zoom/pinch
// path below no-ops there. `pinching` suspends drawing during a 2-finger
// gesture; `_autoArmedThisStroke` lets a pinch-aborted first stroke also unwind
// the recording it auto-started.
let ZoomView = null;
let pinching = false;
let _autoArmedThisStroke = false;
let recording = false;
let playing = false;
let scrubbing = false, lastTargetMs = 0;   // v84 scrub state (used by stopPlayback)
let playSeek = null;   // lib/seekcache.js, one per Play (editorSeek); stopPlayback() drops it
// Paused by a tap on the canvas (editor_draw.js, lib/tappause.js). Still
// `playing`, so every guard that keeps the canvas a playback surface holds
// while it is paused.
let playPaused = false;
let frameIndex = 0;   // Phase 1: current frame. Always 0 until Flip Mode adds frames.
let recorded = false;
let hasContent = false;
// Post-record rule (Option B): once a recording is finished, the canvas is
// locked — no new drawing on the completed replay. Drawing re-enables when the
// user starts a new recording or clears the canvas. This keeps a finished
// Skribl = base snapshot + recorded strokes, with no ambiguous extra layer.
let finishedRecording = false;
let color = '#7c5cff';   // Skribl purple: the first preset in lib/palette.js, ringed by selectFirst
let size = 5;
let tool = 'pen';

const canvasEmptyHint = document.getElementById('canvasEmptyHint');
// Editor-only overlay (the player template never ships it): the stub from
// _authoringCtl keeps every hidden/class write below harmless in player mode.
const addTakePill = _authoringCtl('addTakePill');
function updateEmptyHint() {
  if (canvasEmptyHint) canvasEmptyHint.classList.toggle('hidden', hasContent);
  syncRecordBtn();
}

// AUTO-RECORD. The first stroke on a blank canvas arms a take (the auto-arm in
// editor_draw.js), so an idle "Record" beside "Recording starts automatically"
// is two ways to say one thing -- a dual mental model. The header button exists
// for what only a button can do: STOP a take in progress, and start one over
// ink that is on the canvas but not in a take (a restored draft's unrecorded
// pixels), where the auto-arm deliberately does not fire. On an empty canvas
// and on a finished take it is gone -- the canvas itself, and the "+ Keep drawing"
// pill, are the affordances. Called from updateEmptyHint (every hasContent
// transition) and from the two ends of a take; the player's stub
// (_authoringCtl) takes the property harmlessly.
function syncRecordBtn() {
  recordBtn.hidden = !recording && !(hasContent && !recorded);
}

// Recompute all derived UI state after a history change (undo/redo).
// Keeps hasContent, the empty hint, clear button, play/post buttons,
// and the duration badge in sync with the restored strokes/canvas.
// restoredHasContent comes from the history state being restored — strokes
// alone can't tell us, because un-recorded drawing lives only as pixels.
function syncStateAfterHistoryChange(restoredHasContent) {
  if (typeof padWaterKick === 'function') padWaterKick();   // the water follows the lines back (editor_draw.js)
  hasContent = restoredHasContent;
  recorded = strokes.length > 0;
  // Keep the finished-object model coherent: if recorded strokes still exist,
  // the replay is still a finished recording, so stay locked. Undo/redo through
  // recorded strokes still works; you just can't draw NEW unrecorded pixels on
  // a finished Skribl (which would silently diverge from play/export/save).
  // If undo removes all recorded strokes, `recorded` is false and it unlocks.
  if (!recording) finishedRecording = recorded;
  // A TAKE IN PROGRESS MUST NOT REVEAL THE FINISHED-TAKE CONTROLS.
  // `recorded` is derived from stroke count alone, so undoing during a
  // recording (with any stroke still on the canvas) made this reveal Play,
  // Post and the duration badge — the three things startRecording() had just
  // deliberately hidden. The header then overflowed, and #recIndicator wrapped
  // its "1:04 · 0:19 play" text from one line to three, which is the record
  // pill visibly ballooning mid-take. Undoing all the way to an empty canvas
  // "fixed" it only because `recorded` went false and the same line re-hid them.
  // `recorded` still tracks state; only the DOM reveal is gated.
  const showTakeControls = recorded && !recording;
  playWrap.hidden = !showTakeControls;
  // Post keeps its header slot from first paint, its room there and the button
  // not to be seen until there is a take (disabled: styles.css, the owner, Dec
  // 30: "I keep seeing the lilac post button"); hidden, room and all, only
  // DURING one (the recording header is a different mode, and on a phone the
  // rec pill + Stop need the room).
  postBtn.hidden = recording;
  postBtn.disabled = !showTakeControls;
  if (recorded) {
    updateDrawingTimeLabels();
    durationBadge.hidden = !showTakeControls;
  } else {
    durationBadge.hidden = true;
  }
  document.querySelector('.header').classList.toggle('compact', recording || recorded);
  updateEmptyHint();
  updateClearVisibility();
  updateCanvasLockCue();
}

function updateClearVisibility() {
  // New Skribl's Start, on its page in the ⋯ menu: off while recording. An
  // empty canvas can still start (it takes the shape picked on that page).
  const clearItem = document.getElementById('clearMenuItem');
  if (clearItem) clearItem.disabled = recording;
}

// Reflect the post-record lock in the cursor so it's obvious the canvas
// is no longer drawable until the user records again or clears.
function updateCanvasLockCue() {
  const locked = finishedRecording && !recording;
  canvasWrap.classList.toggle('locked', locked);
  // The lock's visible way forward: "+ Keep drawing" floats on the locked canvas
  // (hidden separately during replay preview via body.replaying, in CSS).
  addTakePill.hidden = !locked;
  if (locked) {
    canvas.style.cursor = 'not-allowed';
    eraserCursor.style.display = 'none';
  } else {
    canvas.style.cursor = tool === 'eraser' ? 'none' : '';
  }
}

let strokes = [];
let currentStroke = [];
let strokeGroups = [];
// Recolors (lib/recolor.js, editor_tools.js): each time a line already drawn
// took a new colour, in the order they were made. The points carry the colour
// they ended with, so every still picture, and any player that never reads
// this list, shows the drawing as it was left; the list is what lets a replay
// show the change at the moment it was made.
let recolors = [];
// THE SITTINGS (the Studio's, the owner's "All yes" to round two, Dec 12):
// when each take began by the clock on the wall, and the first point it laid
// down, {at, from}, so a drawing worked on across days can say "9 sittings"
// and "over 3 weeks". A draft and its autosave keep them; a post keeps only
// what they add up to (the server counts them and lets the times go:
// validation._payload_line, creation.py).
let takes = [];   // cleaned and read where a drawing is written (editor_draft.js cleanTakes, liveTakes)
// A posted drawing's span, from its line (the link page's, before its data):
// what its replay line says after "Drawn in", "over 3 weeks".
let madeOverMs = 0;
// And where each of its sittings after the first began, each a fraction of the
// replay (its line's `begins` over its `play`; round four's A): the breaks in
// its strip, and "sitting 4 of 9" between the clocks.
let sittingFracs = null;
let startTime = null;
let lastPos = null;
let preRecordSnapshot = null;
let undoStack = [];
let redoStack = [];
let clearBackup = null;   // snapshot so "Clear drawing" can be undone (the stack is wiped on clear)

// --- More-tools state (opacity, smoothing, eyedropper, recent colors) ---
let strokeOpacity = 1;    // 0.1..1 — baked into the pen color as rgba() per point
let smoothingAlpha = 1;   // 1 = off; <1 = stabilizer strength (lower = smoother)
let smoothPt = null;      // running smoothed position during an active stroke
let lastRawPos = null;    // last true pointer position (for snap-to-final on release)
let pickingColor = false; // eyedropper fallback: next canvas tap samples a pixel
let recentColors = [];    // recently used custom / eyedropped colors (hex)

// Editor-only elements: authoring controls and the tab panels' contents. They
// exist only in the EDITOR template, and app.js touches them from dozens of
// places, so an absent one falls back to a DETACHED element of the same kind
// that absorbs writes and listeners harmlessly. Cheaper and more durable than
// guarding every site. See START-HERE.
function _authoringCtl(id, tag) {
  return document.getElementById(id) || document.createElement(tag || 'button');
}
const undoBtn = _authoringCtl('undoBtn');
const redoBtn = _authoringCtl('redoBtn');
undoBtn.disabled = true;
redoBtn.disabled = true;


// Pixels on the canvas that the stroke list cannot rebuild: a stroke drawn
// while NOT recording never enters `strokes` (commitStrokeWithMirrors bails),
// so it exists only as paint. While any such ink is on the canvas, history
// states must carry real pixels; otherwise they don't need any (below).
// Cleared wherever the canvas becomes fully described again: a fresh-take
// base capture bakes the ink into preRecordSnapshot, a clear blanks it, and
// a load replaces it.
let unrecordedInk = false;

function makeHistoryState() {
  // NO pixel snapshot in the normal case — this ran on EVERY stroke start,
  // and a full-resolution canvas copy is ~17MB on a desktop hi-DPI canvas:
  // 30 of them alive was half a gigabyte pinned for undo, and a thousand
  // dots was a thousand 17MB allocations ("a drawing of space is
  // breaking the machine"). The canvas at any stroke boundary IS
  // preRecordSnapshot + paintStrokesStatic(strokes) — the exact identity
  // stopPlayback already relies on to restore the drawing after every
  // preview — so the state stores the stroke list and a REFERENCE to its
  // base, and restoreHistoryState repaints. The one exception is unrecorded
  // ink (see the flag above): those pixels live nowhere else, so while the
  // flag is up the state carries a real snapshot, exactly as before.
  const state = {
    image: null,
    base: preRecordSnapshot,
    strokes: strokes.slice(),
    strokeGroups: strokeGroups.slice(),
    recolors: recolors.slice(),
    hasContent: hasContent
  };
  if (unrecordedInk) {
    const snap = document.createElement('canvas');
    snap.width = Math.max(1, canvas.width);
    snap.height = Math.max(1, canvas.height);
    if (canvas.width > 0 && canvas.height > 0) {
      snap.getContext('2d').drawImage(canvas, 0, 0);
    }
    state.image = snap;
  }
  return state;
}

// Put a history state's PIXELS back on the canvas. Pixel states (unrecorded
// ink) draw their snapshot; everything else repaints base + strokes — the
// same restore stopPlayback performs after every preview, so it is exact by
// the same invariant. The caller still assigns strokes/strokeGroups/
// hasContent; this only paints. The base decode is async the first time a
// given base is seen (same dataURL -> Image dance as clearAndRestore, same
// shared cache, so the common case is synchronous) and a seq guard keeps a
// slow decode from painting over a newer restore.
let _histRestoreSeq = 0;
function restoreHistoryState(state) {
  const { width: cw, height: ch } = getCanvasLogicalSize();
  const seq = ++_histRestoreSeq;
  const paintOver = (baseImg) => {
    ctx.save();
    // Explicit source-over/alpha: a just-finished eraser stroke leaves
    // destination-out on the ctx, which would make these draws erase.
    ctx.globalCompositeOperation = 'source-over';
    ctx.globalAlpha = 1;
    ctx.clearRect(0, 0, cw, ch);
    if (baseImg) ctx.drawImage(baseImg, 0, 0, cw, ch);
    ctx.restore();
  };
  // The restore determines the canvas contents exactly, so it also settles
  // the unrecorded-ink flag: a pixel state may put unlisted ink back; a
  // repaint state leaves a canvas the stroke list fully describes.
  unrecordedInk = !!state.image;
  if (state.image) { paintOver(state.image); return; }
  if (!state.base) {
    paintOver(null);
    paintStrokesStatic(state.strokes);
    return;
  }
  if (_baseImgCache && _baseImgCache.src === state.base && _baseImgCache.img.complete) {
    paintOver(_baseImgCache.img);
    paintStrokesStatic(state.strokes);
    return;
  }
  const img = new Image();
  img.onload = () => {
    _baseImgCache = { src: state.base, img };
    if (seq !== _histRestoreSeq) return;
    paintOver(img);
    paintStrokesStatic(state.strokes);
  };
  img.src = state.base;
}

/* eventPoint / pinch helpers live in lib/eventpoint.js — ONE implementation
 * shared by Pad, Flip and the player. It was briefly written out in both
 * app.js and flip.js; verify_surfaces.py counts function names defined in both
 * files and correctly refused the duplicate. See that file for the rule and
 * the defect it closes. */

function getPos(e) {
  const rect = canvas.getBoundingClientRect();
  // See SkriblEventPoint.at() above for why this is not `e.touches[0]`. The stroke path
  // is where it matters most: every point of a mark landed where a resting
  // thumb was rather than where the drawing finger went. That was masked until
  // the pinch guard stopped reading the same screen-wide list — measured, the
  // stroke drew at x=56 (the thumb) instead of x=201 (the finger).
  const src = SkriblEventPoint.at(e);
  // The canvas may be displayed smaller than its authored size (letterbox fit),
  // so map the CSS-pixel pointer position back into the fixed logical space.
  const lg = getCanvasLogicalSize();
  const sx = rect.width ? lg.width / rect.width : 1;
  const sy = rect.height ? lg.height / rect.height : 1;
  return {
    x: (src.clientX - rect.left) * sx,
    y: (src.clientY - rect.top) * sy,
  };
}

// THE PENS ON THE PAPERS (B: the owner's "Yes to all", Dec 15): a line's
// first point notes the pen that drew it (`pen`, lib/brushes.js PENS), and
// here it meets the drawing's paper (lib/grain.js pen): Ink's feather laid
// under the line, a Pencil's graphite on the paper's hills (painted there, so
// true: the caller paints nothing more). Plain, or no note: false.
function penOn(c2, pen, color, s, x1, y1, x2, y2) {
  if (!pen || !bgGrain || !window.SkriblGrain) return false;
  const lg = getCanvasLogicalSize();
  return SkriblGrain.pen(c2, bgGrain, lg.width, lg.height, pen, color, s, x1, y1, x2, y2);
}
// A PENCIL'S LINE ON A PAPER is laid once, solid, in a layer of its own
// (the see-through layer while it is drawn or replayed, its own box when it
// is painted whole), and then meets the paper's tooth (lib/grain.js tooth,
// pencilRun): laid piece by piece it striped across its width. True when the
// paper has a tooth for `pen`.
function penTooth(pen) { return pen === 'pencil' && !!bgGrain && !!window.SkriblGrain; }
// A Pencil's whole line, laid in its own box through the tooth (lib/grain.js
// pencilRun); false for a line whose colour changes along it.
function penRun(c2, seg) {
  const lg = getCanvasLogicalSize();
  return SkriblGrain.pencilRun(c2, bgGrain, lg.width, lg.height, seg);
}
// Through the tooth (lib/grain.js toothLayer): `c2` itself, or a copy of
// `src`, a layer still being drawn on; `clip`, the part that changed.
function toothOn(c2, dpr, src, clip) {
  const lg = getCanvasLogicalSize();
  return SkriblGrain.toothLayer(c2, dpr, bgGrain, lg.width, lg.height, src, clip);
}
function drawDot(x, y, c, s, erase, pen) {
  if (!erase && penOn(ctx, pen, c, s, x, y)) return;
  ctx.globalCompositeOperation = erase ? 'destination-out' : 'source-over';
  ctx.beginPath();
  ctx.arc(x, y, s / 2, 0, Math.PI * 2);
  ctx.fillStyle = erase ? 'rgba(0,0,0,1)' : c;
  ctx.fill();
  ctx.globalCompositeOperation = 'source-over';
}

// The mirror's re-entry guard, declared HERE because app.js is the one script
// every page that paints with drawLine loads. It lived in editor_draw.js, which
// the shared player does not load, so paintStrokesStatic's finished-ink branch
// (below; it runs when a drawing has more see-through strokes than the layering
// budget) threw "_mirrorPainting is not defined" on the player, and a shared
// link to such a drawing never became playable. editor_draw.js uses this one.
let _mirrorPainting = false;
function drawLine(x1, y1, x2, y2, c, s, erase, pen) {
  // Paint the reflections alongside, so the mirror is visible WHILE drawing
  // rather than appearing on release. No points are generated here — the commit
  // does that from the finished stroke, one group per reflection.
  if (window.SkriblMirror && SkriblMirror.active() && !_mirrorPainting) {
    _mirrorPainting = true;
    try {
      const _sz = getCanvasLogicalSize();
      const _a = SkriblMirror.reflect({ x: x1, y: y1 }, _sz.width, _sz.height);
      const _b = SkriblMirror.reflect({ x: x2, y: y2 }, _sz.width, _sz.height);
      for (let _i = 0; _i < _a.length; _i++) {
        drawLine(_a[_i].x, _a[_i].y, _b[_i].x, _b[_i].y, c, s, erase, pen);
      }
    } finally { _mirrorPainting = false; }
  }
  if (!erase && penOn(ctx, pen, c, s, x1, y1, x2, y2)) return;
  ctx.globalCompositeOperation = erase ? 'destination-out' : 'source-over';
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x2, y2);
  ctx.strokeStyle = erase ? 'rgba(0,0,0,1)' : c;
  ctx.lineWidth = s;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.stroke();
  ctx.globalCompositeOperation = 'source-over';
}

// --- Low-opacity stroke compositing (wet/dry layers) -------------------------
// A stroke drawn as many overlapping semi-transparent stamps compounds at the
// overlaps into dark "beads". Fix: draw the whole stroke OPAQUE on an offscreen
// "wet" layer, keep finished work on the "dry" layer (a copy of the canvas as it
// was when the stroke began), and show dry + wet×alpha. One composite per stroke
// instead of per-stamp → uniform translucency, no beads. Opacity is read back
// from the point color's rgba alpha, so NO data/serialize/timeline change is
// needed. ON by default across all consumers (live drawing, preview, player,
// export); set window.SKRIBL_STROKE_LAYERS = false as an instant kill switch if a
// problem ever surfaces. Only non-eraser, sub-100% strokes take this path —
// everything else is byte-identical to the old direct drawing.
function strokeLayersOn() {
  return typeof window === 'undefined' ? false : window.SKRIBL_STROKE_LAYERS !== false;
}
function parseStrokeAlpha(c) {
  if (typeof c !== 'string') return 1;
  const m = c.match(/^rgba\(\s*[\d.]+\s*,\s*[\d.]+\s*,\s*[\d.]+\s*,\s*([\d.]+)\s*\)$/i);
  return m ? Math.max(0, Math.min(1, parseFloat(m[1]))) : 1;
}
/* The alpha in any form, the 8-digit hex a Motion Smear writes included.
   NOT parseStrokeAlpha: that one decides the wet layer, and teaching it this
   hex would put every generated page on a per-stroke round trip. See the note
   on uniformRun in lib/strokelayers.js. */
function anyStrokeAlpha(c) {
  const h = typeof c === 'string' && /^#[0-9a-f]{6}([0-9a-f]{2})$/i.exec(c.trim());
  return h ? parseInt(h[1], 16) / 255 : parseStrokeAlpha(c);
}
function solidStrokeColor(c) {
  if (typeof c !== 'string') return c;
  const m = c.match(/^rgba\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*[\d.]+\s*\)$/i);
  if (m) return `rgb(${m[1]}, ${m[2]}, ${m[3]})`;
  /* Hex-8 too, now that wetRunFn puts such a run on the wet layer: left
     translucent it is attenuated twice. flip.js solidOf carries the measurement. */
  const h = c.trim().match(/^#([0-9a-f]{6})[0-9a-f]{2}$/i);
  return h ? '#' + h[1] : c;
}

let _dryCanvas = null, _wetCanvas = null, _dryCtx = null, _wetCtx = null;
let _wetAlpha = 1, _slActive = false, _wetTooth = false;
function ensureStrokeLayers() {
  const dpr = canvasRatio();
  if (!_dryCanvas) { _dryCanvas = document.createElement('canvas'); _dryCtx = _dryCanvas.getContext('2d'); }
  if (!_wetCanvas) { _wetCanvas = document.createElement('canvas'); _wetCtx = _wetCanvas.getContext('2d'); }
  if (_dryCanvas.width !== canvas.width || _dryCanvas.height !== canvas.height) {
    _dryCanvas.width = canvas.width; _dryCanvas.height = canvas.height;
    _dryCtx.setTransform(1, 0, 0, 1, 0, 0);            // dry: identity (blit target)
  }
  if (_wetCanvas.width !== canvas.width || _wetCanvas.height !== canvas.height) {
    _wetCanvas.width = canvas.width; _wetCanvas.height = canvas.height;
    _wetCtx.setTransform(1, 0, 0, 1, 0, 0); _wetCtx.scale(dpr, dpr);  // wet: logical coords
  }
}
// Opaque primitives targeting an arbitrary context (the wet layer).
function drawDotOn(c2, x, y, color, s) {
  c2.globalCompositeOperation = 'source-over';
  c2.beginPath(); c2.arc(x, y, s / 2, 0, Math.PI * 2);
  c2.fillStyle = color; c2.fill();
}
function drawLineOn(c2, x1, y1, x2, y2, color, s) {
  c2.globalCompositeOperation = 'source-over';
  c2.beginPath(); c2.moveTo(x1, y1); c2.lineTo(x2, y2);
  c2.strokeStyle = color; c2.lineWidth = s; c2.lineCap = 'round'; c2.lineJoin = 'round'; c2.stroke();
}
// Present dry + wet×alpha onto the visible canvas. Blits at identity (backing-
// store pixels), then restores the main ctx's dpr transform + alpha.
function presentWet() {
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1;
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.drawImage(_dryCanvas, 0, 0);
  ctx.globalAlpha = _wetAlpha;
  ctx.drawImage(_wetTooth ? toothOn(null, canvasRatio(), _wetCanvas) : _wetCanvas, 0, 0);
  ctx.restore();
}
// beginWetStroke(), which starts a see-through stroke under the pen, is in
// editor_draw.js since Wrap's ninth carve: only the live pen reaches it.

// Replay compositor: the same wet/dry idea as live drawing, but driven by
// replayTimelineToCanvas's own dot/line callbacks — so the ONE timing loop is
// reused UNCHANGED. dotFn fires exactly at stroke starts, which is the boundary
// to bake the previous stroke. Low-opacity non-eraser strokes go wet→bake; opaque
// and eraser strokes draw straight onto dry (byte-identical to drawDot/drawLine).
// Consumers: build one after the base is on `visCanvas`, pass its dotFn/lineFn to
// the loop, call present() each frame, and finish() at the end.
//
// ONLY WHAT CHANGED IS LAID BACK (FUTURE 6z item 11: long replays on slower
// phones). present() cleared the whole visible canvas and laid the whole dry
// layer back on every frame: on a 3x phone 4.5 million pixels for the few
// segments a frame draws, 11.7 frames a second at a phone's pace whatever the
// drawing's length, against 35 with layers off. Each stroke op marks the box
// it touched (its points, half its size and 2 for the round caps and the
// anti-aliasing), and present() lays the layers back held to that box: the
// screen is the same pixels. A bake changes nothing on screen (the screen
// already showed dry plus wet at its alpha), and a reseed makes the dry layer
// the screen, so neither marks. CLIPPED, NOT CUT: the whole layers are drawn
// as before under a clip to the box, which is not clamped to the canvas (the
// clip and clearRect hold to it). A source rectangle (drawImage's nine
// arguments) blends a see-through stroke a hair differently, 1 or 2 in 255
// where it lies over ink, so the screen was no longer the composite
// (verify_beading caught it). The spans here are counted against the
// player's reachable ceiling (verify_seam), which is why this sits above.
// penRunFn: a Pencil's whole line on a paper, laid in its own box through the
// tooth (lib/grain.js pencilRun), in order on the dry layer; false for a line
// whose colour changes along it, which the caller walks.
// toothOnly: stroke layers off (strokeCompositor, below): only a Pencil on a paper
// takes the wet layer, and every other line is laid as the direct path lays it.
function makeStrokeCompositor(visCtx, visCanvas, ratio, toothOnly) {
  // The canvas's own ratio for the canvas (it may have grown); an export's
  // layer is made at the drawing's own size, the screen's ratio; a paper that
  // draws itself (lib/paperdraws.js) says its own.
  const dpr = ratio || (visCanvas === canvas ? canvasRatio() : (window.devicePixelRatio || 1));
  const dry = document.createElement('canvas');
  const wet = document.createElement('canvas');
  dry.width = wet.width = visCanvas.width;
  dry.height = wet.height = visCanvas.height;
  const dctx = dry.getContext('2d');
  const wctx = wet.getContext('2d');
  // Seed dry with the base already on the visible canvas (photo/bg + snapshot).
  dctx.setTransform(1, 0, 0, 1, 0, 0);
  dctx.drawImage(visCanvas, 0, 0);
  dctx.scale(dpr, dpr);                                  // dry now draws in logical coords
  wctx.setTransform(1, 0, 0, 1, 0, 0); wctx.scale(dpr, dpr);
  const lgW = visCanvas.width / dpr, lgH = visCanvas.height / dpr;
  let wetActive = false, wetAlpha = 1;
  let bx = 1e9, by = 1e9, bX = -1e9, bY = -1e9;          // the box changed since present()
  const mark = (x, y, s) => { const r = s / 2 + 2; if (x - r < bx) bx = x - r; if (y - r < by) by = y - r;
    if (x + r > bX) bX = x + r; if (y + r > bY) bY = y + r; };

  let wetTooth = false;   // the wet layer holds a Pencil's line on a paper (penTooth)
  function bakeWet() {
    if (wetTooth) toothOn(wctx, dpr);   // once, the line whole: its graphite where the paper holds it
    dctx.save();
    dctx.setTransform(1, 0, 0, 1, 0, 0);
    dctx.globalAlpha = wetAlpha;
    dctx.drawImage(wet, 0, 0);
    dctx.restore();
    wctx.clearRect(0, 0, lgW, lgH);
    wetActive = false; wetAlpha = 1; wetTooth = false;
  }
  function dryDot(x, y, color, size, erase) {
    dctx.globalCompositeOperation = erase ? 'destination-out' : 'source-over';
    dctx.beginPath(); dctx.arc(x, y, size / 2, 0, Math.PI * 2);
    dctx.fillStyle = erase ? 'rgba(0,0,0,1)' : color; dctx.fill();
    dctx.globalCompositeOperation = 'source-over';
  }
  function dryLine(x1, y1, x2, y2, color, size, erase) {
    dctx.globalCompositeOperation = erase ? 'destination-out' : 'source-over';
    dctx.beginPath(); dctx.moveTo(x1, y1); dctx.lineTo(x2, y2);
    dctx.strokeStyle = erase ? 'rgba(0,0,0,1)' : color;
    dctx.lineWidth = size; dctx.lineCap = 'round'; dctx.lineJoin = 'round'; dctx.stroke();
    dctx.globalCompositeOperation = 'source-over';
  }
  return {
    dotFn(x, y, color, size, erase, pen) {
      mark(x, y, pen === 'ink' ? size * 2.2 + 2 : size);   // Ink's feather reaches past its line
      if (wetActive) bakeWet();                          // close out the previous stroke
      if (!erase && pen === 'ink') penOn(dctx, pen, color, size, x, y);   // its feather, under it
      const a = erase ? 1 : parseStrokeAlpha(color), t = !erase && penTooth(pen);
      if (!erase && ((a < 1 && !toothOnly) || t)) {
        wetActive = true; wetAlpha = a; wetTooth = t;
        wctx.clearRect(0, 0, lgW, lgH);
        drawDotOn(wctx, x, y, solidStrokeColor(color), size);
      } else {
        dryDot(x, y, color, size, erase);
      }
    },
    lineFn(x1, y1, x2, y2, color, size, erase, pen) {
      mark(x1, y1, size); mark(x2, y2, pen === 'ink' ? size * 2.2 + 2 : size);
      if (!erase && pen === 'ink') penOn(dctx, pen, color, size, x1, y1, x2, y2);
      if (wetActive) drawLineOn(wctx, x1, y1, x2, y2, solidStrokeColor(color), size);
      else dryLine(x1, y1, x2, y2, color, size, erase);
    },
    /* ONE PATH for a uniform see-through run -- see lib/strokelayers.js. Onto
       the DRY layer, after closing any wet stroke, so it lands in order; the
       run carries its own alpha in its colour and needs no wet layer at all,
       which is the whole point of it being one path. */
    pathFn(seg) {
      if (wetActive) bakeWet();
      const p = seg[0];
      dctx.strokeStyle = p.color; dctx.lineWidth = p.size;
      dctx.lineCap = 'round'; dctx.lineJoin = 'round';
      dctx.beginPath(); dctx.moveTo(p.x, p.y);
      for (let i = 0; i < seg.length; i++) { mark(seg[i].x, seg[i].y, p.size); if (i) dctx.lineTo(seg[i].x, seg[i].y); }
      dctx.stroke();
    },
    /* A run of ONE ALPHA that is not one path: solid on the wet layer, baked
       once, so the walk cannot compound at its caps. Reasoning and numbers in
       lib/strokelayers.js uniformAlpha and flip.js paintStatic. */
    penRunFn(seg) {
      if (wetActive) bakeWet();
      if (!penRun(dctx, seg)) return false;
      for (let i = 0; i < seg.length; i++) mark(seg[i].x, seg[i].y, seg[i].size);
      return true;
    },
    wetRunFn(seg, a) {
      if (wetActive) bakeWet();            // ...which leaves the wet layer clear
      wetActive = true; wetAlpha = a;
      const p = seg[0];
      drawDotOn(wctx, p.x, p.y, solidStrokeColor(p.color), p.size); mark(p.x, p.y, p.size);
      for (let i = 1; i < seg.length; i++) {
        const q = seg[i], v = seg[i - 1];
        drawLineOn(wctx, v.x, v.y, q.x, q.y, solidStrokeColor(q.color), q.size); mark(q.x, q.y, q.size);
      }
      bakeWet();
    },
    present() {
      if (bX < bx) return;                               // nothing drawn since the last
      const X = Math.floor(bx * dpr), Y = Math.floor(by * dpr), W = Math.ceil(bX * dpr) - X, H = Math.ceil(bY * dpr) - Y;
      bx = by = 1e9; bX = bY = -1e9;
      visCtx.save();
      visCtx.setTransform(1, 0, 0, 1, 0, 0);
      visCtx.beginPath(); visCtx.rect(X, Y, W, H); visCtx.clip();
      visCtx.globalAlpha = 1;
      visCtx.clearRect(X, Y, W, H);
      visCtx.drawImage(dry, 0, 0);
      if (wetActive) { visCtx.globalAlpha = wetAlpha; visCtx.drawImage(wetTooth ? toothOn(null, dpr, wet, [X / dpr, Y / dpr, W / dpr, H / dpr]) : wet, 0, 0); }
      visCtx.restore();
    },
    finish() { if (wetActive) bakeWet(); },
    layers: !toothOnly,
    // The visible canvas becomes the dry layer again, after something painted
    // it whole (a recolour's moment in a replay, lib/recolorplay.js).
    reseed() {
      bx = by = 1e9; bX = bY = -1e9;
      wctx.clearRect(0, 0, lgW, lgH); wetActive = false; wetAlpha = 1; wetTooth = false;
      dctx.save(); dctx.setTransform(1, 0, 0, 1, 0, 0);
      dctx.clearRect(0, 0, dry.width, dry.height); dctx.drawImage(visCanvas, 0, 0);
      dctx.restore();
    }
  };
}

// THE PENCIL KEEPS ITS LAYER WITH STROKE LAYERS OFF (FUTURE.md 6ay, M3). Off,
// a see-through line is painted straight through and compounds where it
// crosses itself, as the switch says; a Pencil on a paper still goes to a layer
// of its own and meets the tooth once, as it rests (paintStrokesStatic, penRun)
// and as Flip lays it (flip.js paintStatic). Walked, it was laid a piece at a
// time. The compositor a replay, a seek or an export draws with; null when
// neither is wanted.
function strokeCompositor(visCtx, visCanvas, ratio) {
  return strokeLayersOn() || penTooth('pencil') ? makeStrokeCompositor(visCtx, visCanvas, ratio, !strokeLayersOn()) : null;
}

// Static (non-timed) paint of a full strokes array — the poster/recovery render
// used by loadSkribl and restoreAutosave. Routes through the wet/dry compositor
// when the flag is on (low-opacity strokes match playback), else the direct path.
// Uses the same start/continuation dispatch as replayTimelineToCanvas.
//
// IN SLICES, WHEN ASKED (`whole`): the link page's first paint, under the post's
// own picture (initPlayer playerPre). A two-hour piece took this one call 0.8 s
// at this box's pace and 5.6 s at a phone's, and the page could not be touched
// for all of it. Asked, it lays the same runs in the same order a slice a
// frame (how big, below), and calls `whole` when the canvas holds the drawing -- or
// when anything that clears the canvas (clearAndRestore, a seek: restoreSeq)
// takes over first, since the canvas is then that painter's. Unasked, it is
// the one call it always was. inkWhole is what the link page hands it.
let inkWhole = null;
function paintStrokesStatic(strokeArr, whole) {
  // The player draws a Flip document's frames through here. Flip's editor has
  // capped how much one frame may spend on layering since the playback stall;
  // this path never did, so a frame full of see-through strokes played fine
  // while authoring and stalled for the viewer. Same ceiling, same module.
  const _sl = (typeof window !== 'undefined') ? window.SkriblStrokeLayers : null;
  const _over = !!(_sl && _sl.overBudget && _sl.overBudget(strokeArr, parseStrokeAlpha, anyStrokeAlpha));
  const comp = (strokeLayersOn() && !_over) ? makeStrokeCompositor(ctx, canvas) : null;
  /* A see-through run of one colour and one width is ONE PATH, not a dot plus a
     line per segment: lib/strokelayers.js carries the reasoning. */
  /* No inline fallback, which is this file's own precedent for THIS module:
     the overBudget call above treats an absent lib as "not over budget" rather
     than carrying a second copy. Absent, a run paints as it did before. */
  const _uni = _sl && _sl.uniformRun;
  const _uniA = _sl && _sl.uniformAlpha;
  const seq = restoreSeq;
  let i = 0, _ra = 0;
  const run = (until) => {
    while (i < strokeArr.length) {
      if (performance.now() > until) return false;
      let j = i + 1;
      while (j < strokeArr.length && !strokeArr[j].start) j++;
      // A water line is the water's (lib/watercolor.js), never ink here.
      if (strokeArr[i].pen === 'water' && window.SkriblWatercolor) { i = j; continue; }
      const seg = strokeArr.slice(i, j), pen = bgGrain && window.SkriblGrain ? seg[0].pen : null;
      if (penTooth(pen) && !seg[0].erase && (comp ? comp.penRunFn(seg) : penRun(ctx, seg))) { /* laid whole */
      } else if (!pen && _uni && _uni(seg, anyStrokeAlpha)) {
        if (comp) comp.pathFn(seg);
        else {
          const p = seg[0];
          ctx.strokeStyle = p.color; ctx.lineWidth = p.size;
          ctx.lineCap = 'round'; ctx.lineJoin = 'round';
          ctx.beginPath(); ctx.moveTo(p.x, p.y);
          for (let k = 1; k < seg.length; k++) ctx.lineTo(seg[k].x, seg[k].y);
          ctx.stroke();
        }
      } else if (!pen && comp && _uniA && (_ra = _uniA(seg, anyStrokeAlpha)) > 0) {
        comp.wetRunFn(seg, _ra);
      } else for (let k = i; k < j; k++) {
        const p = strokeArr[k], prev = strokeArr[k - 1];
        if (p.start || k === 0) {
          if (comp) comp.dotFn(p.x, p.y, p.color, p.size, p.erase, pen);
          else drawDot(p.x, p.y, p.color, p.size, p.erase, pen);
        } else if (comp) comp.lineFn(prev.x, prev.y, p.x, p.y, p.color, p.size, p.erase, pen);
        else {
          /* FINISHED INK IS NEVER REFLECTED HERE. drawLine's live mirror is for
             the stroke under the pen, which editor_draw.js paints; everything
             this function paints is finished, and a mirrored stroke already
             carries its copies. With stroke layers off, a run of varying width
             reached drawLine and an undo with the mirror on painted reflections
             the drawing does not contain (Flip had the same, measured there). */
          const _pm = _mirrorPainting; _mirrorPainting = true;
          try { drawLine(prev.x, prev.y, p.x, p.y, p.color, p.size, p.erase, pen); }
          finally { _mirrorPainting = _pm; }
        }
      }
      i = j;
    }
    if (comp) { comp.finish(); comp.present(); }
    return true;
  };
  if (!whole) { run(Infinity); return; }
  /* THE FRAME, NOT THE SLICE, IS WHAT A PERSON FEELS. The ink a slice lays is
     turned into pixels after it, when the canvas is flushed, and that takes
     several times longer than laying it (traced: 10 ms slices made 40-110 ms
     frames, and a flush left to pile up made one of 400 ms with the CPU 4x
     slower). So each slice is shown (present: the flush lands in the frame
     that laid the ink), and the last frame's whole length steers the next
     slice toward a frame of about 34 ms: it starts small, grows while frames
     are quick and shrinks at once when one is long, 0.5 to 16 ms. */
  let budget = 2, last = 0;
  const end = () => { const w = whole; whole = null; if (w) w(); };
  (function next(now) {
    if (!whole) return;
    if (seq !== restoreSeq) return end();
    if (last) budget = Math.max(0.5, Math.min(16, budget * Math.min(1.5, 20 / Math.max(1, now - last - 14))));
    last = now || 0;
    if (run(performance.now() + budget)) return end();
    if (comp) comp.present();
    requestAnimationFrame(next);
  })();
  // The rest at once, for a caller that needs the canvas whole now (the Pad,
  // when the person acts before the ink is laid: editor_draft.js padPaint).
  return () => { if (whole && seq === restoreSeq) run(Infinity); end(); };
}


// Pure replay core shared by preview playback and video export, so stroke
// timing can never diverge between them. Draws every timeline point whose
// playT has elapsed, using the supplied dot/line fns (main canvas vs the
// offscreen export canvas). No audio, no DOM, no globals — just drawing.
// Returns the next index to resume from.
//
// An entry carrying `rc` is a recolour's moment, not a point
// (lib/recolorplay.js place()): the timeline's own `rc` repaints the drawing
// in its colours as of then, on `comp` when the caller draws through one. One
// carrying `rest` is where a drawing that follows its music ends, its last beat
// after its last line (lib/holdtiming.js lay()): it paints nothing, and `fresh`
// too, where it is drawn again, takes the ink off (a file's own layer, `wipe`).
function replayTimelineToCanvas(timeline, startIndex, elapsedMs, dotFn, lineFn, comp) {
  let i = startIndex;
  while (i < timeline.length && timeline[i].playT <= elapsedMs) {
    const p = timeline[i];
    if (p.rest) { if (p.fresh) (timeline.wipe || inkOff)(comp); } else if (p.rc) {
      if (timeline.rc) timeline.rc.on(p, comp);
    } else if (p.pen === 'water' && timeline.water) {
      // its paint is the water's (waterStep, a file's fileWater); a timeline
      // without its water (no module to paint it) draws its soft colour
    } else if (p.start || i === 0) {
      dotFn(p.x, p.y, p.color, p.size, p.erase, p.pen);
    } else {
      const prev = timeline[i - 1];
      lineFn(prev.x, prev.y, p.x, p.y, p.color, p.size, p.erase, p.pen);
    }
    i++;
  }
  return i;
}
/* A SEEK THAT STARTS NEAR ITS TARGET (v322 plan, step 3; lib/seekcache.js).
   The replay core's own dispatch, point by point, so the cache can copy the
   canvas at a stroke boundary on the way. `comp` is the stroke compositor when
   see-through layering is on; it presents before each copy, so the copy holds
   what the visible canvas would. */
function seekDrawRange(cache, timeline, from, to, comp) {
  const dot = comp ? comp.dotFn : drawDot, line = comp ? comp.lineFn : drawLine;
  return cache.draw(from, to, (i) => {
    const p = timeline[i];
    if (p.rest) { if (p.fresh) inkOff(comp); } else if (p.rc) { if (timeline.rc) timeline.rc.on(p, comp); }
    else if (p.pen === 'water' && timeline.water) { /* the water's (waterStep) */ }
    else if (p.start || i === 0) dot(p.x, p.y, p.color, p.size, p.erase, p.pen);
    else { const q = timeline[i - 1]; line(q.x, q.y, p.x, p.y, p.color, p.size, p.erase, p.pen); }
  }, comp ? () => comp.present() : null);
}
// One frame of a replay, or a seek's drawing: through the cache when there is
// one (taking copies on the way), else the replay core as it always was. A
// recolour's colour running along its line is shown at `ms` (rc.tick).
function replayStep(cache, timeline, from, ms, comp) {
  const i = cache ? seekDrawRange(cache, timeline, from, cache.indexAt(ms), comp)
    : replayTimelineToCanvas(timeline, from, ms, comp ? comp.dotFn : drawDot, comp ? comp.lineFn : drawLine, comp);
  if (comp) comp.present();   // no finish(): the stroke at the playhead stays mid-draw
  if (timeline.rc) timeline.rc.tick(ms);
  waterStep(timeline, i, ms);
  if (timeline.turns) inkShown(SkriblHold.ink(timeline, ms));
  return i;
}
/* ONE SEEK for the Pad's preview and the shared player. Paints the canvas at
   `ms` and hands done() the index it stands at and its compositor: drawn on
   from `at` (where the canvas stands, on `comp`, unless the layering has been
   switched since) or from the nearest copy (lib/seekcache.js), when nothing is
   waiting to paint; otherwise -- no cache, or a base image still decoding --
   recomposited from the base and replayed from the first point, as every seek
   used to be. clearAndRestore's restoreSeq guard drops a superseded paint, and
   the cached path bumps it too, so nothing older paints over it.

   A FAR FIRST JUMP RACES (lib/seekcache.js race(), the owner's pick A): given
   a step(), a seek the cache calls far is drawn a slice a frame, with step(i,
   comp) after each slice so the caller's place, compositor and pen dot move
   with the drawing (a newer seek then starts from where the canvas really
   stands), and done() once it lands. A newer seek, and anything that repaints
   from the base, stops it (seekStop); seekRacing() is what a replay loop and
   Play wait on. */
let _race = null;
function seekRacing() { return !!_race; }
function seekStop() { if (_race) _race.stop(); _race = null; }
function seekCanvas(cache, timeline, ms, at, comp, done, step) {
  const layers = strokeLayersOn() || penTooth('pencil');   // strokeCompositor makes one
  seekStop();
  const go = (from, comp) => {
    const to = cache ? cache.indexAt(ms) : 0;
    if (!step || !cache || !cache.far(from, to)) return done(replayStep(cache, timeline, from, ms, comp), comp);
    step(from, comp);
    _race = SkriblSeekCache.race(from, to, (i, j) => {
      seekDrawRange(cache, timeline, i, j, comp);
      if (comp) comp.present();
      return j;
    }, (i) => step(i, comp), (i) => { _race = null; done(i, comp); });
  };
  if (cache && baseReadyNow()) {
    const target = cache.indexAt(ms), s = cache.start(target, (!!comp === layers) ? at : null, ctx);
    if (s) {
      restoreSeq++;
      if (s.restored) comp = strokeCompositor(ctx, canvas);
      if (timeline.rc) timeline.rc.from(s.index);   // a recolour's run behind it carries on
      return go(s.index, comp);
    }
  }
  clearAndRestore(() => {
    comp = strokeCompositor(ctx, canvas);
    go(SkriblHold.turnAt(timeline, cache ? cache.indexAt(ms) : 0), comp);
  });
}
let lockToastShown = false;
// Stylus pressure, pressureSize() and its floor, is the editor's: it moved
// to editor_draw.js, where its only callers are (the eighth carve, Wrap
// step 3: the player pays nothing for the paper coming off).
// Eraser width: the pen size times a shared multiplier (lib/erasersize.js).
// This 3 used to be written out seven times across the two editors, including
// in the two eraser-CURSOR sites, where a drifted copy would leave the ring
// lying about how much it erases. Fall back to the shipped 3 so a surface that
// somehow loads without the lib erases exactly as it always did.
// Distance from the previously captured point, which is what the pencil and
// airbrush tapers read as speed. Pixels per POINT, not per millisecond: see the
// note in lib/brushes.js about 60Hz and 120Hz devices drawing the same gesture
// differently if a clock were used.
let _brushLastPt = null;
function _brushWidth(base, pos, erase) {
  if (erase || !window.SkriblBrush || SkriblBrush.name() === 'pen') return base;
  // null on a stroke's first point (no previous point): the tapers read it as
  // 0, as they always did, and Ink as its own start (lib/brushes.js).
  const d = (_brushLastPt && pos)
    ? Math.hypot(pos.x - _brushLastPt.x, pos.y - _brushLastPt.y) : null;
  return SkriblBrush.shape(base, d);
}

function _eraserSize(size, erase) {
  return (typeof SkriblEraser !== 'undefined' && SkriblEraser)
    ? SkriblEraser.sizeFor(size, erase)
    : (erase ? size * 3 : size);
}


/* Bind an event without letting a missing element abort the rest of the file.
 * A null from getElementById throws at the top level and every binding written
 * after it never happens — see the same helper in flip.js. The read-only
 * player runs this file too and has none of the editor's controls on purpose,
 * so it stays quiet there: a viewer's console is no place for an editor note. */
function bindEl(id, ev, fn, opts) {
  const el = document.getElementById(id);
  if (!el) {
    if (!document.body.classList.contains('player-mode')) console.warn('[skribl] missing element for binding:', id, ev);
    return null;
  }
  el.addEventListener(ev, fn, opts);
  return el;
}


const toolGroupEl = document.getElementById('toolGroup');
/* ---------- the tool shelf and its overflow tray --------------------
   The mechanics live in lib/toolshelf.js and are shared with Flip — see that
   file's header for why the row needed this at all. What stays here is what is
   genuinely Pad's: which tools exist, and what applying one does to the canvas.

   WITH THREE TOOLS NOTHING CHANGES. 3 <= SHELF_MAX, so all three keep their
   cells, the chevron stays hidden and the tray is never built. */
const SHELF_MAX = 3;
const toolMoreBtn = document.getElementById('toolMoreBtn');
const toolTray = document.getElementById('toolTray');
const toolShelf = (typeof window !== 'undefined' && window.SkriblToolShelf && toolGroupEl)
  ? window.SkriblToolShelf.create({
      group: toolGroupEl,
      moreBtn: toolMoreBtn,
      tray: toolTray,
      shelfMax: SHELF_MAX,
      // #selectToolBtn is DELIBERATELY absent: v219 removed Select from Pad,
      // because it edited points that were already recorded and replay then
      // drew a stroke at its NEW position at its OLD timestamp. It is therefore
      // not in this list either — the registry describes what the row HAS.
      tools: [
        { id: 'pen',    label: 'Pen',    btn: 'penToolBtn' },
        { id: 'eraser', label: 'Eraser', btn: 'eraserToolBtn' },
        { id: 'shape',  label: 'Shape',  btn: 'shapeToolBtn' },
      ],
      currentTool: () => tool,
      slider: toolSlider,
      setTool: (id) => setTool(id),
      closeTray: () => { if (_padDrawerCtl) _padDrawerCtl.open(null); },
    })
  : null;
if (typeof window !== 'undefined') window.SkriblPadTools = toolShelf;

function setTool(nextTool) {
  tool = nextTool;
  // Leaving for another tool ends a colour pick, as on Flip: the lens and
  // its "Click your drawing" pill would otherwise sit over an eraser.
  if (pickingColor) stopPicking();
  const penBtn = document.getElementById('penToolBtn');
  // 'select' is still accepted by name: SkriblSelectTool is loaded on Pad and
  // other code may still ask for the tool. It has no registry entry and no
  // button, so btnFor() returns null and the pen takes the highlight — a no-op
  // rather than a crash, exactly as the old ternary's `selectBtn || penBtn`
  // fallback did. If Select ever returns, add it to the registry above and this
  // works unchanged.
  const activeBtn = (toolShelf && toolShelf.btnFor(nextTool)) || penBtn;
  // Leaving the tool drops the selection: an invisible selection that a later
  // drag would move is worse than making the user re-pick.
  if (nextTool !== 'select' && window.SkriblSelectTool) window.SkriblSelectTool.clear();
  // Records the MRU, re-syncs the shelf and repaints the tray's pressed state.
  if (toolShelf) toolShelf.noteUse(nextTool);
  document.querySelectorAll('.tool-btn').forEach(btn => {
    btn.classList.toggle('active', btn === activeBtn);
  });
  canvasWrap.classList.toggle('eraser', nextTool === 'eraser');
  if (finishedRecording && !recording) {
    canvas.style.cursor = 'not-allowed';
  } else {
    canvas.style.cursor = nextTool === 'eraser' ? 'none' : '';
  }
  if (nextTool !== 'eraser') eraserCursor.style.display = 'none';
  if (nextTool !== 'shape' && typeof shapeCursor !== 'undefined') shapeCursor.style.display = 'none';
  if (toolShelf) toolShelf.placeSlider(activeBtn);
}

function initToolSlider() {
  setTool(tool || 'pen');
}
setTimeout(initToolSlider, 50);
// A single timed call was not enough on a phone, where the bar is often laid
// out after that 50ms; a keeper here re-placed the pill on every resize. The
// first placeSlider() hands the group to lib/segslider.js, which watches it
// (resize, orientation, fonts, the selected class) like every other pill.

document.querySelectorAll('.tool-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    // The chevron is a .tool-btn so it inherits the pill's shape and the sliding
    // highlight's geometry, but it is NOT a tool: it carries no data-tool.
    // Without this guard clicking it called setTool(undefined), and Pad assigns
    // `tool` unconditionally — so opening the tray left the editor with no tool
    // selected. Flip clamped unknown ids to the pen and merely looked fine.
    if (!btn.dataset.tool) return;
    // See the twin of this guard in flip.js: lib/toolshelf.js binds the cells it
    // builds, and a button carrying both bindings has its second handler undo
    // the first. Harmless on Pad today -- both routes here merely derive -- and
    // kept identical so the two surfaces cannot drift into one having the bug.
    if (btn.dataset.shelfBound) return;
    // TAP THE TOOL YOU ALREADY HOLD for its options. The pen's are the draw
    // drawer (colour, brush, size, opacity, smoothing); the eraser's width lives
    // in the same drawer. Shape keeps its own picker, below.
    const again = tool === btn.dataset.tool;
    setTool(btn.dataset.tool);
    if (again && (btn.dataset.tool === 'pen' || btn.dataset.tool === 'eraser') && _padDrawerCtl) {
      _padDrawerCtl.toggle('draw');
    }
    // Shape opens its picker; every other tool closes it. Tapping Shape while
    // it is already the active tool re-opens the picker to switch kind — which
    // is the whole point of moving it out of the drawer.
    const pop = document.getElementById('shapePop');
    if (pop) pop.hidden = (btn.dataset.tool !== 'shape') ? true : !pop.hidden;
  });
});

// The preset dots are built here rather than written into the template, from
// the same lib/palette.js Flip builds its own from — one list, not two kept in
// step by hand. The click handler below is delegated on the group, so a dot
// created at runtime needs no listener of its own.
(function(){
  const g = document.getElementById('colorGroup');
  if (g && window.SkriblPalette) window.SkriblPalette.mount(g, { selectFirst: true });
})();

bindEl('colorGroup', 'click', (e) => {
  const btn = e.target.closest('.color-dot');
  if (!btn || btn.id === 'customColorBtn') return;
  color = btn.dataset.color;
  document.querySelectorAll('.color-dot').forEach(b => b.classList.toggle('active', b === btn));
  setTool('pen');
  updateCurrentColorChip();
});

// The pen button shows the stroke it will make: editor_bar.js (editor-only).
function updateCurrentColorChip() { if (typeof paintPenSwoosh === 'function') paintPenSwoosh(); }

(function initBrushSize() {
  const range = document.getElementById('brushSizeRange');
  const val = document.getElementById('brushSizeVal');
  if (!range) return;
  if (typeof addSliderNudgers === 'function') addSliderNudgers(range, { step: 1 });
  const apply = () => {
    size = parseInt(range.value, 10) || 1;
    if (val) val.textContent = size + 'px';
    const dot = document.getElementById('brushSizeDot');
    if (dot) { const d = Math.min(size, 22); dot.style.width = d + 'px'; dot.style.height = d + 'px'; }
    if (typeof updateSliderFill === 'function') updateSliderFill(range);
  };
  range.addEventListener('input', apply);
  apply();
})();

bindEl('bgGroup', 'click', (e) => {
  const btn = e.target.closest('.bg-swatch');
  if (!btn || btn.id === 'customBgBtn') return;
  bgColor = btn.dataset.bg;
  document.querySelectorAll('.bg-swatch').forEach(b => b.classList.toggle('active', b === btn));
  canvasWrap.style.backgroundColor = bgColor;
  markGround();
});

const customBgBtn = document.getElementById('customBgBtn');
const customBgInput = _authoringCtl('customBgInput', 'input');

customBgInput.addEventListener('input', (e) => {
  const newColor = e.target.value;
  // --custom-color + has-color, never an inline background: the CSS keeps the
  // rainbow as a ring so the swatch still reads as the picker (same below).
  customBgBtn.style.setProperty('--custom-color', newColor);
  customBgBtn.classList.add('has-color');
  bgColor = newColor;
  document.querySelectorAll('.bg-swatch').forEach(b => b.classList.toggle('active', b === customBgBtn));
  canvasWrap.style.backgroundColor = bgColor;
  markGround();
});


// The header has no card at rest; its ground returns while the drawing is
// under it (lib/headerglass.js; the player does not load it).
if (window.SkriblHeaderGlass) window.SkriblHeaderGlass.wire(document.querySelector('.header'), canvas);

// A LIGHT GROUND IS MARKED ON THE FRAME (.light-bg, by its luminance), for what
// follows it: the edge's line and the ink of what is written on the canvas
// (styles.css), its grid and its paper. It was updateVignette until the frame's
// inner shade went (Dec 21).
function markGround() {
  const hex = (bgColor || '#0d0f14').replace('#', '');
  if (hex.length < 6) return;
  const r = parseInt(hex.slice(0, 2), 16), g = parseInt(hex.slice(2, 4), 16), b = parseInt(hex.slice(4, 6), 16);
  const lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255;
  canvasWrap.classList.toggle('light-bg', lum > 0.6);
  // The grid's ink follows the ground (styles.css .light-bg).
  if (typeof window._skriblSyncPadGrid === 'function') window._skriblSyncPadGrid();
  // ...and so does the paper, which is made for the colour it lies on.
  layGrain();
}

markGround();

const customColorBtn = document.getElementById('customColorBtn');
const customColorInput = _authoringCtl('customColorInput', 'input');

customColorInput.addEventListener('input', (e) => {
  const newColor = e.target.value;
  customColorBtn.style.setProperty('--custom-color', newColor);
  customColorBtn.classList.add('has-color');
  color = newColor;
  document.querySelectorAll('.color-dot').forEach(b => b.classList.toggle('active', b === customColorBtn));
  setTool('pen');
  updateCurrentColorChip();
});
// Recents remember what you CHOSE, not the path your finger took to it:
// `input` fires for every intermediate shade of a drag through the native
// picker, and feeding recents from it filled the whole row with gradations
// of one pick (owner-reported). `change` fires once, on the committed
// colour — which is how Flip has always fed its recents.
customColorInput.addEventListener('change', (e) => { addRecent(e.target.value); });

// ============ More-tools drawer: opacity, smoothing, eyedropper, recents, clear
// Opacity rides inside the per-point color (rgba) so it flows through the shared
// replay/export/player with no signature changes; smoothing bakes into the
// stored coordinates. Neither adds a timeline loop or changes the save format.

function penColorFor(hex) {
  // Brush presets shape opacity here rather than at each call site, so every
  // path that already asks for "the pen colour" — strokes, shapes, mirrors,
  // the settle points — picks the brush up for free. lib/brushes.js returns
  // the same two shapes this function always has ('#rrggbb' or 'rgba(...)'),
  // which is what parseStrokeAlpha and the nib tint parse.
  if (window.SkriblBrush && SkriblBrush.name() !== 'pen') {
    return SkriblBrush.colorFor(hex, strokeOpacity);
  }
  // Full opacity keeps the plain hex, so 100% is byte-identical to old behavior.
  if (strokeOpacity >= 1) return hex;
  const h = (hex || '#ffffff').replace('#', '');
  const r = parseInt(h.slice(0, 2), 16), g = parseInt(h.slice(2, 4), 16), b = parseInt(h.slice(4, 6), 16);
  return `rgba(${r}, ${g}, ${b}, ${strokeOpacity})`;
}

// The replay nib is tinted to match the ink at the current point. Stored colors
// are either '#rrggbb' or 'rgba(r,g,b,a)' (low-opacity strokes), so pull the RGB
// out of both and return an "r,g,b" string for the nib's --nib-rgb variable.
// Any stroke alpha is dropped: the nib keeps its own opacity so a faint stroke
// still gets a clearly visible bead. Falls back to white if the color is odd.
function nibRGB(color) {
  if (typeof color === 'string') {
    // #rrggbbaa too (a Smear's): the same rule as lib/nib.js's rgb(), which
    // the editors load and this file's link page does not (verify_flipnib
    // holds the two to one answer).
    const hex = color.match(/^#([0-9a-fA-F]{6})(?:[0-9a-fA-F]{2})?$/);
    if (hex) {
      const h = hex[1];
      return parseInt(h.slice(0, 2), 16) + ',' + parseInt(h.slice(2, 4), 16) + ',' + parseInt(h.slice(4, 6), 16);
    }
    const rgb = color.match(/rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)/i);
    if (rgb) return rgb[1] + ',' + rgb[2] + ',' + rgb[3];
  }
  return '255,255,255';
}

function setPenColor(hex) {
  // Validation, casing and swatch state are shared with Flip via
  // lib/colorselect.js. What Pad does with the result — the custom swatch, the
  // colour input, feeding recents — stays here: Flip is built differently.
  const sel = window.SkriblColorSelect
    && window.SkriblColorSelect.apply(document.getElementById('colorGroup'), hex);
  if (!sel) return;
  hex = sel.hex;
  const matched = sel.matched;
  color = hex;
  setTool('pen');
  if (!matched) {
    customColorBtn.style.setProperty('--custom-color', hex);
    customColorBtn.classList.add('has-color');
    if (customColorInput) customColorInput.value = hex;
    customColorBtn.classList.add('active');
    addRecent(hex);
  }
  updateCurrentColorChip();
}

// Shared with Flip via lib/recentcolors.js. Only onPick differs: Pad's drawer
// stays open after a pick, Flip's popover closes because it covers the canvas.
// `recentColors` is kept in step through onChange because other call sites in
// this file read it directly.
let _recent = null;
function _initRecent() {
  if (_recent || !window.SkriblRecentColors) return;
  _recent = window.SkriblRecentColors.create({
    wrap: document.getElementById('recentColors'),
    row: document.getElementById('recentRow'),
    onPick: hex => setPenColor(hex),
    onChange: list => { recentColors = list; },
  });
}
function addRecent(hex) { _initRecent(); if (_recent) _recent.add(hex); }
function renderRecent() { _initRecent(); if (_recent) _recent.render(); }

// The Pad's artwork stage (padArtwork, its canvas) and the eyedropper's pick
// (sampleColorAt) are editor_draw.js's: only the editors call them (the
// tenth carve, which paid the player's bytes for FUTURE.md 6ay's M2 and M3).

let _eyedropper = null;
function stopPicking() {
  if (_eyedropper) _eyedropper.disarm();
  pickingColor = false;
  updateCanvasLockCue();   // restore lock/eraser/normal cursor rather than wiping it
}

// The "More" drawer's wiring lived here and is now editor_tools.js — every
// branch in it was guarded on an element or a lib the player does not load, so
// the player was parsing ~4.9 KB to run nothing. See that file's header.
// Toolbar drawers: the exclusive-open machine lives in lib/drawers.js
// (shared with Flip); only Pad's hooks and its scroll behaviour are here.
// Per-name hooks below reproduce the old openDrawer() exactly: leaving any
// non-photo state exits reposition and cancels an eyedropper pick; opening
// photo refreshes reposition UI; opening music refreshes the time labels.
// The `typeof skriblDrawers` guard is load-bearing: the PLAYER runs app.js
// without lib/drawers.js (editor furniture), so the reference must not throw.
const _padDrawerCtl = (typeof skriblDrawers === 'function') ? skriblDrawers({
  panels: {
    // The pen opens the draw drawer now (tap it again), so the drawer lights the
    // pen rather than a colour ring that no longer exists. Photo and Music share
    // the one Media button; the tab strip says which of the two is showing.
    draw:  { panel: 'drawPanel',  button: 'penToolBtn',   openClass: 'drawer-open' },
    photo: { panel: 'photoPanel', button: 'mediaOpenBtn', openClass: 'open', aria: true, onOpen: () => _mediaSync('photo'), onClose: () => _mediaSync(null) },
    music: { panel: 'musicPanel', button: 'mediaOpenBtn', openClass: 'open', aria: true, onOpen: () => _mediaSync('music'), onClose: () => _mediaSync(null) },
    // The tray joins the drawer set so it is mutually exclusive with draw,
    // photo and music — opening it closes them, and vice versa. Rebuilt on
    // every open; see lib/toolshelf.js.
    tools: { panel: 'toolTray', button: 'toolMoreBtn', openClass: 'open', aria: true }
  },
  reveal(panel, name) {
    // The tray is anchored ABOVE the toolbar rather than docked below it, so
    // none of the scroll-to-reveal work below applies: it is already fully on
    // screen, and scrolling for it would drag the canvas out of frame.
    if (name === 'tools') { if (toolShelf) { toolShelf.buildTray(); toolShelf.sync(); } return; }
    if (name !== 'photo' && typeof exitReposition === 'function') exitReposition();
    if (typeof pickingColor !== 'undefined' && pickingColor) stopPicking();
    if (name === 'photo' && typeof updateRepositionUI === 'function') updateRepositionUI();
    // The timeline paints itself when the drawer gives it a size
    // (lib/musictimeline.js, a ResizeObserver); this says what is drawn.
    if (name === 'music') updateDrawingTimeLabels();
    // Drawer opens below the bar; scroll just enough to reveal it (keeps max
    // canvas in frame), and scroll back to rest when everything closes. Honor
    // the user's reduced-motion preference — the CSS sets scroll-behavior:auto
    // for them, but a JS-requested 'smooth' scroll would override that intent,
    // so mirror it here.
    const b = (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) ? 'auto' : 'smooth';
    if (panel) {
      // Shared with the detent lib: computed scroll + visualViewport math +
      // settle-retries, because scrollIntoView proved unreliable on the one
      // device that matters. See lib/drawerdetent.js revealPanelEnd. The bar
      // stays under the header, so a drawer taller than the screen opens at
      // its top (the music drawer with More open), as Flip's does.
      if (window.SkriblDrawerDetent) window.SkriblDrawerDetent.revealPanelEnd(panel, b, document.getElementById('toolBar'));
      else requestAnimationFrame(() => panel.scrollIntoView({ behavior: b, block: 'end' }));
    }
    else window.scrollTo({ top: 0, behavior: b });
  }
}) : null;
// The Media tab strip is editor_bar.js's; the hooks above reach it by name.
function _mediaSync(n) { if (typeof syncMediaTabs === 'function') syncMediaTabs(n); }
function openDrawer(name) {                      // name = 'draw'|'photo'|'music' or null
  if (_padDrawerCtl) _padDrawerCtl.open(name);
}
// The draw drawer's half detent (phones): opens at colour-only; dragging the
// grabber up expands it, and a tap on the grabber or a pull down past half
// hands the close to the drawer machine. Shared with Flip via lib/drawerdetent.js.
if (window.SkriblDrawerDetent) {
  window.SkriblDrawerDetent.attach(document.getElementById('drawPanel'),
    { close: () => openDrawer(null), dock: document.getElementById('toolBar') });
}
const toolBarEl = document.getElementById('toolBar');
if (toolBarEl) toolBarEl.addEventListener('click', (e) => {
  const btn = e.target.closest('.tool-open');
  // Media has its own binding above (it fronts two drawers); toggling its
  // missing data-drawer here would close what that binding just opened.
  if (btn && btn.id !== 'mediaOpenBtn' && _padDrawerCtl) _padDrawerCtl.toggle(btn.dataset.drawer);
});                                              // pen/eraser use their own setTool binding
// The chevron is not a .tool-open, so it needs its own binding; the tray is
// dismissed by tapping away from it or by Escape, like every other overlay.
if (toolMoreBtn && _padDrawerCtl) {
  toolMoreBtn.addEventListener('click', (e) => { e.stopPropagation(); _padDrawerCtl.toggle('tools'); });
}
function hideToolTray() { if (_padDrawerCtl && _padDrawerCtl.isOpen('tools')) _padDrawerCtl.open(null); }
document.addEventListener('click', (e) => {
  if (!toolTray || toolTray.hidden) return;
  if (e.target.closest('#toolTray') || e.target.closest('#toolMoreBtn')) return;
  hideToolTray();
});
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') hideToolTray(); });
// First paint: with three tools this only hides the chevron, which the template
// already ships hidden. It is here so the shelf is correct from the registry
// rather than from the markup happening to agree with it.
if (toolShelf) toolShelf.sync();

const recordBtn = _authoringCtl('recordBtn');
const playBtn = document.getElementById('playBtn');
const playWrap = document.getElementById('playWrap');
const postBtn = _authoringCtl('postBtn');
const recIndicator = document.getElementById('recIndicator');
const recTimer = document.getElementById('recTimer');
const recPlays = document.getElementById('recPlays');
const durationBadge = document.getElementById('durationBadge');

const ICON_STOP = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><rect x="5" y="5" width="14" height="14" rx="3.5"/></svg>';
const ICON_RECORD = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><circle cx="12" cy="12" r="8"/></svg>';
const ICON_PLAY = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><path d="M6 4l14 8-14 8z"/></svg>';
const LABEL_STOP = '<span class="btn-label"> Done</span>';
const LABEL_RECORD = '<span class="btn-label"> Record</span>';
const LABEL_PLAY = '<span class="btn-label"> Play</span>';

// PLAY AND STOP ARE ONE BUTTON, SO ITS NAME FOLLOWS ITS FACE. The face swapped
// to a square and the word "Stop" while the aria-label stayed "Play", so a
// screen reader announced Play over a button that stops (parity audit, owner:
// "all yes"). One place sets the face, the class, the name and the title the
// desk tooltip reads (lib/tooltip.js adopts a re-set title), so the four can
// never disagree again.
const setPlayBtn = (on) => {
  playBtn.innerHTML = on ? '<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="6" width="12" height="12" rx="1"/></svg><span class="btn-label">Stop</span>' : ICON_PLAY + LABEL_PLAY;
  playBtn.classList.toggle('playing', on);
  playBtn.setAttribute('aria-label', playBtn.title = on ? 'Stop' : 'Play');
};

function formatDuration(ms) {
  const totalSec = Math.floor(ms / 1000);
  const m = Math.floor(totalSec / 60);
  const s = totalSec % 60;
  return m + ':' + String(s).padStart(2, '0');
}

// ---- Pause handling ---------------------------------------------------
// The 50ms cap below was hardcoded at BOTH gap sites and never surfaced, so the
// single largest thing separating "how it was drawn" from "how it plays back"
// was a magic number nobody could see or change: a drawing made with long
// thinking pauses replayed with those pauses silently squeezed out.
//
// IT TRAVELS IN THE PAYLOAD, deliberately. The PLAYER builds its timeline with
// this same function, so a device-local setting would mean the editor's Play
// and a viewer's shared link disagreed about the same Skribl. serializeSkribl()
// writes `pauseMode` and loadSkribl() adopts it, which makes the choice part of
// the work rather than part of the browser.
//
// `tight` is 50 -- the shipped behaviour -- so an unset or unknown value
// replays exactly as before.
const PAUSE_CAPS = { keep: Infinity, trim: 250, tight: 50 };
let pauseMode = 'tight';
function pauseCapMs() {
  return Object.prototype.hasOwnProperty.call(PAUSE_CAPS, pauseMode)
    ? PAUSE_CAPS[pauseMode] : PAUSE_CAPS.tight;
}
// LET IT DRY KEEPS ITS SECOND (W1, the owner's "All yes", Dec 19): the pause
// after a Let it dry (a watercolour 'done' moment the take goes on after) is
// kept up to a second whatever the pause setting, so every replay shows the
// paper drying in it (lib/watercolor.js track, LET IT DRY IN EVERY REPLAY). A
// Done's is no pause: the next take's clock starts again. One rule, ported
// word for word: inlineplayer.js buildTimeline, skribl/validation.py
// _play_times, social/drawback.py played, social/static/compose.js joined.
const LET_DRY_MS = 1000;
// The cap on the gap before point i.
function pauseAfter(list, i) { const q = list[i - 1];
  return q && q.start && q.pen === 'water' && q.wc && q.wc.do === 'done' ? Math.max(pauseCapMs(), LET_DRY_MS) : pauseCapMs(); }
function setPauseMode(m) {
  if (!Object.prototype.hasOwnProperty.call(PAUSE_CAPS, m)) return pauseMode;
  pauseMode = m;
  return pauseMode;
}

// True playback duration: sums the gaps between strokes exactly the way
// the replay does (capping any gap at the pause setting's cap, a Let it dry's
// at a second), so long idle pauses don't count.
// Build a compact playback timeline: same capped-gap logic as preview, so the
// exported video matches what Play shows (long idle pauses are compressed).
// FOLLOW THE MUSIC: its lines where its song's settings put them (the Pad works
// them out as it stands now, editor_music.js; a post says them). `own`: at the
// hand's own pace whatever its music says (what lib/musicfit.js fits, and the
// drawing's own length).
function buildPlaybackTimeline(own) {
  if (!strokes.length) return [];
  let playT = 0;
  let pen = strokes[0].pen;
  const timeline = [{ x: strokes[0].x, y: strokes[0].y, color: strokes[0].color, size: strokes[0].size, erase: strokes[0].erase, start: strokes[0].start, pen: pen, playT: 0, i: 0 }];
  for (let i = 1; i < strokes.length; i++) {
    const gap = strokes[i].t - strokes[i - 1].t;
    if (gap > 0) playT += Math.min(gap, pauseAfter(strokes, i));
    const s = strokes[i];
    if (s.start) pen = s.pen;   // a line's pen, noted on its first point
    timeline.push({ x: s.x, y: s.y, color: s.color, size: s.size, erase: s.erase, start: s.start, pen: pen, playT: playT, i: i });
  }
  // Points that arrived in one bundle play one after another, not at once
  // (lib/holdtiming.js untie(): the rule every replay shares).
  if (window.SkriblHold) SkriblHold.untie(timeline);
  // A recolour plays when it was made (lib/recolorplay.js), here on the
  // drawing's own canvas; an export puts its own canvas in `rc`.
  const R = window.SkriblRecolorPlay, out = R ? R.place(timeline, strokes, strokeGroups, recolors) : timeline;
  if (out !== timeline) out.rc = _rcLive || (_rcLive = R.player({ canvas: canvas, repaint: recolorRepaint,
    unit: () => canvas.width / (getCanvasLogicalSize().width || 1) }));
  const f = own ? null : window.padFollow ? padFollow(out) : musicFollow;
  if (f) SkriblHold.lay(out, f);
  return out;
}
let _rcLive = null;
// The drawing as just `pts` on its base, for a recolour's moment: painted at
// once, as clearAndRestore would were the base not still loading (a replay
// starts from it, so it has loaded), and without stopping a seek that is
// drawing its way there.
function recolorRepaint(pts, comp) {
  if (comp) comp.finish();
  const { width: cw, height: ch } = getCanvasLogicalSize();
  ctx.clearRect(0, 0, cw, ch);
  if (preRecordSnapshot && _baseImgCache && _baseImgCache.src === preRecordSnapshot && _baseImgCache.img.complete) {
    ctx.drawImage(_baseImgCache.img, 0, 0, cw, ch);
  }
  paintStrokesStatic(pts);
  if (comp) comp.reseed();
}
// A SHORT DRAWING DRAWN AGAIN UNDER ITS SONG (lib/holdtiming.js lay): the bare
// paper for its next time through, and before it the finished one's ink, and its
// paint, fading (`a`, how much shows). Reduce Motion has no fade.
function inkOff(comp) { recolorRepaint([], comp); }
let _ink = 1;
function inkShown(a) { if (a !== _ink) for (const c of [canvas, canvas.__water]) if (c) c.style.opacity = (_ink = a) < 1 && !matchMedia('(prefers-reduced-motion: reduce)').matches ? a : ''; }

// How long the replay is: as long as its music when it follows it, or lies under
// a whole song (editor_music.js padFollowMs); or, asked for its `own`, the
// hand's pace.
function getPlaybackDuration(own) {
  if (strokes.length < 2) return 0;
  let total = 0;
  for (let i = 1; i < strokes.length; i++) {
    const gap = strokes[i].t - strokes[i - 1].t;
    if (gap > 0) total += Math.min(gap, pauseAfter(strokes, i));
  }
  if (window.SkriblRecolorPlay) total += SkriblRecolorPlay.extra(strokes, recolors);
  return (!own && window.padFollowMs?.(total)) || total;
}

function updateDrawingTimeLabels() {
  const playMs = getPlaybackDuration();
  if (durationBadge) {
    durationBadge.textContent = formatDuration(playMs);
  }
  // The music drawer says what the loop is against the drawing (editor only).
  if (typeof syncMusicDrawer === 'function') syncMusicDrawer();
}

let recTimerInterval = null;
// Record goes back to the head of the header's controls (before Play) when a
// take ends -- it only sits beside the readout while recording.
function _recordBtnHome() {
  const actions = document.getElementById('actions');
  if (recordBtn && actions && recordBtn.parentElement !== actions) actions.insertBefore(recordBtn, actions.firstElementChild);
}

// Recording is split into begin/end helpers so the Record button, the auto-arm
// path (first stroke on a blank canvas), and a continue-take all share one code
// path. Multi-take needs NO change to the replay timeline: buildPlaybackTimeline()
// sums only capped, positive gaps between consecutive points, so appending a
// take strings it together seamlessly — the cross-take seam is a non-positive
// gap (each take restarts startTime, so the new take's first t is < the prior
// take's last t) which contributes 0ms, i.e. no dead air. Each take's first
// point keeps start:true, so on replay it draws as a fresh pen-down dot rather
// than a line connecting from wherever the previous take ended.
function beginRecording(continueTake) {
  // v208 (v207 review F4): close the Pad tune drawer before recording. The
  // recording CSS hides the ⋯ Tune is in; leaving #tuneShell open would strand an
  // expanded drawer with no visible opener. Editor-only hook (player has none).
  window._skriblClosePadTune?.();
  if (!continueTake) {
    // Fresh Skribl: snapshot whatever is already on the canvas as the static
    // base image, and start the stroke list empty. Any unrecorded ink is now
    // baked into the base, so history states can go pixel-less again.
    // NOTHING ON IT, NO PICTURE OF IT (Jan 1). A blank one had gone with every
    // drawing since the first: made while the first line waited under the
    // finger, in every save and every post, and unpacked again before an Undo
    // or a replay could begin. (A base that is there is asked too: undone to
    // nothing, a draft's own can still be on the canvas, with no content said.)
    preRecordSnapshot = hasContent || unrecordedInk || preRecordSnapshot ? drawingPixels().toDataURL() : null;
    unrecordedInk = false;
    strokes = []; strokeGroups = []; recolors = [];   // their lines are base now
    if (musicFollow) musicFollow = { ...musicFollow, marks: null };   // ...the ones put somewhere in its song too
  }
  // continueTake: keep existing strokes/strokeGroups AND the original base so the
  // new take appends on top. Never re-snapshot the base mid-Skribl, or the prior
  // takes would bake into the base and also replay (drawn twice).
  startTime = Date.now();
  // A fresh drawing's first take, or one more on top (continueTake): when it
  // began, and where its points start.
  takes = continueTake ? takes.concat([{ at: startTime, from: strokes.length }]) : [{ at: startTime, from: 0 }];
  recording = true;
  recorded = false;
  finishedRecording = false;   // unlock: recording is active
  updateCanvasLockCue();
  if (typeof exitReposition === 'function') { exitReposition(); updateRepositionUI(); }
  if (typeof pickingColor !== 'undefined' && pickingColor) stopPicking();
  // A PAPER'S TAKE ENDS ON "USE THIS PAPER" (lib/drawpaper.js; the owner's A,
  // Dec 3): in the Draw on it layer Done wears the Post button's face, the
  // check and the layer's words, and finishes the paper (the click below).
  recordBtn.innerHTML = window.SKRIBL_PAPER ? postBtn.innerHTML : ICON_STOP + LABEL_STOP;
  recordBtn.title = window.SKRIBL_PAPER ? postBtn.title : 'Finish this take';
  recordBtn.classList.add('active');
  syncRecordBtn();
  canvasWrap.classList.add('recording');
  document.body.classList.add('recording');
  document.querySelector('.header').classList.add('compact');
  recIndicator.hidden = false;
  // DONE SITS BESIDE THE READOUT while a take records (owner's choice): the
  // readout and the one control that ends it read as one unit, and settings
  // and the menu stay a pair on the right. Moved back when the take ends.
  if (recordBtn.parentElement !== recIndicator) recIndicator.appendChild(recordBtn);
  playWrap.hidden = true;
  postBtn.hidden = true;          // the recording header is its own mode; Post returns on Stop
  durationBadge.hidden = true;

  recTimer.textContent = '0:00';
  if (recPlays) recPlays.textContent = 'plays 0:00';
  clearInterval(recTimerInterval);   // defensive: never stack intervals
  recTimerInterval = setInterval(() => {
    const wall = formatDuration(Date.now() - startTime);
    // getPlaybackDuration() sums across ALL strokes, so on a continue-take the
    // "play" readout keeps counting up from the previous takes' total.
    const play = formatDuration(getPlaybackDuration());
    // Plain words, not a readout: "0:06  plays 0:01" says the second number is
    // the replay's length after pause-tightening; "0:06 · 0:01 play" said
    // nothing a first-time user could parse. Two spans, so the clock can stay
    // lit while the pen is down and the caption recedes with the rest.
    // Written only when the words change (T1, after v326): five times a second
    // the same "0:06" was written again, and each write is a new layout while
    // the pen is down.
    if (recTimer.textContent !== wall) recTimer.textContent = wall;
    if (recPlays && recPlays.textContent !== 'plays ' + play) recPlays.textContent = 'plays ' + play;
  }, 200);
}

// `quiet`: no "Saved" toast (a paper's take, ended once its layer has gone).
function endRecordingTake(quiet) {
  // Guarded, not assumed: commitActiveStroke lives in editor_draw.js, which
  // the player does not load. The player never reaches Stop, but a bare
  // call would be a ReferenceError waiting for the first path that does.
  if (window.SkriblCapture) window.SkriblCapture.commitActiveStroke();   // capture a stroke still in progress when Stop is hit
  // A take with water ends on the water, which then dries out (editor_draw.js).
  if (typeof padWaterDone === 'function') padWaterDone();
  recording = false;
  recorded = strokes.length > 0;
  // Lock the canvas only if we actually captured a replay.
  finishedRecording = recorded;
  updateCanvasLockCue();
  if (typeof updateRepositionUI === 'function') updateRepositionUI();
  recordBtn.innerHTML = ICON_RECORD + LABEL_RECORD;
  recordBtn.classList.remove('active');
  recordBtn.title = 'Start recording';
  _recordBtnHome();
  syncRecordBtn();
  canvasWrap.classList.remove('recording');
  document.body.classList.remove('recording');
  recIndicator.hidden = true;
  playWrap.hidden = !recorded;
  postBtn.hidden = false;          // back in its slot either way; only its room if the take was empty
  postBtn.disabled = !recorded;
  if (!recorded) document.querySelector('.header').classList.remove('compact');

  clearInterval(recTimerInterval);
  if (recorded) {
    updateDrawingTimeLabels();
    durationBadge.hidden = false;
    // Confirm the capture and surface multi-take: the canvas is now locked on
    // this take; the on-canvas Keep drawing pill (or Record) appends another take.
    // The words are the owner's (plain words, the posting mock): what to do
    // next, so nobody has to learn what a take is.
    if (!quiet) showToast('Saved. Play to watch it, or Keep drawing to add more', recordBtn);
    // AND SAVED IN THE STUDIO, where the person has one (lib/savedrafts.js keepSelf, the owner's yes, Dec 24).
    if (!quiet && window.SkriblSavedDrafts && window.SkriblSavedDrafts.keepSelf) window.SkriblSavedDrafts.keepSelf();
  }
  updateClearVisibility();
}

recordBtn.addEventListener('click', () => {
  // A PAPER GOES BACK AS IT STANDS, IN ONE TAP: the take's header is left as
  // it is while the layer goes, so nothing changes under the finger, and the
  // take ends once it has gone (lib/drawpaper.js). The Post button hands it
  // back (editor_post.js), or says what is missing (editor_compose.js).
  if (recording && window.SKRIBL_PAPER) {
    if (window.SkriblCapture) window.SkriblCapture.commitActiveStroke();
    postBtn.disabled = !strokes.length;
    postBtn.click();
    return;
  }
  if (recording) { endRecordingTake(); return; }
  // Leaving a preview to record: stop the preview first. stopPlayback restores
  // the complete drawing, so the new take appends onto the finished frame — not
  // a half-replayed one — and `playing` + `recording` are never both true.
  if (playing) stopPlayback();
  // If a completed take is already on the canvas, continue it as another take
  // (append) instead of wiping and starting over.
  beginRecording(strokes.length > 0);
});

// The on-canvas "+ Keep drawing" pill is the same append the Record button does.
// It only exists while the lock is on (updateCanvasLockCue), so `recording`
// can't be true here; the playing guard covers a tap racing the replay's end.
addTakePill.addEventListener('click', () => {
  if (recording) return;
  if (playing) stopPlayback();
  beginRecording(strokes.length > 0);
});


function clearCanvas() {
  stopPlayback();
  // A restore stopPlayback began for the drawing being cleared, its base still
  // decoding, must not land on the next one (after v326, the Pad review: a
  // draft opened over a drawing never played had its see-through strokes
  // painted twice, alpha 192 for 128, by the old decode and then its own).
  restoreSeq++;
  if (typeof stopLoopPreview === 'function') stopLoopPreview();   // editor_music.js's
  const { width: cw, height: ch } = getCanvasLogicalSize(); ctx.clearRect(0, 0, cw, ch);
  canvasWrap.style.backgroundColor = bgColor;
  strokes = []; strokeGroups = []; recolors = []; wrapAt = 0;
  // Nothing is left to recolour (editor_tools.js; the player has none).
  if (window.SkriblPadRecolor) SkriblPadRecolor.disarm();
  recorded = false;
  hasContent = false;
  finishedRecording = false;   // unlock: canvas is drawable again
  updateCanvasLockCue();
  updateEmptyHint();
  preRecordSnapshot = null;
  unrecordedInk = false;   // the canvas is blank: nothing left the list can't rebuild
  undoStack = [];
  redoStack = [];
  undoBtn.disabled = true;
  redoBtn.disabled = true;
  durationBadge.hidden = true;
  playWrap.hidden = true;
  postBtn.hidden = false;          // its slot is kept, the button not to be seen until the next take
  postBtn.disabled = true;
  document.querySelector('.header').classList.remove('compact');
  updateClearVisibility();
  if (ZoomView) ZoomView.fit();
  clearBackup = null;                       // a fresh clear/reset invalidates any prior undo snapshot
  if (typeof updateClearUndoBtn === 'function') updateClearUndoBtn();
}

// "Clear drawing" wipes the undo stack, so a normal undo can't bring it back.
// Snapshot before clearing (in the button handler) and let this restore it.
function updateClearUndoBtn() { const b = document.getElementById('clearUndoBtn'); if (b) b.disabled = !clearBackup; }
function restoreClear() {
  if (!clearBackup) return;
  restoreHistoryState(clearBackup);
  // Clearing nulled preRecordSnapshot; bring the state's own base back with
  // it, so a replay of the restored drawing paints the base it was drawn on
  // (the old pixel-only restore left the base out of any later replay).
  preRecordSnapshot = clearBackup.base || null;
  strokes = clearBackup.strokes.slice();
  strokeGroups = clearBackup.strokeGroups.slice();
  recolors = (clearBackup.recolors || []).slice();
  syncStateAfterHistoryChange(clearBackup.hasContent);
  clearBackup = null; updateClearUndoBtn();
  if (typeof showToast === 'function') showToast('Drawing restored', null);
}
(function () { const b = document.getElementById('clearUndoBtn'); if (b) b.addEventListener('click', restoreClear); })();

function stopPlayback() {
  playing = false;
  scrubbing = false;
  playSeek = null;   // the copies go with the replay that took them
  playPaused = false;
  inkShown(1);
  document.body.classList.remove('playback-paused');
  setPlayBtn(false);
  if (audioEl) audioEl.pause();
  if (typeof stopWebAudioLoop === 'function') stopWebAudioLoop();
  // Play's hold on the iOS playback session ends here -- unless Preview Loop
  // is running, which still wants it.
  if (!previewingLoop && window.SkriblAudioSession) window.SkriblAudioSession.release();
  hideEditorNib();
  hideScrub();
  document.body.classList.remove('replaying');
  // A preview stopped part-way leaves the canvas half-redrawn. Restore the whole
  // finished drawing so Record (append), Post, and undo all act on the complete
  // frame — never a partial one. (At a natural end the frame is already complete,
  // so this just repaints the same pixels; the base image is cached, so it's a
  // synchronous, flicker-free redraw.)
  if (strokes.length) clearAndRestore(() => paintStrokesStatic(strokes));
  // The Pad's own water again, as it stands (editor_draw.js), or none.
  if (water && water.seek) { water.sleep && water.sleep(); water = window._skriblPadWater ? window._skriblPadWater() : null; layWater(); }
  updateDrawingTimeLabels();   // restore the duration badge to the total length
}

// The editor Play preview mirrors the posted player's replay bead so what you
// see before posting matches what viewers get. Reuses the player's .player-nib
// styling; positioned over the editor canvas with the same author->display
// mapping getPos uses (independent x/y so it lands exactly on the stroke).
let editorNib = null;
function ensureEditorNib() {
  if (!editorNib) {
    editorNib = document.createElement('div');
    editorNib.className = 'player-nib';
    editorNib.hidden = true;
    canvasWrap.appendChild(editorNib);
  }
  return editorNib;
}
function positionEditorNib(p) {
  const nib = ensureEditorNib();
  if (!p) { nib.hidden = true; return; }
  const rect = canvas.getBoundingClientRect();
  const lg = getCanvasLogicalSize();
  const sx = lg.width > 0 && rect.width > 0 ? rect.width / lg.width : 1;
  const sy = lg.height > 0 && rect.height > 0 ? rect.height / lg.height : 1;
  // From the canvas's own corner, which is the frame's only on the page: in
  // full screen the frame is the screen and the canvas sits in its middle.
  const wr = canvasWrap.getBoundingClientRect();
  nib.style.left = (rect.left - wr.left + p.x * sx) + 'px';
  nib.style.top = (rect.top - wr.top + p.y * sy) + 'px';
  nib.classList.toggle('erase', !!p.erase);
  if (!p.erase) nib.style.setProperty('--nib-rgb', nibRGB(p.color));
  nib.hidden = false;
}
function hideEditorNib() { if (editorNib) editorNib.hidden = true; }

// Cache the decoded base snapshot so repeated redraws (rapid player scrubbing,
// preview restarts) are synchronous. Without this, each call spun up a fresh
// Image with an async onload; during a fast scrub older onloads could resolve
// after newer ones and paint a stale frame. First call for a given snapshot is
// still async (one decode); every call after it draws immediately.
let _baseImgCache = null;   // { src, img }
let restoreSeq = 0;         // monotonic — only the newest call's async paint wins
// clearAndRestore() would paint at once: no base image is left to decode, so
// no older call's paint can still be on its way.
function baseReadyNow() {
  return !preRecordSnapshot
    || !!(_baseImgCache && _baseImgCache.src === preRecordSnapshot && _baseImgCache.img.complete);
}
function clearAndRestore(callback) {
  seekStop();   // a race would draw on over the base
  if (window.SkriblRecolorPlay) SkriblRecolorPlay.stopAll();   // ...and a recolour's run over the drawing
  const seq = ++restoreSeq;
  const { width: cw, height: ch } = getCanvasLogicalSize();
  ctx.clearRect(0, 0, cw, ch);
  if (preRecordSnapshot) {
    if (_baseImgCache && _baseImgCache.src === preRecordSnapshot && _baseImgCache.img.complete) {
      ctx.drawImage(_baseImgCache.img, 0, 0, cw, ch);
      callback();
      return;
    }
    const img = new Image(), src = preRecordSnapshot;
    img.onload = () => {
      // Cached under the base it decoded, not whichever is current when it
      // lands: a new drawing's base could otherwise map to the old picture.
      _baseImgCache = { src, img };                      // cache regardless, so later calls are sync
      if (seq !== restoreSeq) return;                    // superseded by a newer scrub/play — don't paint
      ctx.clearRect(0, 0, cw, ch);
      ctx.drawImage(img, 0, 0, cw, ch);
      callback();
    };
    img.src = preRecordSnapshot;
  } else {
    callback();
  }
}

// ---- Editor replay + scrubbable play bar ----
// Hoisted state so the seek + scrub handlers (outside the click closure) share it.
// ---- Replay speed -----------------------------------------------------
// A CHOICE AND A RATE. `replayChoice` is what was picked: one of
// lib/replayline.js's RATES (¼× to 16×) or 'fit'. `replayRate` is the number
// the clock multiplies by, which for Fit depends on how long the replay is, so
// it is worked out again whenever that length is known (the Pad's Play, the
// player's load). Everything downstream reads the number and never the choice.
//
// Not in the payload. What the AUTHOR picks for viewers travels as `playSpeed`
// (authorSpeed below) and only says where a viewer starts; this is the act of
// looking, and serializeSkribl() must never learn about it -- there is a pin on
// exactly that. The Pad remembers its own last pick (editor_draw.js); the
// player starts where the author chose.
//
// The stored `t` values are never touched. Only the replay CLOCK is scaled, so
// a fast preview cannot rewrite the timing that is the artifact.
let replayChoice = 1, replayRate = 1;
function setReplayRate(c, playMs) {
  replayChoice = c;
  return (replayRate = window.SkriblReplayLine ? SkriblReplayLine.rate(c, playMs) : 1);
}
// THE MUSIC KEEPS UP BETWEEN HALF AND DOUBLE, and is a bed outside them
// (lib/replayline.js songRate, the rule a post's player keeps too). The
// drawing still ends the music (WALL-CLOCK durations everywhere).
function musicRate() { return SkriblReplayLine.songRate(replayRate, songPick); }
// The viewer's own pick for the song's speed ('with', 'own' or null: the rule),
// from the Song pill with the speeds (lib/replayline.js).
let songPick = null;
// The author's pick for viewers, as loadSkribl() found it ('auto', 'drawn',
// 'fit' or a rate; undefined on a post from before it existed).
let authorSpeed;
// ...and whether it plays once or on a loop (the Post sheet's Plays,
// lib/postsheet.js): `playLoop: true` in the payload, absent for Once, as
// every drawing played before the pick existed. The drawing's own: a new one
// starts at Once (editor_menu.js resetAll), and Undo brings the pick back
// with the drawing (loadSkribl).
let authorLoop;
// WRAP, A MOMENT (DECISIONS.md, "Wrap, mocked", answer 1): how many of the
// drawing's points show before Play, at the end of a line; 0 is the finished
// drawing. Chosen on the Post sheet (editor_post.js), kept with the drawing
// as `wrap: { at }`, and the link page rests on it until Play. wrapPoints()
// answers 0 for anything that is not a line's end in this drawing, so an
// undo or a new line after it never leaves a wrap cut through a stroke.
let wrapAt = 0;
function wrapPoints() {
  const n = wrapAt | 0;
  return n > 0 && n < strokes.length && strokes[n] && strokes[n].start ? n : 0;
}

let playTimeline = null, playTotal = 0, playStart = 0, playIndex = 0, playComp = null;
const playScrub = document.getElementById('playScrub');
const playScrubFill = document.getElementById('playScrubFill');

let padStrip = null;   // editor_draw.js: the Pad's scrubber (lib/replayline.js)
function setScrubProgress(frac) {
  if (playScrubFill) playScrubFill.style.width = Math.max(0, Math.min(1, frac)) * 100 + '%';
  if (padStrip) padStrip.paint(frac);
  if (playScrub && window.SkriblScrub) window.SkriblScrub.sync(playScrub, frac);
}
function positionScrub() {
  // Hang the bar just below the canvas, matched to its width — flush to the
  // bottom edge so it reads as dropping down from the canvas frame.
  if (!playScrub || playScrub.hidden || !canvasArea) return;
  const a = canvasArea.getBoundingClientRect();
  const w = canvasWrap.getBoundingClientRect();
  // Phones: the toolbar fades out for a replay but keeps its band, so the
  // canvas never resizes, and that band sat EMPTY under a bar pressed against
  // the canvas rim (owner, iPhone). The band is where the thumb is: the
  // scrubber moves into it, toolbar-wide and centred.
  const t = document.getElementById('toolBar').getBoundingClientRect();
  const inBar = innerWidth <= 640 && t.height > 0;
  playScrub.classList.toggle('in-bar', inBar);
  if (inBar) {
    playScrub.style.left = (t.left - a.left + 16) + 'px';
    playScrub.style.width = (t.width - 32) + 'px';
    playScrub.style.top = (t.top + t.height / 2 - a.top - playScrub.offsetHeight / 2) + 'px';
    return;
  }
  // Inset by the frame's corner radius at BOTH ends so the bar spans only the
  // flat part of the canvas bottom. Full width put its ends level with the
  // rounded corners, where the frame has already curved away. Read from the
  // token so it stays correct if --r-frame changes.
  const _r = parseFloat(getComputedStyle(document.documentElement)
                          .getPropertyValue('--r-frame')) || 14;
  const _inset = Math.min(_r, w.width / 4);   // never eat the whole bar
  playScrub.style.left = (w.left - a.left + _inset) + 'px';
  playScrub.style.width = Math.max(0, w.width - _inset * 2) + 'px';
  playScrub.style.top = (w.bottom - a.top) + 'px';
}
function showScrub() {
  if (!playScrub) return;
  playScrub.hidden = false;
  setScrubProgress(0);
  positionScrub();
  requestAnimationFrame(() => playScrub.classList.add('show'));
}
function hideScrub() {
  if (!playScrub) return;
  playScrub.classList.remove('show');
  playScrub.hidden = true;
  // No reset to 0 here: the bar fades out as it stands (styles.css), and
  // showing it again zeroes it first.
}

// Where the glowing dot is with the points before `i` drawn: on the last of
// them, or nowhere before the first and while the finished drawing rests under
// its song (lib/holdtiming.js lay).
function nibOf(tl, i) { return i > 0 && !(tl[i] && tl[i].rest) ? tl[i - 1] : null; }

function editorReplayFrame() {
  if (!playing || playPaused) return;   // paused: resumePlayback() starts the loop again
  // Frozen at the scrub position, and while a far jump races there (its
  // landing re-anchors the clock, editorSeek).
  if (scrubbing || seekRacing()) { requestAnimationFrame(editorReplayFrame); return; }
  // Scaled CLOCK, not scaled data: elapsed wall time is converted into position
  // along the drawing's own timeline. The badge and the scrub bar therefore keep
  // reading in the drawing's time, which is what the author is judging.
  let elapsed = (performance.now() - playStart) * replayRate;
  if (playTimeline.thru) elapsed = padInTime(elapsed);   // by its song's clock (editor_music.js)
  if (playTimeline.water && !(audioEl && musicEnabled)) elapsed = waterHold(playTimeline, elapsed, d => playStart += d);
  if (durationBadge && !durationBadge.hidden) {
    // Written when its second changes, not every frame: each write is a
    // mutation the header's fit (initBrandFit) answers with a layout.
    const t = formatDuration(Math.min(elapsed, playTotal));
    if (durationBadge.textContent !== t) durationBadge.textContent = t;
  }
  setScrubProgress(playTotal ? elapsed / playTotal : 1);
  // The copies a later scrub starts from are taken as playback passes them.
  playIndex = replayStep(playSeek, playTimeline, playIndex, elapsed, playComp);
  positionEditorNib(nibOf(playTimeline, playIndex));
  if (playIndex < playTimeline.length) {
    requestAnimationFrame(editorReplayFrame);
  } else {
    // The water dries out before the replay ends, as it did after its Done.
    if (!waterEnd(playTimeline)) { requestAnimationFrame(editorReplayFrame); return; }
    if (playComp) { playComp.finish(); playComp.present(); }
    // The Pad's Repeat (editor_draw.js) rounds again rather than stop.
    if (window.replayAgain?.()) return;
    stopPlayback();
  }
}

// Seek to a fraction of the replay (seekCanvas). lastTargetMs carries the
// position so the running loop resumes from there on scrub release. The bar
// and the badge say it at once, while a far first jump races there, and the
// clock is held there until it lands: whatever reads it meanwhile -- a pause,
// a new speed, a drag on the drawing -- gets the place it was pointed, and the
// replay carries on from it.
function editorSeek(frac) {
  if (!playing || !playTimeline) return;
  frac = Math.max(0, Math.min(1, frac));
  lastTargetMs = playTotal * frac;
  setScrubProgress(frac);
  if (durationBadge && !durationBadge.hidden) {
    const t = formatDuration(Math.min(lastTargetMs, playTotal));
    if (durationBadge.textContent !== t) durationBadge.textContent = t;
  }
  const at = (i, comp) => {
    playIndex = i; playComp = comp;
    playStart = performance.now() - lastTargetMs / replayRate;
    positionEditorNib(nibOf(playTimeline, playIndex));
  };
  seekCanvas(playSeek, playTimeline, lastTargetMs, playIndex, playComp, at, at);
}

playBtn.addEventListener('click', () => {
  if (recording) return;   // can't preview mid-take (Play is hidden while recording; guard anyway)
  if (pickingColor) stopPicking();   // no lens over the replay
  if (typeof stopLoopPreview === 'function') stopLoopPreview();
  if (playing) { stopPlayback(); return; }
  playTimeline = buildPlaybackTimeline();
  if (!playTimeline.length) return;
  playSeek = window.SkriblSeekCache ? SkriblSeekCache.make(canvas, playTimeline) : null;
  // A replay paints its own water from the drawing (lib/watercolor.js track);
  // the Pad's, as drawn, comes back when it stops (stopPlayback).
  playTimeline.water = waterFor(strokes, playTimeline);
  if (playTimeline.water) { water = playTimeline.water; layWater(); }
  // THE SILENT SWITCH. iOS mutes Web Audio while the ringer switch is off
  // unless a playback session is held (lib/audiosession.js). Preview Loop
  // claimed it and Play did not, so on a phone set to silent the take played
  // without its music while Preview Loop was heard (owner, v315). Claimed on
  // this tap, only when there is music; stopPlayback() releases it.
  //
  // AND CLAIMED BEFORE THE UNLOCK BELOW, in Preview Loop's order. The first
  // version of this fix claimed AFTER unlockWebAudio(), and the owner's
  // silenced iPhone still played without music: a context resumed while the
  // session is still ambient can stay on the silenced route. verify_audiosession
  // section 8 pins the order on both editors.
  if (audioEl && window.SkriblAudioSession) window.SkriblAudioSession.claim();
  unlockWebAudio();   // F3: inside the gesture — clearAndRestore below may not
                      // call back until an Image decode has resolved, long
                      // after iOS stops treating this as a user activation.
  playing = true;
  setPlayBtn(true);
  document.body.classList.add('replaying');
  playTotal = playTimeline[playTimeline.length - 1].playT;
  setReplayRate(replayChoice, playTotal);   // a Fit depends on the length just built
  showScrub();

  // The Pad's Repeat begins each round again as this does (editor_draw.js
  // replayAgain, there for this file's bytes, which the player pays for).
  clearAndRestore(() => {
    playIndex = 0;
    const beginFrames = () => {
      playComp = strokeCompositor(ctx, canvas);
      playStart = performance.now();
      requestAnimationFrame(editorReplayFrame);
    };
    if (audioEl && musicEnabled && typeof playMusicLooped === 'function') {   // editor_music.js's
      // The DRAWING's length, against the drawing's own clock (editor_music.js
      // drawingAt), so a 2x preview stops the music when the drawing ends
      // rather than half a take later -- and a speed changed mid-play, from
      // the line, or a scrub back moves that end with it. The source's own
      // playbackRate follows musicRate() in startWebAudioLoop().
      playMusicLooped(playTotal, beginFrames);
    } else {
      beginFrames();
    }
  });
});

// The scrubber's pointer side -- the drawing's shape in the bar, fine scrub
// and dragging the drawing -- is lib/replayline.js's, wired by editor_draw.js
// (editor-only); it sets padStrip, which setScrubProgress paints. What stays
// here is what the player's copy of this file already pays for.
if (playScrub) {
  window.addEventListener('resize', () => { if (playing) positionScrub(); });
  // The keyboard half. This div DECLARED role="slider" with valuemin/valuemax
  // and had no tabindex, no valuenow and no key handler — a control announced
  // to a screen reader that could not be focused or moved. See
  // lib/scrubkeys.js. Seeking uses the same editorSeek() the pointer path
  // does, so the two cannot diverge.
  if (window.SkriblScrub) {
    window.SkriblScrub.attach(playScrub, {
      seek: editorSeek,   // which holds the clock where it lands
      frac: () => (playTotal ? lastTargetMs / playTotal : 0),
    });
  }
}

// The Post button opens the composer sheet — wired in initPostComposer() below.

// ---------- Overflow menu / help drawer ----------
// Moved to editor_menu.js, loaded only by the editor template. The cut stops
// short of initBrandFit() below, which the PLAYER executes — its inner fit()
// is why the header brand collapses correctly on a shared link.
(function initBrandFit() {
  const brand = document.querySelector('.brand, .side-pill');      // (the pill gives way by itself, to 99px, and is never put away)
  const actions = document.getElementById('actions');
  const header = document.querySelector('.header');
  if (!brand || !actions || !header) return;
  // NOT `scrollWidth > clientWidth`. That detects the cluster pushing PAST the
  // header's edge -- but on a phone the header's controls are laid out ON TOP
  // of the wordmark, so nothing pushes past anything: at 375 the tune glyph
  // paints over the "d" of "Pad" and at 320 both the glyph and the record dot
  // sit INSIDE the wordmark, while scrollWidth stays equal to clientWidth and
  // the collapse never fires. Measure the actual thing: does the first control
  // clear the wordmark's right edge with a real gap? Overflow is still checked
  // as a second test.
  // 8, not 12: measured at 375 with a take saved, the fully-collapsed cluster
  // clears the brand by 5px before the gap step and 8+ after it. A 12px floor
  // forces Post to drop its label at 375 for 4px of air; 8 keeps the word on
  // the phone that matters most and still shows daylight past the mark.
  const MIN_GAP = 8;   // px between the brand (mark or wordmark) and the first control
  function firstControlLeft() {
    let left = Infinity;
    for (const el of actions.querySelectorAll('button, a')) {
      if (el.hidden || el.closest('[hidden]')) continue;
      const r = el.getBoundingClientRect();
      if (r.width > 0) left = Math.min(left, r.left);
    }
    return left;
  }
  const collides = () => {
    const b = brand.getBoundingClientRect();
    const first = firstControlLeft();
    // What matters is the BRAND, not the cluster's own box: with
    // justify-content:flex-end an over-full cluster overflows leftward, and
    // that is fine right up until it reaches the brand's gap. (A first draft
    // also tested the cluster's box edge, and at 430 it shed Post's label for
    // an overflow of 3px into a margin the user cannot see.)
    return first < b.right + MIN_GAP
        || header.scrollWidth > header.clientWidth + 1;
  };
  function fit() {
    brand.classList.remove('brand-collapsed');           // reveal, then measure
    header.classList.remove('rec-collapsed');
    header.classList.remove('gap-collapsed');
    header.classList.remove('post-collapsed');
    // Pixel-snap the cluster. The wordmark's text width is fractional (the
    // brand's right edge measured 435.65625 at 1280) and justify-content:
    // flex-end hands that fraction straight to the cluster's x (715.609375),
    // where the buttons' rounded corners then anti-alias differently between
    // two renders of BYTE-IDENTICAL CSS — verify_cssplit's editor-pad scene
    // failed twice on a 4x34 strip at exactly this button's edge, 1-3 RGB per
    // pixel, corners only. Rounding the actions box to whole pixels removes
    // the sensitivity at its source instead of loosening a zero-tolerance
    // pixel test that is right to be zero-tolerance.
    // With flex:1 + flex-end the buttons are packed to the RIGHT edge, so
    // their x is (right edge - content width); a margin on the box shifts
    // nothing. What is fractional is the content width itself (252.390625:
    // the labelled Record/Post pills size to their text). So the snap goes on
    // the flex item's right side: a fractional padding-right that makes the
    // content start on a whole pixel. Cheap, invisible, idempotent.
    actions.style.paddingRight = '';
    const first = firstControlLeft();
    const frac = Number.isFinite(first) ? first % 1 : 0;
    if (frac) actions.style.paddingRight = (parseFloat(getComputedStyle(actions).paddingRight) || 0) + frac + 'px';
    // Shed in order of how little it costs, re-measuring after each, and stop
    // as soon as nothing collides. The mark is shed LAST, not first: the brand
    // is logo-only (there is no wordmark behind it), so collapsing it leaves
    // the header with nothing naming the surface, which costs more than any
    // button's word. Measured at 390 with a take saved: the mark is 21px
    // over-full on its own; Record is already icon-only there (the
    // `:has(#playWrap)` rule), the gap step frees 8, and Post's label frees
    // 47 — so dropping Post's word is what buys the mark its place (+34).
    //
    // Two passes, because "shed the mark last" alone would be worse than the
    // bug at narrow widths. At 360 the mark cannot fit even with every label
    // gone (+4 against an 8px floor), so a single ordered pass would spend
    // Post's word AND still lose the mark. Pass A tries to keep the mark; if
    // it still does not fit, pass B puts the labels back and drops the mark
    // instead, which is what 320/344/360 actually want.
    // Shed order follows which action is CURRENT. While Post is disabled
    // (nothing to post yet) its word is the cheapest thing on the bar — a
    // dimmed pill reads fine as an icon, and Record's word is the one a
    // first-time user needs. Once a take exists the order flips back:
    // Record is already icon-only by then (the `:has(#playWrap)` rule) and
    // Post's word is the primary action's name.
    // (The MODE was shed here too, a 'tag-collapsed' step, while it stood in the
    // lockup: its ~55px went before any second label. It has taken no room on the
    // bar since Dec 23.)
    // IN THE DRAW ON IT LAYER POST'S WORDS ARE KEPT BEFORE THE MARK (the
    // owner's A, Dec 3): "Use this paper" is the only thing saying how the
    // paper is finished, and the layer's pill names the surface under the
    // header. So Post's word is shed only after the mark, in the second pass.
    const pb = document.getElementById('postBtn');
    const keepPost = !!window.SKRIBL_PAPER;
    const steps = (pb && pb.disabled && !keepPost)
      ? ['post-collapsed', 'rec-collapsed', 'gap-collapsed']
      : ['rec-collapsed', 'gap-collapsed', 'post-collapsed'];
    for (const s of steps) if (collides() && !(keepPost && s === 'post-collapsed')) header.classList.add(s);
    if (collides()) {
      header.classList.remove('rec-collapsed');
      header.classList.remove('gap-collapsed');
      header.classList.remove('post-collapsed');
      brand.classList.add('brand-collapsed');
      for (const s of steps) if (collides()) header.classList.add(s);
    }
    // FIT HEARS ITSELF. The padding snap above writes actions' style, which
    // the observer below watches, so every fit queued the next -- forever,
    // from page load -- and each outside change (a class, the replay's badge
    // ticking) started one more such chain beside it. Measured on the Pad at
    // rest: 3 fits a frame; after one replay, about 58, every one of them a
    // forced layout, on a page that looked idle. Taking the records drops
    // only this fit's own writes: anything else was delivered before the
    // frame this runs in.
    if (mo) mo.takeRecords();
  }
  let mo = null;
  const refit = () => requestAnimationFrame(fit);   // measure after layout settles
  if (typeof ResizeObserver !== 'undefined') {
    const ro = new ResizeObserver(refit);
    ro.observe(actions);          // record→stop, post/play appearing, etc.
    ro.observe(header);           // viewport / layout changes
  } else {
    window.addEventListener('resize', refit);
  }
  // Buttons appear/disappear by toggling `hidden` — catch those too.
  if (typeof MutationObserver !== 'undefined') {
    mo = new MutationObserver(refit);
    mo.observe(actions, {
      subtree: true, childList: true, attributes: true,
      attributeFilter: ['hidden', 'class', 'style', 'disabled'],
    });
  }
  requestAnimationFrame(fit);
})();

// How it works: its sections and its search, one implementation for both
// editors in lib/helpsearch.js (the accordions moved there in v320).
// (How it works' search is started as its scripts arrive: _skribl_vendor.html, skriblLoadHelp.)

// --- Music upload + trim ---
// The drawer WIRING moved to editor_music.js (editor-only). What remains here
// is state and the functions the player reaches through loadSkribl.
const musicInput = _authoringCtl('musicInput', 'input');
// Selection tokens (review round 9, #1). Adding `await` to these handlers created
// a race that did not exist when they were synchronous: a slow decode of file A
// could finish AFTER the user picked B and overwrite it. Each slot has a counter
// bumped on every selection AND every removal; a handler that returns from its
// await with a stale token drops its result silently — including its toast, since
// complaining about a file the user already replaced is noise.
let musicSelectionSeq = 0;
let photoSelectionSeq = 0;
const musicPanel = document.getElementById('musicPanel');
const musicRemove = _authoringCtl('musicRemove');

let audioEl = null;
let audioDuration = 0;
let trimStart = 0;
let trimEnd = 0;

function clampTrim() {
  // Clamp half of the old updateTrimUI, split out so it runs on the PLAYER too.
  // It is the single choke point enforcing the loop cap on load: put it behind
  // a player-mode guard and a shared link can play a loop longer than either
  // editor allows. Returns false when there is nothing to clamp.
  // (This file ships uncompressed to every visitor — see START-HERE for the
  // full reasoning rather than carrying it here.)
  if (!Number.isFinite(audioDuration) || audioDuration <= 0) return false;
  // Guard against NaN/invalid trim values sneaking in from a drag/nudge edge
  // case — clamp both to a valid range so a bad value can't propagate.
  if (!Number.isFinite(trimStart)) trimStart = 0;
  if (!Number.isFinite(trimEnd)) trimEnd = Math.min(audioDuration, trimStart + Math.min(20, audioDuration));
  const minLoop = 0.01;
  trimStart = Math.max(0, Math.min(trimStart, Math.max(0, audioDuration - minLoop)));
  trimEnd = Math.max(trimStart + minLoop, Math.min(trimEnd, audioDuration));
  // Single choke point for the cap, matching Flip. Pad enforced the <=20s
  // limit in its drag and nudge paths only, so a loop that arrived any OTHER
  // way — a load, a draft restore, a re-add — kept whatever length it came
  // with. Measured before this line: a 60s loop through updateTrimUI stayed
  // 60s on Pad and became 20s on Flip.
  const _maxLoop = window.SkriblLoopTrim.MAX_LOOP_SECONDS;
  if (trimEnd - trimStart > _maxLoop) trimEnd = trimStart + _maxLoop;
  return true;
}

function updateTrimUI() {
  // Clamp always. The drawer paints from the clamped loop (lib/musicdrawer.js:
  // the timeline, the lines and the picks); the player has no drawer, which is
  // what the typeof guard is for.
  if (!clampTrim()) return;
  if (typeof syncMusicDrawer === 'function') syncMusicDrawer();
}

// Sliding-pill highlight for a segmented group built by script: hands it to
// lib/segslider.js, which gives it a pill if it has none and slides it under
// whichever button is selected. A group with NO selected button hides the
// pill. Guarded, so the player, which loads app.js but not the lib, runs this
// file without throwing.
function attachSegSlider(group){ if(window.SkriblSegSlider) window.SkriblSegSlider.attach(group); }

let audioCtx = null;
let currentAudioBuffer = null;
let loopCrossfadeMs = 0;   // loop crossfade length in ms (0 = off); see buildTrimmedLoopWav
// THE DRAWING FOLLOWS ITS MUSIC (lib/musicfit.js; the owner's "Music yes to
// your picks", Dec 22), or null: { near, times?, marks?, off? }, and in a post
// { at, ms } too, where each line goes (lib/holdtiming.js lay()). The song's
// own setting: it comes and goes with it.
let musicFollow = null;
// The song's tapped tempo, { bpm, phase } or null (Tap the beat,
// lib/musicdrawer.js): saved with the song in the drafts, never posted.
let musicTempo = null;
// Cut on silence (lib/audioloop.js cutFrames): both ends of a clean cut move
// together, a few thousandths, to where the loop joins without a click. On for
// a new song; a draft keeps its own, and one saved before it had none (off).
// The player's is off: its clip was cut when it was posted.
let loopCutOnSilence = false;

const musicUploadBtn = _authoringCtl('musicUploadBtn');
const musicDetail = document.getElementById('musicDetail');
const musicTabDot = document.getElementById('musicTabDot');






const toast = document.getElementById('toast');
// Media format policy + byte checks now live in lib/media_validation.js
// (loaded before this file). Aliases there keep these call sites unchanged.

let toastTimer = null;
let toastHideTimer = null;   // the 200ms post-fade hidden=true; must be cancellable

function showToast(msg, anchorEl, action) {
  // `action` is an optional { label, onClick } that renders a tappable button
  // inside the toast — used for offering an undo on destructive actions. Note
  // .toast is pointer-events:none so it never blocks the canvas; .toast-action
  // re-enables pointer events on itself only.
  clearTimeout(toastHideTimer);     // a replacement toast must survive the
                                    // outgoing one's pending hide
  toast.hidden = false;
  toast.textContent = msg;          // also clears any previous action button
  let holdMs = 2800;
  if (action && action.label && typeof action.onClick === 'function') {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'toast-action';
    btn.textContent = action.label;
    btn.addEventListener('click', () => {
      clearTimeout(toastTimer);
      toast.classList.remove('show');
      toastHideTimer = setTimeout(() => { toast.hidden = true; }, 200);
      // Runs AFTER the hide is scheduled, so if it shows a follow-up toast
      // (Undo -> Redo) that toast clears the pending hide on its way in.
      action.onClick();
    });
    toast.appendChild(btn);
    holdMs = 7000;                  // an offer to undo needs time to read and reach
  }
  toast.style.bottom = 'auto';
  toast.style.top = '';

  // A TOAST NEVER COVERS A CONTROL (owner's audit, v315). Two things put it
  // on one. An anchor that is HIDDEN when the toast fires -- Record once the
  // take has ended, the music upload button once a track is loaded -- measures
  // 0x0 at the top of the page, so "Take saved" landed on the header (on iPad,
  // over the very Play it tells you to press) and "Loop set to your drawing
  // length" on the toolbar. And the no-anchor case pinned itself to the top of
  // the screen, which is where the header is. So: an anchor with no box counts
  // as no anchor; the fallback sits just under the header; and a placement
  // that would still overlap the header or the toolbar takes the fallback.
  const box = (el) => {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    return (r.width || r.height) ? r : null;
  };
  const anchorRect = box(anchorEl), head = document.querySelector('.header');
  // And under the toolbar wherever a toast just under the header would
  // reach it: a drawer scrolled into has it right under the header, pinned
  // there (lib/drawerdetent.js), and the fallback sat on its tools, the
  // other place this rule keeps clear. (The player has no toolbar:
  // toolBarEl is null there.)
  const belowHeader = () => {
    const h = box(head), d = box(toolBarEl);
    let y = h && h.bottom > 0 ? h.bottom : 0;
    if (y && d && d.top < y + 8 + toast.offsetHeight) y = Math.max(y, d.bottom);
    toast.style.position = 'fixed';
    toast.style.top = y ? Math.round(y + 8) + 'px' : 'calc(16px + env(safe-area-inset-top))';
  };
  if (anchorRect) {
    toast.style.position = 'absolute';
    const appRect = document.querySelector('.app').getBoundingClientRect();
    const rect = anchorRect;
    const mid = rect.top - appRect.top + rect.height / 2;
    // Position above or below the anchor depending on space
    toast.style.top = (mid > appRect.height / 2 ? rect.top - appRect.top - 50 : rect.bottom - appRect.top + 10) + 'px';
    const t = toast.getBoundingClientRect();
    const hits = (el) => {
      const r = box(el);
      return r && t.top < r.bottom && t.bottom > r.top && t.left < r.right && t.right > r.left;
    };
    if (hits(head) || hits(toolBarEl)) belowHeader();
  } else {
    belowHeader();
  }

  requestAnimationFrame(() => toast.classList.add('show'));
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toast.classList.remove('show');
    toastHideTimer = setTimeout(() => { toast.hidden = true; }, 200);
  }, holdMs);
}



function isImageFile(file) {
  // Mirrors ALLOWED_IMAGE_SUBTYPES in app.py — see the note above.
  if (skriblHasUsableMime(file)) return SKRIBL_IMAGE_MIMES.has(file.type.toLowerCase());
  return SKRIBL_IMAGE_EXTENSIONS.test(file.name || '');
}





// Preview Loop's flag. stopPlayback reads it, and the player reaches
// stopPlayback through loadSkribl, so it stays here. The music drawer's
// controls (the loop's edges and nudges, Match Drawing Time, Preview Loop and
// Test Seam) are lib/musicdrawer.js's, shared with Flip, and Play's music loop
// is editor_music.js's: the player loads neither.
let previewingLoop = false;

// --- Eraser cursor ---
function updateEraserCursor(x, y) {
  // size is in authored (logical) px; the canvas may be displayed smaller, so
  // scale the on-screen cursor to match the real erased footprint.
  const rect = canvas.getBoundingClientRect();
  const lg = getCanvasLogicalSize();
  const scale = lg.width > 0 && rect.width > 0 ? rect.width / lg.width : 1;
  const cursorSize = _eraserSize(size, true) * scale;
  eraserCursor.style.width = cursorSize + 'px';
  eraserCursor.style.height = cursorSize + 'px';
  eraserCursor.style.left = x + 'px';
  eraserCursor.style.top = y + 'px';
}




const photoUploadBtn = _authoringCtl('photoUploadBtn');
const photoBgImg = document.getElementById('photoBgImg');
const photoInput = _authoringCtl('photoInput', 'input');

// Fill / Fit / Stretch from a STORED value. lib/photofit.js is the one reader
// of that vocabulary -- Flip spells Stretch 'fill', and a draft can carry any
// casing -- and Pad's own spelling is its canonical one. Compared raw, a value
// that was not Pad's exact spelling lit NO option on a restore (the pick-one
// census). Without the lib (the player) the value is taken as it was.
function normalPhotoFit(f) {
  return window.SkriblPhotoFit ? window.SkriblPhotoFit.normalise(f) : (f || 'cover');
}





// ── Photo import / normalization ────────────────────────────────────────────
// A freshly imported photo is downscaled + recompressed to JPEG right here, at
// the import boundary, so drafts/posts stay small. This is the ONLY place a
// photo is normalized; everything downstream (serializeSkribl, saveDraft, the
// player, export) keeps consuming the same photo.data data-URL shape unchanged.
// loadSkribl does NOT re-normalize — the data it loads is already normalized,
// and re-encoding would compound JPEG loss on every open.
const PHOTO_MAX_EDGE = 2048;       // cap the longest edge (px); never upscales
const PHOTO_JPEG_QUALITY = 0.85;   // quality-first baseline; tune after on-device bytes
// WebP beats JPEG ~25-30% at the same quality and — unlike JPEG — keeps alpha,
// so transparent backgrounds no longer fall back to (potentially huge) lossless
// PNG. Used only when the browser can actually encode WebP (see canEncodeWebP);
// otherwise we keep the JPEG/PNG path. The alpha branch runs a touch higher
// because canvas WebP is lossy even near 1.0, and hard sticker/line-art edges
// soften at lower quality.
const PHOTO_WEBP_QUALITY = 0.85;        // opaque photos
const PHOTO_WEBP_ALPHA_QUALITY = 0.92;  // transparent images — protect crisp edges

// Feature-detect WebP *encoding* once (decoding support is broader). Per the
// canvas spec, toDataURL silently returns PNG for any unsupported type, so we
// ask a 1x1 canvas for WebP and check the prefix: a 'data:image/webp' answer
// means real support. Cached — the answer can't change within a session.
let _webpEncodeSupported = null;
function canEncodeWebP() {
  if (_webpEncodeSupported !== null) return _webpEncodeSupported;
  try {
    const c = document.createElement('canvas');
    c.width = 1; c.height = 1;
    _webpEncodeSupported = c.toDataURL('image/webp').indexOf('data:image/webp') === 0;
  } catch (e) {
    _webpEncodeSupported = false;
  }
  return _webpEncodeSupported;
}

// Pure geometry: target draw size preserving aspect ratio, never upscaling.
function photoTargetDims(w, h, maxEdge) {
  if (!w || !h) return { w: w || 0, h: h || 0 };
  const longest = Math.max(w, h);
  if (longest <= maxEdge) return { w: w, h: h };   // already small — no upscale
  const scale = maxEdge / longest;
  return { w: Math.round(w * scale), h: Math.round(h * scale) };
}






// ===== Photo reposition (Fill mode) ========================================
// Fill (object-fit: cover) crops the photo; dragging picks which part shows.
// On screen this is CSS object-position; export mirrors it with the same
// fraction (see drawPhotoFitted / the WebM compositor). object-position p% for
// cover places the image at (box - scaledImage) * p, which is exactly the
// export offset (w-dw)*p — so screen and export always agree. Only meaningful
// for cover, so we center for Fit/Stretch and hide the control there.
function applyPhotoPosition() {
  if (!photoBgImg) return;
  const cover = photoFit === 'cover';
  const ox = cover ? photoOffsetX : 0.5;
  const oy = cover ? photoOffsetY : 0.5;
  const z = cover ? photoZoom : 1;
  photoBgImg.style.objectPosition = (ox * 100) + '% ' + (oy * 100) + '%';
  // Zoom scales the covered image about the same focal fraction the offset uses,
  // which matches the export math exactly (dw = iw*cover*zoom, x = (w-dw)*ox).
  photoBgImg.style.transformOrigin = (ox * 100) + '% ' + (oy * 100) + '%';
  photoBgImg.style.transform = z !== 1 ? 'scale(' + z + ')' : '';
}

function enterReposition() {
  if (recording) { showToast('Tap Done, then move the photo', document.getElementById('repositionBtn')); return; }
  repositioning = true;
  const btn = document.getElementById('repositionBtn');
  if (btn) { btn.classList.add('active'); btn.setAttribute('aria-pressed', 'true'); }
  canvasWrap.classList.add('repositioning');
  canvas.style.cursor = 'grab';   // beats any inline lock/eraser cursor on the canvas
  showToast('Drag the photo to choose what shows', document.getElementById('repositionBtn'));
}

function exitReposition() {
  repositioning = false;
  const btn = document.getElementById('repositionBtn');
  if (btn) { btn.classList.remove('active'); btn.setAttribute('aria-pressed', 'false'); }
  canvasWrap.classList.remove('repositioning');
  updateCanvasLockCue();          // restore the correct canvas cursor (lock/eraser/normal)
}

// Show the control only when a photo is loaded AND in Fill AND not recording.
// Leaving those conditions also drops us out of reposition mode.
function updateRepositionUI() {
  const btn = document.getElementById('repositionBtn');
  if (!btn) return;
  const loaded = photoBgImg && photoBgImg.style.display !== 'none' && photoBgImg.src;
  const available = !!loaded && photoFit === 'cover';   // show whenever Fill + image loaded
  const enabled = available && !recording;              // interactive only before you draw
  btn.hidden = !available;
  btn.disabled = !enabled;
  const zoomRow = document.getElementById('photoZoomRow');
  if (zoomRow) zoomRow.hidden = !available;
  const zoom = document.getElementById('photoZoom');
  if (zoom) zoom.disabled = !enabled;
  const hint = document.getElementById('repositionHint');
  if (hint) {
    hint.hidden = !available;
    hint.textContent = enabled
      ? 'In Fill, parts of your image may be cropped. Drag the image to choose which part shows behind your drawing.'
      : 'Tap Done, then move the image.';
  }
  if (!enabled && repositioning) exitReposition();
}

// Clamp a restored zoom to the valid 1..3 range — a bad/hand-edited draft or
// stale localStorage could otherwise push photoZoom outside the slider's range.
function clampPhotoZoom(v) {
  v = Number(v);
  return Number.isFinite(v) ? Math.max(1, Math.min(3, v)) : 1;
}

// Reflect photoZoom onto the Zoom slider UI (used on load / re-add / reset).
function setZoomSliderUI() {
  const z = document.getElementById('photoZoom');
  if (!z) return;
  const pct = Math.round(photoZoom * 100);
  z.value = pct;
  const v = document.getElementById('photoZoomVal');
  if (v) v.textContent = pct + '%';
  if (typeof updateSliderFill === 'function') updateSliderFill(z);
}



// Paint the WebKit track fill up to the thumb (Chrome/Safari have no native
// progress element). Firefox uses ::-moz-range-progress and ignores this.
function updateSliderFill(input) {
  const min = parseFloat(input.min) || 0;
  const max = parseFloat(input.max) || 100;
  const pct = ((parseFloat(input.value) - min) / (max - min)) * 100;
  input.style.setProperty('--slider-fill', pct + '%');
}

// The blur is the drawing's own pixels (lib/photoblur.js): shown, so many as
// the photo shows of them, less its zoom, which a CSS filter takes on. A
// canvas over the photo paints it softened, with no rim, once lib/photoblur.js
// is here (always in the Pad; on the link page for a softened photo); this
// CSS is only until then. The drawing's own width is the Pad's
// authoredW, or on the link page its canvas's own (the player keeps its size
// to itself, and makes the canvas that many of the screen's pixels).
function applyPhotoFilter() {
  const b = photoBlur_ > 0 ? photoBlur_ : 0, PB = window.SkriblPhotoBlur, own = () => authoredW || canvas.width / devicePixelRatio;
  photoBgImg.style.filter = b ? `blur(${b * photoBgImg.clientWidth / own() / (photoFit === 'cover' && photoZoom || 1)}px)` : '';
  if (PB) PB.screen(photoBgImg, own, b);
}

const photoOpacityEl = _authoringCtl('photoOpacity', 'input');
const photoBlurEl = _authoringCtl('photoBlur', 'input');
const photoBlurValEl = document.getElementById('photoBlurVal');



// Set initial track fills so both sliders render correctly before any input

// ---------- Skribl name (title) ----------
// The name-tab UI + auto-default naming live in lib/nametab.js, shared with
// Flip (window.SkriblName). serializeSkribl reads the current title through it.
function currentSkriblTitle() {
  return (window.SkriblName && window.SkriblName.get()) || 'Untitled Skribl';
}


// ---------- Draft save / load ----------
// serializeSkribl() produces one self-contained object. The same object shape
// will POST to skribls.net later — only the transport changes.
// ---------- Autosave / crash recovery ----------
// The whole autosave path — serialize/write/schedule/read/restore, the
// restore banner, the trigger bindings and the leave guard — lives in
// editor_draft.js (editor-only; the player never autosaves, and this block
// was ~7 KB of the player's budget). Every call site outside that file is
// typeof-guarded, so the player pays nothing and breaks nothing. The
// pendingPhotoMeta/pendingMusicMeta re-add machinery STAYS below: the
// music/photo drawers use it independently of restore.


// When the user re-adds media after a restore, reapply the saved settings.
let pendingMusicMeta = null;
let pendingPhotoMeta = null;

// Shared, race-free reapply of saved loop trim onto the freshly loaded audio.
function applyPendingMusicSettings(meta) {
  if (!meta || !audioEl || !Number.isFinite(audioDuration) || audioDuration <= 0) return;
  if (meta.trimStart != null) trimStart = Math.min(meta.trimStart, audioDuration);
  if (meta.trimEnd != null) trimEnd = Math.min(meta.trimEnd, audioDuration);
  // Keep a sane minimum loop length.
  trimEnd = Math.max(trimStart + 0.5, Math.min(trimEnd, audioDuration));
  if (meta.crossfadeMs != null) { loopCrossfadeMs = meta.crossfadeMs; if (typeof setCrossfadeUI === 'function') setCrossfadeUI(); }
  if (meta.tempo !== undefined) musicTempo = (window.SkriblMusicDrawer ? window.SkriblMusicDrawer.tempoFrom(meta.tempo) : null);
  if (meta.follow) musicFollow = SkriblMusicFit.from(meta.follow);
  loopCutOnSilence = meta.cut === true;
  updateTrimUI();
}

// The re-add cards and tab dots are drawn by lib/pendingcards.js (editors
// only); Pad hands in its own state. The player has no drawers and no lib.
function refreshPendingCards() {
  if (!window.SkriblPendingCards) return;
  const photoShown = !!(photoBgImg && photoBgImg.style.display !== 'none');
  window.SkriblPendingCards.render({
    music: { meta: pendingMusicMeta, loaded: !!audioEl, has: !!(audioEl && audioEl._fileName) },
    photo: { meta: pendingPhotoMeta, loaded: photoShown, has: !!(photoShown && photoBgImg._fileName) },
  });
}

// ===========================================================================
// Frame model (Phase 1: frame-aware core)
// A Skribl is a list of frames; a classic record/replay Skribl is a 1-frame
// Skribl. Phase 1 lands the model + a single normalize-on-read canonicalizer so
// every past Skribl stays valid, with NO change to the pad's behaviour. Live
// editing still runs on the existing globals (= the current frame); multi-frame
// editing arrives in Phase 2 using these same capture/load paths.
// ===========================================================================

// Build a Frame object from whatever is live on the canvas right now. (Same field
// logic serializeSkribl has always used — a frame IS the pad's drawing state.)
// captureCurrentFrame() lives in editor_draft.js (the seventh carve: the
// link page never saves a draft, and Wrap's paper paid for itself with it).

// Canonicalize ANY Skribl payload — legacy (frame-less) or new (frames[]) — into
// one shape that always has frames[] AND mirrors the current frame's drawing
// fields to the top level, so every existing reader keeps working untouched.
// This is the single upgrade-on-read that sits in front of every deserialize.
function normalizeSkribl(payload) {
  if (!payload || typeof payload !== 'object') return payload;
  let frames, playbackMode, fps;
  if (Array.isArray(payload.frames) && payload.frames.length) {
    frames = payload.frames;
    playbackMode = payload.playbackMode || (frames.length > 1 ? 'flip' : 'replay');
    fps = payload.fps || 12;
  } else {
    // Legacy Skribl: wrap the top-level drawing into a single frame.
    frames = [{
      strokes: payload.strokes || [],
      strokeGroups: payload.strokeGroups || [],
      baseSnapshot: payload.baseSnapshot || null,
      background: payload.background || { color: bgColor },
      photo: payload.photo || null,
      music: payload.music || null
    }];
    playbackMode = 'replay';
    fps = payload.fps || 12;
  }
  const f0 = frames[Math.min(frameIndex, frames.length - 1)] || frames[0];
  return Object.assign({}, payload, {
    schemaVersion: payload.schemaVersion || 2,
    playbackMode: playbackMode,
    fps: fps,
    frames: (window.SkriblPointWrite ? SkriblPointWrite.frames(frames) : frames),
    // legacy top-level mirror of the current frame (keeps loadSkribl et al. intact)
    strokes: f0.strokes || [],
    strokeGroups: f0.strokeGroups || [],
    baseSnapshot: f0.baseSnapshot != null ? f0.baseSnapshot : (payload.baseSnapshot || null),
    background: f0.background || payload.background || { color: bgColor },
    photo: f0.photo != null ? f0.photo : (payload.photo || null),
    music: f0.music != null ? f0.music : (payload.music || null)
  });
}

// The canonical place a payload's current-frame media lives, for WRITERS.
// normalizeSkribl() above does this for readers; before v210 there was no
// writer-side equivalent, so editor_post.js kept mutating payload.music — a
// field serializeSkribl() stopped producing at the v2 frame migration. The
// post-time loop crop was therefore skipped on every v2 Pad post, silently,
// and shared posts shipped the whole song instead of the selected loop. The
// server was migrated for frames; that one client consumer was not. Anything
// that needs to READ OR REPLACE current-frame media goes through here rather
// than learning about frames[0] for itself — format knowledge drifting
// between modules is exactly what caused the bug.
function currentFrameMedia(payload) {
  const frames = payload && payload.frames;
  const f0 = (Array.isArray(frames) && frames.length) ? frames[0] : null;
  return {
    // Legacy top-level is still read so a pre-v2 payload keeps working.
    music: f0 && f0.music != null ? f0.music : ((payload && payload.music) || null),
    photo: f0 && f0.photo != null ? f0.photo : ((payload && payload.photo) || null),
    setMusic(value) {
      if (f0) f0.music = value; else payload.music = value;
    }
  };
}
window.SkriblPayload = { currentFrameMedia };



// ---- Loop-crop for posting -------------------------------------------------
// Encode a slice of a decoded AudioBuffer to a 16-bit PCM WAV data URL. Reads
// straight from the buffer's channel data with a frame offset, so no temporary
// AudioBuffer / AudioContext is needed. Synchronous and dependency-free.
function audioBufferToWavDataURL(buffer, startFrame, frames) { return window.SkriblAudioLoop.audioBufferToWavDataURL(buffer, startFrame, frames); }

// --- Loop crossfade (bake-only) --------------------------------------------
// The posted/exported loop is a hard cut at the seam (le → ls). If those points
// don't line up you get a click every wrap — that's what Test Seam lets you
// hear. A crossfade folds the loop's tail over its head so the wrap becomes two
// originally-adjacent samples (smooth). It's applied only to the rendered clip
// at post/preview time — live playback of the source is untouched. Default off.
// (State `loopCrossfadeMs` is declared with the other audio state near the top,
//  so it exists before initSliderExtras / setCrossfadeUI run.)

// Build the crossfaded loop as raw channel arrays. Output length = frames - X.
// For the first X output samples we equal-power blend the head (fading in) with
// the loop's tail (fading out); the rest is the loop body verbatim. When this
// clip loops, its last sample and out[0] are contiguous in the source, so there
// is no discontinuity at the seam.
function buildLoopChannels(buffer, startFrame, frames, xfadeFrames) { return window.SkriblAudioLoop.buildLoopChannels(buffer, startFrame, frames, xfadeFrames); }

// Encode raw Float32 channel arrays (all same length) to a 16-bit PCM WAV data
// URL. Mirrors audioBufferToWavDataURL's writer but reads from provided arrays,
// so the crossfade path can encode samples that don't exist in the source
// buffer. Kept separate so the untouched no-crossfade path stays byte-for-byte.
function encodeWavFromChannels(channels, sampleRate) { return window.SkriblAudioLoop.encodeWavFromChannels(channels, sampleRate); }

// Slice currentAudioBuffer to the [trimStart, trimEnd] loop and return a small
// WAV data URL + its duration, or null if the decoded buffer isn't usable. When
// a crossfade is set, the tail is folded over the head so the clip loops
// seamlessly (the clip is then shorter by the crossfade length).
function buildTrimmedLoopWav() { return window.SkriblAudioLoop.buildTrimmedLoopWav(_loopNow()); }
const _loopNow = () => ({ currentAudioBuffer, audioCtx, trimStart, trimEnd, loopCrossfadeMs, cut: loopCutOnSilence });

// --- Sample-accurate live loop engine (Web Audio) ---------------------------
// The live monitors (Preview Loop, editor Play) used timer-wrapped <audio>,
// which drifts (the wrap is caught up to a timer-tick late, variably) and can
// click. This plays the SAME loop the post uses, but as an AudioBufferSourceNode
// with loop=true — scheduled in the audio hardware clock, so it's gapless and
// drift-free forever. Reuses buildLoopChannels for the crossfaded fold, so no
// WAV round-trip: we build the AudioBuffer directly.
function buildLoopAudioBuffer() { return window.SkriblAudioLoop.buildLoopAudioBuffer(_loopNow()); }
// The engine itself -- unlock in the gesture, no source before 'running', the
// generation counter, the hand-off to native <audio> -- is lib/audioloop.js's,
// shared with Flip and the player. Its header says what each copy was missing.
const _waLoop = window.SkriblAudioLoop.engine({
  ctx: () => audioCtx,
  build: () => window.SkriblAudioLoop.loopSource(_loopNow()),
  rate: () => previewingLoop ? 1 : musicRate(),   // a preview is the loop as posted
});
function stopWebAudioLoop() { _waLoop.stop(); }
// Called from the Play handler INSIDE the gesture (F3): Play reaches start()
// only after clearAndRestore's Image decode, when iOS no longer counts it.
function unlockWebAudio() { return _waLoop.unlock(); }
function startWebAudioLoop(onFail, offset) {
  if (!audioCtx || !currentAudioBuffer) return false;
  return _waLoop.start(onFail, offset);
}
// Current position within the looping clip, mapped onto the song timeline.
function webAudioLoopSongTime() { return (trimStart || 0) + _waLoop.elapsed(); }
// draft saved immediately after adding a big song/photo doesn't omit the bytes.
let mediaBusy = 0;
function beginMediaRead() {
  mediaBusy++;
  const item = document.getElementById('saveDraftItem');
  if (item) { item.disabled = true; item.classList.add('busy'); }
}
function endMediaRead() {
  mediaBusy = Math.max(0, mediaBusy - 1);
  if (mediaBusy === 0) {
    const item = document.getElementById('saveDraftItem');
    if (item) { item.disabled = false; item.classList.remove('busy'); }
  }
}



// Fully tear down any loaded music + photo before loading a draft, so a draft
// with no media doesn't leave the previous session's media hanging around.
// (clearCanvas intentionally keeps media, which is right for the Clear action
// but wrong for Load — a loaded draft must reflect exactly what was saved.)
function resetMediaForLoad() {
  if (typeof stopLoopPreview === 'function') stopLoopPreview();   // editor_music.js's
  if (typeof exitReposition === 'function') exitReposition();   // don't stay stuck repositioning a photo that's about to be replaced
  // Music
  if (audioEl) {
    audioEl.pause();
    if (audioEl._objectUrl) URL.revokeObjectURL(audioEl._objectUrl);
    audioEl = null;
  }
  audioDuration = 0;
  trimStart = 0;
  trimEnd = 0;
  currentAudioBuffer = null;
  loopCrossfadeMs = 0;
  musicTempo = null; musicFollow = null;
  loopCutOnSilence = false;
  // State above, drawer UI below. The player runs this on every load — it was
  // clearing waveform canvases and rewriting button labels for a drawer it does
  // not have. Unguarded property writes on absent elements (musicDetail.hidden)
  // would throw the moment the player's template drops the editor shell.
  if (!document.body.classList.contains('player-mode')) {
    if (typeof setCrossfadeUI === 'function') setCrossfadeUI();
    if (typeof resetMusicView === 'function') resetMusicView();   // whole loop, 1x
    if (musicDetail) musicDetail.hidden = true;
    if (musicInput) musicInput.value = '';
    if (musicUploadBtn) musicUploadBtn.classList.remove('loaded');
    // On, unless the draft's track says it was switched off (below): a
    // switch left off by the last session must not silence this one's.
    if (typeof resetMusicToggle === 'function') resetMusicToggle();
    if (typeof padMusicRow === 'function') padMusicRow();
    if (musicTabDot) musicTabDot.hidden = true;
    if (musicRemove) musicRemove.hidden = true;
  }
  // Photo
  photoBg = null;
  if (photoBgImg._objectUrl) { URL.revokeObjectURL(photoBgImg._objectUrl); photoBgImg._objectUrl = null; }
  photoBgImg._draftData = null;
  photoBgImg._fileName = null;
  photoBgImg.src = '';
  photoBgImg.style.display = 'none';
  photoBgImg.style.filter = '';
  photoInput.value = '';
  // Photo STATE resets unconditionally; the photo drawer's DOM is editor-only.
  // Same split as the music half above.
  photoFit = 'cover';
  photoOpacityVal_ = 1;
  photoBlur_ = 0;
  if (!document.body.classList.contains('player-mode')) {
    photoUploadBtn.classList.remove('loaded');
    // ...and the draft's photo is shown (loadSkribl sets it visible), so a
    // switch left off would have its row say "Hidden" over a painted photo.
    if (typeof resetPhotoToggle === 'function') resetPhotoToggle();
    if (typeof padPhotoRow === 'function') padPhotoRow();
    for (const _id of ['photoDetail', 'photoTabDot', 'photoRemove']) {
      const _e = document.getElementById(_id);
      if (_e) _e.hidden = true;
    }
    const _opEl = document.getElementById('photoOpacity');
    if (_opEl) _opEl.value = 100;
    const _opVal = document.getElementById('photoOpacityVal');
    if (_opVal) _opVal.textContent = '100%';
    const _blEl = document.getElementById('photoBlur');
    if (_blEl) {
      _blEl.value = 0;
      const _blVal = document.getElementById('photoBlurVal');
      if (_blVal) _blVal.textContent = '0px';
      updateSliderFill(_blEl);
    }
  }
  photoOffsetX = 0.5;
  photoOffsetY = 0.5;
  photoZoom = 1; setZoomSliderUI();
  // Hide the Reposition button/hint now that no photo is loaded. If the draft
  // being loaded has a photo, loadSkribl's photo block re-shows it right after.
  if (typeof updateRepositionUI === 'function') updateRepositionUI();
}

// Document-load generation. Every asynchronous completion loadSkribl() starts —
// the base-snapshot Image, the music fetch, loadedmetadata, the decode, and the
// deferred writeAutosave — belongs to ONE document load, and any of them can
// land after the user has opened a different Skribl.
//
// Reproduced before this existed: load draft A (3s music), load draft B (9s),
// let B's decode finish and then A's, and A rewrote currentAudioBuffer,
// audioDuration AND trimEnd to A's values while B was the document on screen.
// The user's open loop window was silently replaced by one from a draft they
// had already navigated away from.
//
// A generation token checked at EVERY completion is preferable to a guard per
// callback: the failure mode is a callback nobody remembered to guard, so the
// rule has to be uniform enough that omitting it is visible.
//
// A WHOLE SONG KEPT SMALL begins a little way into its file
// (lib/postedaudio.js): an editor cuts the song out of it (opened()), and the
// player's stretch moves to where it is (`at`, lib/holdtiming.js songAt()).
let skriblLoadSeq = 0;

function loadSkribl(data, said) {
  // Validate the raw payload has a recognizable format marker, THEN canonicalize.
  if (!data || (data.version == null && data.schemaVersion == null && !data.frames)) { showToast('That file isn\'t a valid draft', menuBtn); return; }
  const loadSeq = ++skriblLoadSeq;   // this document load owns every callback below
  data = normalizeSkribl(data);
  // Adopt the drawing's own pause handling BEFORE any timeline is built,
  // so the player replays it the way it was posted rather than the way
  // this browser happens to be set.
  if (data.pauseMode) setPauseMode(data.pauseMode);
  authorSpeed = data.playSpeed; authorLoop = !!data.playLoop;   // where its author wants a viewer to start, and Plays
  takes = data.takes || [];       // and when each of its takes began (the sittings)
  // Adopt the loaded draft's name into the tab (blank leaves the auto-default).
  if (window.SkriblName && data.title && !/^Untitled Skribl$/.test(data.title)) window.SkriblName.set(data.title);
  clearCanvas();
  resetMediaForLoad();

  // In the editor, adopt the draft's authored logical size so its strokes (which
  // live in that space) map 1:1 — even if the current viewport orientation
  // differs from when it was drawn. The player sizes its own canvas separately
  // (see initPlayer) before calling loadSkribl, so skip there.
  if (!document.body.classList.contains('player-mode') && data.canvasSize
      && data.canvasSize.cssWidth && data.canvasSize.cssHeight) {
    establishEditorCanvas(data.canvasSize.cssWidth, data.canvasSize.cssHeight);
    layoutEditorCanvas();
    if (window.growBeforePaint) growBeforePaint();   // editor_draft.js
    // ...and the shape row in Settings says so, as restoreAutosave's does:
    // after New Skribl's Undo it lit the new shape over the old drawing, and
    // a draft or a file of another shape opened under the last one's.
    if (window.syncCanvasSeg) window.syncCanvasSeg();
  }

  // Background
  if (data.background && data.background.color) {
    bgColor = data.background.color;
    canvasWrap.style.backgroundColor = bgColor;
    // editor_draft.js; the player loads neither it nor any swatch.
    if (typeof markBgSwatch === 'function') markBgSwatch(bgColor);
  }
  // Its paper, Plain for a drawing without one (markGround lays it).
  bgGrain = grainOf(data.background);
  if (window._skriblGrainRow) _skriblGrainRow.show(bgGrain);
  markGround();

  // Strokes — replay-render them onto the canvas
  strokes = (data.strokes || []).slice();
  strokeGroups = (data.strokeGroups || []).slice();
  wrapAt = (data.wrap && data.wrap.at) | 0; wrapAt = wrapPoints();
  { const f0 = data.frames && data.frames[0]; recolors = (f0 && Array.isArray(f0.recolors)) ? f0.recolors.slice() : []; }

  // The Pad lays a long drawing in slices (editor_draft.js padPaint); the
  // link page asks for its own (inkWhole).
  // THE LINK PAGE RESTS ON THE WRAP (wrapAt): the drawing as it stood at
  // that moment, until Play begins it from its first line; the editor always
  // shows the whole drawing.
  const renderStrokes = () => (window.padPaint || paintStrokesStatic)(
    document.body.classList.contains('player-mode') && wrapPoints() ? strokes.slice(0, wrapPoints()) : strokes, inkWhole);

  const { width: cw, height: ch } = getCanvasLogicalSize();

  // A base painted with NO strokes leaves pixels the stroke list can't
  // rebuild (preRecordSnapshot stays null below) — history states must carry
  // snapshots. Every other load leaves a canvas that is exactly base+strokes.
  unrecordedInk = !!data.baseSnapshot && !strokes.length;

  if (data.baseSnapshot) {
    // Draw the base layer (pre-record or un-recorded drawing) first,
    // then render recorded strokes on top — mirroring playback.
    preRecordSnapshot = strokes.length ? data.baseSnapshot : null;
    const baseImg = new Image();
    baseImg.onload = () => {
      // Pinned by V214e's base-snapshot scenario: two payloads with known
      // snapshot colours, A released last. Remove this line and the open
      // document's blue canvas is overwritten by A's red — a silent overwrite
      // of the drawing itself, not of media metadata.
      if (loadSeq !== skriblLoadSeq) return;   // a later Skribl is on screen
      ctx.drawImage(baseImg, 0, 0, cw, ch);
      renderStrokes();
    };
    baseImg.src = data.baseSnapshot;
    hasContent = true;
  } else if (strokes.length) {
    renderStrokes();
  }

  if (strokes.length) {
    hasContent = true;
    recorded = true;
    finishedRecording = true;   // a loaded replay is a finished recording — lock it
    playWrap.hidden = false;
    postBtn.hidden = false;
    postBtn.disabled = false;
    updateDrawingTimeLabels();
    durationBadge.hidden = false;
  } else if (data.baseSnapshot) {
    hasContent = true;
    // A blank base is not ink (forgetBlankBase, editor_draft.js; the player
    // never opens a drawing with no lines).
    if (typeof forgetBlankBase === 'function') forgetBlankBase(data.baseSnapshot);
  }

  // Photo
  if (data.photo && data.photo.data) {
    photoBgImg.src = data.photo.data;
    photoBgImg._draftData = data.photo.data;
    photoBgImg._fileName = data.photo.name || 'Photo from draft';
    photoBgImg.style.display = 'block';
    photoFit = normalPhotoFit(data.photo.fit);
    const fitMap = { cover: 'cover', contain: 'contain', stretch: 'fill' };
    photoBgImg.style.objectFit = fitMap[photoFit] || 'cover';
    photoOpacityVal_ = data.photo.opacity != null ? data.photo.opacity : 1;
    photoBgImg.style.opacity = photoOpacityVal_;
    photoBlur_ = data.photo.blur != null ? data.photo.blur : 0;
    const _off = data.photo.offset || {};
    photoOffsetX = _off.x != null ? _off.x : 0.5;
    photoOffsetY = _off.y != null ? _off.y : 0.5;
    photoZoom = clampPhotoZoom(data.photo.zoom);
    applyPhotoPosition();
    applyPhotoFilter();

    // State above, drawer UI below — the same split the music branch has.
    // Every line below touches markup only the editor has; v190 removed it from
    // the player, and the unguarded version threw inside loadSkribl, aborting
    // the whole restore. See harness/verify_player_photo.py.
    if (!document.body.classList.contains('player-mode')) {
      // Sync the segmented Fit control to the restored fit (was showing stale
      // state). lib/segslider.js moves the pill when the class moves.
      if (typeof markPhotoFit === 'function') markPhotoFit(photoFit);
      setZoomSliderUI();
      if (typeof updateRepositionUI === 'function') updateRepositionUI();
      const _pd = document.getElementById('photoDetail');
      if (_pd) _pd.hidden = false;
      if (photoUploadBtn) photoUploadBtn.classList.add('loaded');
      if (typeof padPhotoRow === 'function') padPhotoRow();
      const _ptd = document.getElementById('photoTabDot');
      if (_ptd) _ptd.hidden = false;
      const _prm = document.getElementById('photoRemove');
      if (_prm) _prm.hidden = false;
      const opEl2 = document.getElementById('photoOpacity');
      if (opEl2) {
        opEl2.value = Math.round(photoOpacityVal_ * 100);
        const _ov = document.getElementById('photoOpacityVal');
        if (_ov) _ov.textContent = Math.round(photoOpacityVal_ * 100) + '%';
        updateSliderFill(opEl2);
      }
      const blEl2 = document.getElementById('photoBlur');
      if (blEl2) {
        blEl2.value = photoBlur_;
        const _bv = document.getElementById('photoBlurVal');
        if (_bv) _bv.textContent = photoBlur_ + 'px';
        updateSliderFill(blEl2);
      }
    }
  }

  // Music — restore full audio + trim points (reversible)
  if (data.music && data.music.data) {
    // THE SERIALIZED LOOP BOUNDS ARE AUTHORITY AND ARE INSTALLED SYNCHRONOUSLY
    // HERE, not only inside the <audio> element's 'loadedmetadata' handler
    // below. trimEnd starts at 0, and iOS defers media loading until playback
    // is requested, so on a shared link the event routinely has not fired when
    // the user taps Play: trimEnd is still 0, buildLoopAudioBuffer() sees a
    // zero-length loop window, returns null with no exception, and nothing is
    // ever constructed. Silent on iPhone, fine on desktop, invisible to every
    // headless test until the harness suppresses the event.
    //
    // trimEnd stays null when the payload omits it; the default needs a real
    // duration, and the decoded buffer supplies that below. loadedmetadata may
    // still refresh the element and the editor's drawer UI, but it is no longer
    // load-bearing for Web Audio playback.
    trimStart = data.music.trimStart != null ? data.music.trimStart : 0;
    trimEnd = data.music.trimEnd != null ? data.music.trimEnd : null;
    loopCrossfadeMs = data.music.crossfadeMs != null ? data.music.crossfadeMs : 0;
    musicTempo = (window.SkriblMusicDrawer ? window.SkriblMusicDrawer.tempoFrom(data.music.tempo) : null);
    musicFollow = window.SkriblMusicFit ? SkriblMusicFit.from(data.music.follow) : data.music.follow || null;
    loopCutOnSilence = data.music.cut === true;
    if (data.music.enabled === false) { musicEnabled = false; syncLayerToggle(document.getElementById('musicToggle'), false); }
    if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    fetch(data.music.data).then(r => r.arrayBuffer()).then(buf => {
      if (loadSeq !== skriblLoadSeq) return;   // superseded before the bytes arrived
      if (audioEl && audioEl._objectUrl) URL.revokeObjectURL(audioEl._objectUrl);
      const blob = new Blob([buf]);
      const url = URL.createObjectURL(blob);
      audioEl = new Audio(url);
      audioEl._objectUrl = url;
      audioEl._draftData = data.music.data;
      audioEl._fileName = data.music.name || 'Music from draft';
      audioEl.addEventListener('loadedmetadata', (e) => {
        if (e.target !== audioEl) return;   // an older load's (each one lets the last one's go first), taken away, or another chosen since
        // UI/element refresh only. The authoritative loop state was installed
        // synchronously above and is finalised on decode (BUG A) — do not move
        // trim assignment back in here.
        if (!(audioDuration > 0 && audioDuration < Infinity)) audioDuration = audioEl.duration;
        if (trimEnd == null && audioEl.duration < Infinity) trimEnd = Math.min(audioEl.duration, 20);
        clampTrim();
        if (!document.body.classList.contains('player-mode')) {
          if (typeof setCrossfadeUI === 'function') setCrossfadeUI();
          if (musicDetail) musicDetail.hidden = false;
          if (musicUploadBtn) musicUploadBtn.classList.add('loaded');
          if (typeof padMusicRow === 'function') padMusicRow();
          if (musicTabDot) musicTabDot.hidden = false;
          const _mr = document.getElementById('musicRemove');
          if (_mr) _mr.hidden = false;
          updateTrimUI();
        }
      });
      audioCtx.decodeAudioData(buf.slice(0)).then(audioBuffer => {
        if (loadSeq !== skriblLoadSeq) return;   // THE ONE THAT BIT: see the note above
        const PA = window.SkriblPostedAudio, at = PA ? 0 : SkriblHold.songAt(audioBuffer);
        currentAudioBuffer = PA ? PA.opened(audioBuffer, data.music) : audioBuffer;
        // BUG A: the decoded buffer is the authoritative duration source. It
        // arrives independently of the <audio> element, so a post whose
        // serialized trimEnd is absent (legacy, or a default-trim post) still
        // gets a usable loop window without waiting on loadedmetadata. After
        // this line the invariant holds: once currentAudioBuffer exists, the
        // loop bounds are valid whether or not media metadata ever loaded.
        audioDuration = currentAudioBuffer.duration;
        if (trimEnd == null) trimEnd = Math.min(audioDuration, 20);
        trimStart += at; trimEnd += at;
        clampTrim();
        // LATE-DECODE START (v202 review amendment, A1). On a phone the decode
        // routinely finishes AFTER the user pressed Play: the drawing was
        // already animating, paStartAtElapsed() had no buffer and no-op'd, and
        // nothing ever revisited the music — a silently mute post on iPhone.
        // If playback is running when the buffer arrives, start the loop at
        // the drawing's CURRENT elapsed position. paStartAtElapsed() calls
        // paStop() first, so a race with a simultaneous play/seek cannot
        // stack two sources.
        if (window._skriblLateAudio) window._skriblLateAudio();
        // The timeline's waveform is drawer furniture: the drawer repaints
        // with the decoded song, and the player has no drawer.
        if (!document.body.classList.contains('player-mode') && typeof syncMusicDrawer === 'function') {
          setTimeout(syncMusicDrawer, 60);
        }
      }).catch(e => console.warn('skribl: music decode failed', e));
    }).catch(e => console.warn('skribl: music fetch failed', e));
  }

  updateEmptyHint();
  updateCanvasLockCue();
  if (!document.body.classList.contains('player-mode')) {
    // `said` false: a host laying its own drawing in again (editor_compose.js), nothing to say.
    if (said !== false) showToast(said || 'Draft loaded', menuBtn);
    // The loaded draft is now the active work — refresh autosave so a later
    // restore prompt reflects this, not a stale previous session.
    setTimeout(() => {
      // UNPINNED, deliberately labelled, and for a reason worth keeping:
      // with the four guards above holding, the state at 300ms IS the
      // current document, so a stale timer would autosave the RIGHT thing
      // and no assertion can see the difference. Pinning it would need a
      // compound mutation (this guard AND another removed), which is
      // weaker evidence than none. It earns its place only if one of the
      // others is ever removed.
      if (loadSeq !== skriblLoadSeq) return;   // do not autosave a superseded draft
      if (typeof writeAutosave === 'function') writeAutosave();
    }, 300);
  }
}

// ---------- Opening a .skribl file: moved to editor_draft.js ----------
// (Oct 30.) Only the editor has #draftInput; the link page downloads this file.

// ---------- Autosave wiring: moved to editor_draft.js ----------


// The re-add wiring — settings re-applied when a file comes back after a
// restore, and the pending cards' Re-add / Dismiss buttons — is editor-only
// and lives in editor_draft.js since v294. It sat here, in the file the player
// downloads, until the photo re-apply (v294, 5) pushed the player's JavaScript
// over its ratchet; the player never re-adds anything.

// ==================== EXPORT / POST COMPOSER ====================
// Both sections live in editor_export.js and editor_post.js, loaded ONLY by the
// editor template. They are self-contained IIFEs, and keeping them here made
// the player execute initExport() and initPostComposer() on every shared link
// to wire up controls it does not have.
// ==================== READ-ONLY PLAYER ====================
// Two ways to enter the read-only player, ONE code path once the post is in hand:
//   (a) Flask path player -- the /s/<id> template sets window.SKRIBL_MODE="player"
//       and window.SKRIBL_PLAYER_ID. We fetch the post from SKRIBL_API_BASE.
//   (b) Local hash player -- a #skribl=<id> hash (from the localStorage fallback
//       post). We read it back out of localStorage.
// Neither present -> this is the editor, so bail and leave it untouched. Both
// sources yield the same wrapper shape { title, caption, hasAudio, skribl }, so
// everything below (canvas sizing, loadSkribl, the playback orchestrator) is
// identical regardless of source. It reuses loadSkribl() + the shared Play path
// (replayTimelineToCanvas), so the player is never a second timeline loop.
// A load failure surfaces a persistent error panel with a retry and a link to
// the editor: a transient toast leaves the visitor on a blank dark page once it
// fades, because the player shell stays hidden until a load succeeds.
// canRetry: a reload can only help when the failure was the network's. For a
// 404 the Skribl is not there and "Try again" is a promise the button cannot
// keep, so it is not offered.
function showPlayerError(msg, canRetry) {
  document.body.classList.add('player-mode');
  const shell = document.getElementById('playerShell');
  if (shell) shell.hidden = true;
  const err = document.getElementById('playerError');
  if (!err) { showToast(msg, null); return; }   // fallback if markup is absent
  // Nothing to draw, so no frame to draw it in. Left up, the empty canvas sat
  // above the words in the canvas's dark ground: a black box that never loaded,
  // 718 x 539 on a desk, in both themes.
  canvasWrap.hidden = true;
  // "This drawing" where a host names the app (brand.py page_words).
  if (window.SKRIBL_WORDS) msg = msg.replace('Skribl', SKRIBL_WORDS.piece);
  const m = document.getElementById('playerErrorMsg');
  if (m && msg) m.textContent = msg;
  err.hidden = false;
  const retry = document.getElementById('playerRetryBtn');
  if (retry) retry.hidden = canRetry === false;
  if (retry && !retry._wired) {
    retry._wired = true;
    retry.addEventListener('click', () => location.reload());
  }
}

// UNDER A WHOLE SONG (its `follow`'s ms; lib/holdtiming.js lay()) `songMs` is
// where the song ends in the replay, 0 when the drawing's end is its end: a Pad
// drawing's replay is as long, and a Flip's pages go round until the song is
// over, the round it ends in finished (`flipEndMs`). The song ends where it
// ends, on its last beat, and not a moment into its start (frame()).
(async function initPlayer() {
  const mode = (typeof window !== 'undefined' && window.SKRIBL_MODE) || null;
  const hashMatch = (location.hash || '').match(/^#skribl=(.+)$/);
  // The drawing's own size, and whether the WRAPPER is the full screen (see
  // playerFitScale). Up here because playerPre lays the box out before the
  // drawing has arrived, from the size the page was sent.
  let authorW = 0, authorH = 0, fsFull = false;

  let post;
  if (mode === 'player' && window.SKRIBL_PLAYER_ID) {
    // Flask path player. Enter player-mode immediately so the editor chrome
    // never flashes while the fetch is in flight.
    document.body.classList.add('player-mode');
    if (window.SKRIBL_PLAYER_PRE) playerPre(window.SKRIBL_PLAYER_PRE);
    const apiBase = window.SKRIBL_API_BASE;
    const pid = window.SKRIBL_PLAYER_ID;
    try {
      const res = await fetch(apiBase + '/' + encodeURIComponent(pid));
      if (!res.ok) {
        showPlayerError(res.status === 404 ? "This Skribl couldn't be found." : "Couldn't load this Skribl.", res.status !== 404);
        return;
      }
      // Server envelope: { id, title, caption, hasAudio, createdAt, author, skribl }
      post = await res.json();
    } catch (e) { showPlayerError("Couldn't load this Skribl."); return; }
  } else if (hashMatch) {
    const id = decodeURIComponent(hashMatch[1]);
    try {
      const raw = localStorage.getItem('skribl_post_' + id);
      if (!raw) { showPlayerError("This Skribl isn't saved on this device."); return; }
      post = JSON.parse(raw);
    } catch (e) { showPlayerError("Couldn't load this Skribl."); return; }
  } else {
    return;   // editor mode — leave the app untouched
  }

  // Accept the wrapper { ..., skribl } or a bare serializeSkribl() object.
  const raw = post && post.skribl ? post.skribl : post;
  // Valid if it carries a format marker: legacy (version) or frame-format (schemaVersion/frames).
  if (!raw || (raw.version == null && raw.schemaVersion == null && !raw.frames)) { showPlayerError('This Skribl looks invalid.'); return; }
  // Canonicalize so every downstream read is uniform.
  const data = normalizeSkribl(raw);
  // Valid if it's a legacy Skribl (version) OR a frame-format one (schemaVersion/frames).
  if (!data || (data.version == null && data.schemaVersion == null && !data.frames)) { showPlayerError('This Skribl looks invalid.'); return; }

  document.body.classList.add('player-mode');

  const shell = document.getElementById('playerShell');
  if (shell) shell.hidden = false;
  const titleEl = document.getElementById('playerTitle');
  const capEl = document.getElementById('playerCaption');
  // One kept with no name (the engine's "Untitled Skribl") keeps the words
  // the server wrote for it, the page's own (brand.py shown_title).
  const named = post.title || data.title;
  if (titleEl && named && named !== 'Untitled Skribl') titleEl.textContent = named;
  if (capEl) {
    const c = post.caption || '';
    capEl.textContent = c;
    capEl.hidden = !c;
    capWire();
  }
  /* YOUR OWN POST TAKES YOU BACK (the owner: "Make your own should be back to
     pad, cuz that's what it does, and should"). On a post this browser made
     (its list, lib/posted.js; a post kept only on this device is its own), the
     way to the editor says so, and is the way back: a step back when the
     editor is the page just left, so it comes back as it was, else the editor,
     whose draft brings the drawing back. Anyone else is asked to make one. */
  {
    const cta = document.querySelector('.player-cta'), flip = data.playbackMode === 'flip';
    const pid = (mode === 'player' && window.SKRIBL_PLAYER_ID) || '';
    let mine = !!hashMatch;
    try { mine = mine || JSON.parse(localStorage.getItem('skribl_posted_v1') || '[]').some(e => e && e.id === pid); } catch (e) {}
    if (cta && mine) {
      const to = new URL(flip ? cta.dataset.flip : cta.dataset.pad, location.href);
      cta.href = to.href;
      cta.innerHTML = '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M15 18l-6-6 6-6"/></svg>Back to ' + (flip ? 'Flip' : 'Pad');
      cta.addEventListener('click', (e) => {
        let r = null;
        try { r = new URL(document.referrer); } catch (_) {}
        if (r && history.length > 1 && r.origin === to.origin && r.pathname === to.pathname) { e.preventDefault(); history.back(); }
      });
    }
  }

  // Reproduce the authoring canvas dimensions exactly, so recorded (CSS-pixel)
  // stroke coordinates map 1:1 and every reused draw path stays pixel-accurate.
  const cs = data.canvasSize || {};
  authorW = Math.round(cs.cssWidth || canvas.getBoundingClientRect().width || 320);
  authorH = Math.round(cs.cssHeight || canvas.getBoundingClientRect().height || 320);
  // Fit the authored dimensions into the viewport with ONE uniform scale
  // (aspect locked, never stretched, never upscaled past 1:1). Split in two:
  //   layoutPlayerCanvas() — sets only the CSS *display* size. Safe to re-run;
  //     it never touches the backing store, so it never clears the canvas.
  //   sizePlayerCanvas()   — display size + backing store + transform. The
  //     backing-store write clears pixels, so this runs once, before the poster
  //     frame is painted.
  // The backing store stays at author size × dpr, so ctx.scale(dpr) keeps
  // recorded CSS-pixel stroke coords 1:1 — only the CSS display size shrinks.
  // The player app is a centered flex column: [canvas-wrap] — gap — [player
  // shell]. To fit the canvas without the page scrolling, reserve the ACTUAL
  // vertical space taken by the shell + the app's top/bottom padding + the column
  // gap, measured live. A hardcoded reserve (was 220px) underestimated the shell
  // — it measures ~243px bare and ~267px with a caption, and with the 40px app
  // padding + 20px gap on top, that produced 80–100px of overflow and vertical
  // scroll. Falls back to a safe constant if the shell can't be measured yet.
  function playerReservedV() {
    const shellEl = document.getElementById('playerShell');
    const appEl = document.querySelector('.app');
    if (!shellEl || shellEl.hidden || !appEl) return 300;
    const cs = getComputedStyle(appEl);
    const padV = (parseFloat(cs.paddingTop) || 0) + (parseFloat(cs.paddingBottom) || 0);
    const gap = (parseFloat(cs.rowGap) || parseFloat(cs.gap) || 0);
    // A caption opened past its two lines takes no room from the drawing:
    // the page grows under it instead (lib/capmore.js keeps its shut height).
    const tc = document.getElementById('playerCaption');
    const open = tc && tc._shut ? Math.max(0, tc.getBoundingClientRect().height - tc._shut) : 0;
    return shellEl.getBoundingClientRect().height + padV + gap - open;
  }
  // FULL SCREEN IS A DIFFERENT BOX: everything below measures `.app` and caps
  // at 1:1, which sized the canvas to the page while the wrapper filled the
  // screen. It cannot be fixed in the sheet — the inline width
  // layoutPlayerCanvas writes beats any rule. DECISIONS, v306.
  //
  // The WRAPPER's own box, not the window: in full screen the top-layer
  // element is the container, and it is 20px narrower than innerWidth wherever
  // the document behind it still has a scrollbar. Measuring the box is also
  // what layoutEditorCanvas does.
  //
  // THE WHOLE BOX, BAR AND ALL. The transport lies over the drawing's foot
  // while it is up and steps back while it plays (lib/chromefade.js, the
  // owner's picks for every full screen), so the drawing is fitted to the
  // screen, not to the screen less a band. It used to reserve one (`--pbar`)
  // under the drawing, from before the controls stepped back.
  //
  // THE PROSE IS OUT HERE AND NOT IN THE BODY, which is not style. verify_seam
  // measures the player's reachable set as the sum of its NAMED functions'
  // spans, start line to end line, prose included -- so a paragraph inside a
  // counted function costs exactly what a statement costs. Out here it costs
  // nothing and says the same thing.
  function playerFitScale() {
    if (fsFull) return Math.min(canvasWrap.clientWidth / authorW, canvasWrap.clientHeight / authorH);
    // Measure the COLUMN the canvas actually lives in, not the viewport. This
    // used to be `window.innerWidth - 40`, and .app has a max-width: on a 1023px
    // viewport the column is 718px, so the scale came out at the 1:1 cap and the
    // wrap was set to the authored 816px. `.canvas-wrap { max-width: 100% }` then
    // clipped it back to 718 and `overflow: hidden` cropped the drawing — a
    // shared link lost ~100px of its right-hand side on any viewport wider than
    // the column. The editor never had this because layoutEditorCanvas() measures
    // its container; this is the same measurement, done the same way.
    //
    // .app rather than canvasWrap.parentElement: in player mode .canvas-area is
    // `display: contents`, so its own rect is 0x0 and would scale everything to
    // the 120px floor.
    const appEl = document.querySelector('.app');
    let availW = Math.max(120, window.innerWidth - 40);   // fallback, as before
    if (appEl) {
      const r = appEl.getBoundingClientRect();
      if (r.width > 0) {
        const cs = getComputedStyle(appEl);
        // getBoundingClientRect() reports the BORDER box, so both the padding
        // and the border have to come off to get the space a child can occupy.
        // .app has a 1px border each side; subtracting only the padding left the
        // canvas 2px wider than its column and `overflow: hidden` clipped it.
        const insetX = (parseFloat(cs.paddingLeft) || 0) + (parseFloat(cs.paddingRight) || 0)
          + (parseFloat(cs.borderLeftWidth) || 0) + (parseFloat(cs.borderRightWidth) || 0);
        availW = Math.max(120, r.width - insetX);
      }
    }
    // Clamp the viewport budget so a short viewport (or an on-screen keyboard)
    // can't drive the available height ≤ 0 and flip the scale negative.
    const availH = Math.max(96, window.innerHeight - playerReservedV());
    return Math.min(1, availW / authorW, availH / authorH);
  }
  function layoutPlayerCanvas() {
    const scale = playerFitScale();
    const dispW = Math.round(authorW * scale);
    const dispH = Math.round(authorH * scale);
    canvasWrap.style.width = dispW + 'px';
    canvasWrap.style.height = dispH + 'px';
    canvas.style.width = dispW + 'px';
    canvas.style.height = dispH + 'px';
    // The drawing's box, which its wrapping paper takes (in full screen the
    // wrapper is the screen, and the drawing sits in the middle of it).
    canvasWrap.style.setProperty('--dw', dispW + 'px');
    canvasWrap.style.setProperty('--dh', dispH + 'px');
    layGrain();   // its paper on the canvas's new box
  }
  /* THE PAGE AT ONCE (the posting mock's 2b, B). A Pad post's size, line,
     title and caption come with the page (routes.py, pre; the title and
     caption are already in the shell), so the shell shows and the box is laid out before
     the drawing arrives, and the post's own picture stands where the canvas
     is: the card made when it was posted, cropped back to the drawing. The
     crop is lib/sharecard.js drawingRect() with the plate's corner and edge
     clipped off, the arithmetic inlineplayer.js fitPoster() does for the
     feed's box, here for a box that is the drawing's own shape. The
     transport waits, laid out and unseen (body.player-pending), until the
     drawing can play; inkWhole lets the picture go once the ink is whole. */
  /* THE CAPTION AT TWO LINES (the owner's yes: words never shrink the
     drawing; lib/capmore.js, the gallery's own). Asked before the box is laid
     out, so the box made for the words is the one they keep, and asked again
     when their width changes, the box laid out again only when the answer
     does. "more" opens the rest in place and the page grows under it. */
  function capWire() {
    const tc = document.getElementById('playerCaption'), btn = document.getElementById('playerCapMore');
    if (!tc || !btn || !window.SkriblCapMore) return;
    SkriblCapMore.attach(tc, btn);
    SkriblCapMore.sync(tc);
    if (!tc._watch && (tc._watch = SkriblCapMore.watcher(layoutPlayerCanvas))) tc._watch.observe(tc);
  }
  function playerPre(pre) {
    const shell = document.getElementById('playerShell'), box = document.getElementById('playerPoster');
    if (shell) shell.hidden = false;
    document.body.classList.add('player-pending');
    authorW = pre.w; authorH = pre.h;
    // The track and the line at the heights they will have, so the box laid
    // out here is the box the drawing gets: the scrubber's class, and the
    // line in the post's own numbers (the real ones replace it).
    const track = document.getElementById('playerProgress'), line = pre.line;
    if (track) track.classList.add('rl-scrub');
    // Over how long it was made (the sittings): the post's line says it, its drawing keeps no takes.
    madeOverMs = (line && line.over) || 0;
    sittingFracs = line && line.begins && line.play ? line.begins.map(v => v / line.play) : null;
    if (line && window.SkriblReplayLine) SkriblReplayLine.attach(document.getElementById('playerLine'), {
      choice: () => SkriblReplayLine.fromPost(line.speed, line.drawn, line.intime), playMs: () => line.play, drawnMs: () => line.drawn, inTime: () => !!line.intime,
      madeMs: () => madeOverMs });
    // Re-fit on a turn of the phone while the data is still coming (the same
    // listener initPlayer adds later, so it is added once).
    capWire();
    layoutPlayerCanvas();
    addEventListener('resize', layoutPlayerCanvas);
    if (!box) return;
    const img = box.firstChild;
    const k = Math.min(1092 / authorW, 492 / authorH), dw = Math.round(authorW * k), dh = Math.round(authorH * k);
    const dx = Math.round((1200 - dw) / 2), dy = Math.round((546 - dh) / 2), p = (n, of) => n / of * 100 + '%';
    Object.assign(img.style, { width: p(1200, dw), height: p(630, dh), left: p(-dx, dw), top: p(-dy, dh),
      clipPath: `inset(${p(dy + 2, 630)} ${p(1202 - dx - dw, 1200)} ${p(632 - dy - dh, 630)} ${p(dx + 2, 1200)} round ${p(16, 1200)}/${p(16, 630)})` });
    // The picture goes once the ink is whole: it fades (styles.css), then leaves.
    inkWhole = () => {
      inkWhole = null;
      if (box.hidden) return box.remove();
      box.classList.add('gone');
      setTimeout(() => box.remove(), 400);
    };
    // Shown only while the ink is still to come: a picture that decodes after
    // the ink is whole would only cover it.
    // (One that fails to load is never shown, and goes with the rest.)
    const show = () => { if (inkWhole) box.hidden = false; };
    if (img.complete && img.naturalWidth) show(); else img.addEventListener('load', show, { once: true });
  }
  /* Declared HERE, above sizePlayerCanvas, because that function runs
     immediately on the line after its own definition and resets this -- and a
     `let` read before its declaration is executed is a temporal-dead-zone
     throw, not an undefined. Its meaning belongs with drawFlipFrame below. */
  let lastFlipDrawn = -1;
  /* What drawFlipFrame last put on screen: displayAt()'s input. */
  let lastShown = null;
  /* Same placement rule as lastFlipDrawn, same reason. Created lazily inside
     drawFlipFrame — the frames it caches are immutable for the life of the
     page, so index keys are safe and the store never needs invalidating except
     by the backing-store reset below. */
  let flipBitmaps = null;
  /* The page underneath, painted once (drawFlipFrame's flipUnderReady). Same
     placement rule, same reason: sizePlayerCanvas drops it with the backing
     store it was painted at. */
  let flipUnderCv = null;
  function sizePlayerCanvas() {
    const dpr = window.devicePixelRatio || 1;
    layoutPlayerCanvas();
    canvas.width = Math.round(authorW * dpr);
    canvas.height = Math.round(authorH * dpr);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.scale(dpr, dpr);
    // Assigning canvas.width CLEARS the bitmap, so whatever drawFlipFrame
    // believes is on screen is gone and the memo would skip the repaint,
    // leaving the player blank.
    //
    // NOT CURRENTLY REACHABLE, and said so rather than implied: this function
    // runs once, on the line after its own definition, before any frame has
    // been drawn. Every resize path goes to layoutPlayerCanvas(), which is CSS
    // only and deliberately does not clear. Removing this line passes the suite.
    // It stays because the one thing that would make it reachable -- calling
    // sizePlayerCanvas() again -- is exactly the change whose failure mode is a
    // blank player, and the reset costs nothing to keep beside the assignment
    // that causes it.
    lastFlipDrawn = -1;
    lastShown = null;     // nothing on the new backing store is owed a finish
    flipBitmaps = null;   // captures describe the old backing store
    flipUnderCv = null;   // ...and so does the page underneath
  }
  sizePlayerCanvas();
  // Rotate/resize should refit the display size without clearing the frame the
  // player has already painted — so re-layout CSS only. The backing store is
  // dpr-invariant here, so the existing pixels stay valid at the new CSS size.
  window.addEventListener('resize', layoutPlayerCanvas);
  window.addEventListener('orientationchange', layoutPlayerCanvas);
  // Caption wrapping or responsive control layout can change the shell height
  // without a window resize; re-fit (CSS display size only — never clears) when
  // it does. Observing the shell and mutating the sibling wrap can't loop.
  if (window.ResizeObserver) {
    const shellEl = document.getElementById('playerShell');
    if (shellEl) new ResizeObserver(() => layoutPlayerCanvas()).observe(shellEl);
  }

  // One way to fetch each module a drawing brings (settled, come or not); and
  // a drawing whose pens meet its paper waits for the paper's before its ink.
  const fetchJs = src => new Promise(r => { const s = document.createElement('script'); s.src = src; s.onload = s.onerror = r; document.head.appendChild(s); });
  if (window.SKRIBL_AWAKE) fetchJs(window.SKRIBL_AWAKE);   // what keeps the screen on while it plays: here before Play, which it has to ask in (and nothing waits for it)
  if (!window.SkriblGrain && window.SKRIBL_GRAIN && grainOf(data.background)
      && [data].concat(data.frames || []).some(f => (f.strokes || []).some(q => q.pen))) await fetchJs(window.SKRIBL_GRAIN);
  // ...and a drawing with watercolor in it the module that paints its water
  // (lib/watercolor.js, SKRIBL_WATERCOLOR): most have none.
  if (!window.SkriblWatercolor && window.SKRIBL_WATERCOLOR
      && [data].concat(data.frames || []).some(f => (f.strokes || []).some((q, k) => (q.start || !k) && q.pen === 'water'))) await fetchJs(window.SKRIBL_WATERCOLOR);
  // A PAINTING'S PICTURE WAITS FOR ITS PAINT TOO (X3): its water comes from a
  // helper thread a moment after its ink, so the post's picture goes once
  // both are there (rest, below, or Play), never over bare paper.
  let paintIn;
  const many = data.playbackMode === 'flip' && (data.frames || []).length > 1;
  if (inkWhole && window.SkriblWatercolor && SkriblWatercolor.has(data.strokes) && !many) {
    const go = inkWhole; let n = 0;
    inkWhole = () => { if (++n > 1 && inkWhole) go(); };
    paintIn = () => { paintIn = null; if (inkWhole) inkWhole(); };
  }
  // Restore all state and paint the finished drawing as the poster frame
  // (under the post's own picture, in slices, when playerPre showed one).
  loadSkribl(data);
  if (inkWhole && !strokes.length && !data.baseSnapshot) inkWhole();   // nothing to paint
  // A drawing with recolours brings the module that plays them, and only one
  // that has them: most have none (lib/recolorplay.js, SKRIBL_RECOLORPLAY).
  if (recolors.length && !window.SkriblRecolorPlay && window.SKRIBL_RECOLORPLAY) await fetchJs(window.SKRIBL_RECOLORPLAY);
  // ...and a softened photo the module that paints it with no rim, and the
  // geometry it uses (lib/photoblur.js, lib/photofit.js): most have none.
  if (photoBlur_ > 0 && window.SKRIBL_PHOTOBLUR) { await Promise.all(window.SKRIBL_PHOTOBLUR.map(fetchJs)); applyPhotoFilter(); }
  // ...and a drawing on a paper the module that lays its grain (lib/grain.js).
  if (bgGrain && !window.SkriblGrain && window.SKRIBL_GRAIN) { await fetchJs(window.SKRIBL_GRAIN); layGrain(); }

  // ---- Player-owned playback orchestrator ----
  // Reuses the shared timeline + replayTimelineToCanvas core (NO second replay
  // loop) but drives it with its own clock, so we get true pause/resume, a
  // progress bar, and looping. Compositing reuses clearAndRestore (baseSnapshot);
  // the photo shows through from the DOM layer loadSkribl already positioned.
  const timeline = buildPlaybackTimeline();
  // ITS WATER (lib/watercolor.js track): resting as the drawing rests, dried
  // out (or as it stood at its wrap), worked out a frame's few ms at a time.
  // A Flip's pages carry their own (drawFlipFrame, pageWater), not page 1's under all.
  timeline.water = many ? null : waterFor(strokes, timeline);
  if (timeline.water) {
    water = timeline.water; layWater();
    const rest = () => {
      if (paintIn && (timeline.water.played || timeline.water.laid())) paintIn();
      if (timeline.water.played) return;   // a replay or a seek drives it now (waterStep)
      const w = timeline.water, until = performance.now() + 12;
      const done = wrapPoints() ? w.reach(wrapPoints(), until) : w.end(until);
      drawWater();
      if (!done) requestAnimationFrame(rest);
    };
    requestAnimationFrame(rest);
  }
  // Flip playback (multi-frame): cycle whole frames at fps instead of replaying
  // one frame's strokes. Gated on playbackMode/flip so single-frame replays are
  // completely unaffected. Media (bg color + photo) sit behind the canvas from
  // loadSkribl(frame 0), so clearing the canvas per frame shows them through.
  const isFlip = data.playbackMode === 'flip' && Array.isArray(data.frames) && data.frames.length > 1;
  const flipFrames = isFlip ? data.frames : null;
  const flipFps = data.fps || 12;
  // Per-page hold (v109): a page occupies `hold` base-fps slots instead of one.
  // Read defensively — a payload written before v109 has no hold field at all, so
  // every page reads as 1 and playback is bit-for-bit what it always was.
  // lib/holdtiming.js owns the clamp and the cumulative table; the Flip editor
  // reads the same module, so a hold means one thing on both surfaces. The 4
  // used to be written out here as a literal, a copy of flip.js's MAX_HOLD with
  // nothing forcing them to agree. Inline fallback kept, as the other libs do.
  const _hold = (typeof window !== 'undefined' && window.SkriblHold) ? window.SkriblHold : null;
  // While the song plays in step with the drawing, the drawing keeps the
  // song's time, as heard (lib/holdtiming.js songClock: an audio stall left
  // every page after it early, for good).
  const songClk = _hold ? _hold.songClock() : null;
  /* PER-PAGE MILLISECONDS, not fps slots. A page carrying `draw` replays its
     own strokes over their recorded timing and is exempt from fps, so its
     duration is not a whole number of slots and the cumulative table cannot be
     denominated in them any more. lib/holdtiming.js owns the conversion; a
     document with no `draw` anywhere produces exactly the numbers the slot
     table used to, which is what keeps every existing post playing identically.

     THE FALLBACK DELIBERATELY DOES NOT REPRODUCE `draw`. Without the lib a
     drawing page plays as a still one, which is what this player did before
     the field existed — the fallback's job, stated at the top of holdtiming.js,
     is that a surface loading without the module "behaves exactly as it did",
     not that it reimplements the feature. Duplicating the reveal arithmetic
     here would put a second copy of the rule on the surface whose byte budget
     this project guards hardest, to serve a page that is already broken. */
  const _drawOf = f => !!(f && f.draw === true);
  const flipMs = isFlip
    ? (flipFrames.map(f => {
        const h = Math.round(Number(f && f.hold));
        // 8, not 4: the same ceiling holdtiming.js and validation.py carry. A
        // subdivided document stores holds up to 8, so clamping at 4 here made
        // every such page play half as long as the artist set it -- on the one
        // surface that has no lib to correct it.
        return (1000 / flipFps) * ((isFinite(h) && h >= 1) ? Math.min(h, 8) : 1);
      }))
    : null;
  /* THE PLAY ORDER (lib/holdtiming.js plan): every Flip is timed through
     it, a looped stretch (pages from..to on repeat, or forever) or not -- a
     plan without a loop gives the old answers, so there is one path and the
     whole Flip battery exercises it. A loop the lib does not accept is
     ignored, and the Flip plays as it always did. */
  const flipPlan = (isFlip && _hold && _hold.plan) ? _hold.plan(flipFrames, flipFps, data.loop) : null;
  const flipDurMs = isFlip
    ? (flipPlan ? flipPlan.cycle : Math.max(1, flipMs.reduce((a, b) => a + b, 0)))
    : 0;
  /* THE PAGE UNDERNEATH (lib/holdtiming.js underOf): one page painted,
     complete, beneath pages from..to. Painted ONCE -- alone, on the cleared
     canvas, through this file's one stroke painter -- and kept as an image;
     after that it is one drawImage a frame. It goes in BEHIND the page's ink
     (destination-over), so an eraser on the page reveals it rather than
     cutting it, as in the editor, where page ink is its own layer. */
  const flipUnder = (isFlip && _hold && _hold.underOf) ? _hold.underOf(data.under, flipFrames.length) : null;
  const flipUnderAt = i => !!flipUnder && i >= flipUnder.from && i <= flipUnder.to;
  function flipUnderReady() {
    if (!flipUnder || flipUnderCv) return;
    const s = getCanvasLogicalSize(), fu = flipFrames[flipUnder.page];
    ctx.clearRect(0, 0, s.width, s.height);
    if (fu && Array.isArray(fu.strokes) && fu.strokes.length) { if (window.SkriblWatercolor) SkriblWatercolor.pageWater(ctx, fu.strokes, pageWo()); paintStrokesStatic(fu.strokes); }
    flipUnderCv = document.createElement('canvas');
    flipUnderCv.width = canvas.width; flipUnderCv.height = canvas.height;
    flipUnderCv.getContext('2d').drawImage(canvas, 0, 0);
    lastFlipDrawn = -1;   // the canvas no longer holds what the memo believes
  }
  function flipUnderPaint(i) {
    if (!flipUnderAt(i) || !flipUnderCv) return;
    const s = getCanvasLogicalSize();
    ctx.save();
    ctx.globalCompositeOperation = 'destination-over';
    ctx.drawImage(flipUnderCv, 0, 0, s.width, s.height);
    ctx.restore();
  }
  /* WITHOUT THE LIB: elapsed time -> page index through the cumulative hold
     table, and no drawing-page progress (a page is simply up). The fallback
     keeps pages turning; it does not reproduce draw or loop. */
  function flipIndexAt(cycT) {
    let e = Number(cycT); if (!(e >= 0)) e = 0;
    let acc = 0;
    for (let i = 0; i < flipMs.length; i++) {
      acc += flipMs[i];
      if (e < acc) return i;
    }
    return flipMs.length - 1;
  }
  /* A FLIP FRAME IS STATIC, SO PAINTING IT TWICE IS PURE WASTE, and a plain RAF
     loop asks for it about five times per frame: requestAnimationFrame runs at
     the display's rate while the flipbook advances at fps, so at 12fps on a
     60Hz screen four of every five paints redraw a picture already on screen.

     Invisible while every page costs the same. A key page measures 0.4ms, so
     the extra four cost 1.6ms of an 83ms budget. A blurred in-between of the
     same drawing measures 41ms -- 26 samples of every stroke, five passes each
     -- and five of those is 205ms of work for 83ms of wall clock, which the
     loop simply cannot deliver.

     The memo is safe because the backing store is only cleared by
     sizePlayerCanvas(), which resets it; a plain resize deliberately re-lays
     out CSS only and leaves the painted frame alone (see below). Seek and the
     end-of-play paint go through here too and are correct without forcing: if
     the frame they want is already the one on screen, not repainting it is the
     right answer. */
  /* And a frame is rasterised at most ONCE per loaded document. The memo above
     stops repaints of the frame already on screen; this stops repaints of a
     frame the player has ALREADY shown once. A generated in-between is
     thousands of points and repainting it on every loop costs ~100-200ms on a
     phone -- the same stall the editor had, fixed by the same shared rule
     (lib/framebitmap.js): first paint is captured at the displayed resolution,
     every later visit is one drawImage. Keys are frame indices because the
     player's frames never change; the store is dropped only with the backing
     store (sizePlayerCanvas), whose captures it describes. */
  /* THE GLOWING DOT ON A FLIP PAGE THAT DRAWS ITSELF (the owner, after v328:
     "C, everywhere"): the same bead the Pad's replay rides, at the last point
     the page has revealed while it plays, and gone once the page is whole.
     The bead is made below; until it is (the poster is painted first), and
     while nothing plays, this does nothing. */
  let nibUp = null;
  function flipNibAt(p) { if (nibUp) nibUp(running ? p : null); }
  function drawFlipFrame(fi, prog) {
    const at = Math.max(0, Math.min(flipFrames.length - 1, fi));
    lastShown = { index: at, progress: prog };   // what is on screen, for displayAt (lib/holdtiming.js)
    const fr0 = flipFrames[at];
    if (flipUnderAt(at)) flipUnderReady();
    /* A DRAWING PAGE IS EXEMPT FROM BOTH MEMOS, and for the same reason it is
       exempt from fps: it changes. `at === lastFlipDrawn` skips a repaint of
       the page already on screen, which is right for a still page and would
       freeze this one on its first revealed stroke. The bitmap cache is worse
       than wrong here — it would serve a half-drawn capture as the whole page
       for the rest of the document's life, because the store is keyed by frame
       index and never invalidated. So: no memo, no cache read, no capture. */
    if (_hold && _drawOf(fr0)) {
      const s0 = getCanvasLogicalSize();
      ctx.clearRect(0, 0, s0.width, s0.height);
      /* How much has come due is lib/holdtiming.js's answer, not this file's.
         It used to be computed here, and the copy differed from the others at
         progress 0 — it revealed the first point of a page that had not yet
         started, where the editor revealed none. One owner, one boundary. */
      const pts = (fr0 && Array.isArray(fr0.strokes)) ? fr0.strokes : [];
      let n = 0, dry = true;
      if (pts.length) {
        n = _hold.dueCount(fr0, prog);
        // its paint follows the points shown, and at its last dries out a
        // frame's few ms at a time: at rest there, this page is asked again
        if (window.SkriblWatercolor) dry = SkriblWatercolor.pageDraws(ctx, pts, n, pageWo());
        if (n) paintStrokesStatic(pts.slice(0, n));
      }
      if (!dry) requestAnimationFrame(() => { if (!running && lastShown && lastShown.index === at && lastShown.progress === prog) drawFlipFrame(at, prog); });
      flipUnderPaint(at);
      flipNibAt(n > 0 && n < pts.length ? pts[n - 1] : null);
      lastFlipDrawn = -1;   // the next still page must repaint over this
      return;
    }
    flipNibAt(null);
    if (at === lastFlipDrawn) return;
    const s = getCanvasLogicalSize();
    const FB = window.SkriblFrameBitmap;
    if (FB && !flipBitmaps) flipBitmaps = FB.store();
    const hit = FB ? FB.get(flipBitmaps, at) : null;
    ctx.clearRect(0, 0, s.width, s.height);
    if (hit) { ctx.drawImage(hit, 0, 0, s.width, s.height); lastFlipDrawn = at; return; }
    const fr = flipFrames[at];
    if (fr && Array.isArray(fr.strokes) && fr.strokes.length) {
      if (window.SkriblWatercolor) SkriblWatercolor.pageWater(ctx, fr.strokes, pageWo());
      paintStrokesStatic(fr.strokes);
      flipUnderPaint(at);   // captured with the page: under is fixed for the document
      if (FB) {
        const dpr = window.devicePixelRatio || 1;
        const rect = canvas.getBoundingClientRect();
        const sz = FB.captureSize(canvas.width, canvas.height,
                                  rect.width * dpr, rect.height * dpr);
        if (FB.wants(flipBitmaps, fr.strokes.length, sz.w, sz.h))
          FB.capture(flipBitmaps, at, canvas, sz.w, sz.h);
      }
    } else flipUnderPaint(at);   // an empty page over the page underneath shows just that
    lastFlipDrawn = at;
  }
  // AT REST, THE POSTER PAGE (lib/holdtiming.js posterOf), the one its card
  // and every other surface show. loadSkribl painted page 0, and a Flip that
  // starts on a page meant to stay underneath opened on that page alone:
  // Blooby's link showed his card with nobody on it.
  //
  // AND THE FIRST PAINT STOPS HERE. Under the post's picture (a Flip's since
  // FUTURE 6x) loadSkribl lays page 0 in slices, and drawing a page here does
  // not clear through clearAndRestore, so the slices went on laying page 0
  // over the page at rest: its see-through ink twice, or over the page drawn
  // on the one kept under. A new restoreSeq ends them, and their end lets the
  // picture go (paintStrokesStatic's `whole`) over the page at rest.
  // ...unless the artist wrapped it on a page (Wrap, a moment: the post's
  // `wrap: { page }`); one that is not a page of this Flip is no wrap.
  if (isFlip && _hold && _hold.posterOf) {
    const w = data.wrap && data.wrap.page;
    restoreSeq++; drawFlipFrame(Number.isInteger(w) && w >= 0 && w < flipFrames.length ? w : _hold.posterOf(flipFrames, data.under), 1);
  }
  const totalMs = isFlip ? flipDurMs : (timeline.length ? timeline[timeline.length - 1].playT : 0);
  const songMs = isFlip ? musicFollow && musicFollow.ms || 0 : timeline.thru ? totalMs : 0;
  const flipEndMs = flipDurMs * Math.max(1, Math.ceil(songMs / flipDurMs - 0.01));
  // ITS WRAPPING PAPER (Wrap, step 2: skribl/papers.py) over the drawing,
  // as see-through as the artist said, until it plays or is scrubbed.
  // Styled here, not in player.css: above the canvas (z-index 1), its box
  // (--dw, --dh: in full screen too, never stretched to the screen), taps
  // going through. One that draws itself (step 3, Before Play: the
  // page says its ground) is a canvas on that ground, which
  // lib/paperdraws.js draws it into.
  const G = window.SKRIBL_PAPER_GROUND;
  let paper = window.SKRIBL_PLAYER_ID && data.wrap && data.wrap.paper && (G ? document.createElement('canvas') : new Image());
  if (paper) {
    paper.alt = '';
    paper.className = 'wrap-paper';
    paper.style.cssText = 'position:absolute;inset:0;margin:auto;width:var(--dw,100%);height:var(--dh,100%);pointer-events:none;z-index:2;opacity:' + (1 - (data.wrap.paper.see | 0) / 100);
    if (G) paper.style.background = G;
    else paper.src = window.SKRIBL_PLAYER_BASE + '/' + encodeURIComponent(window.SKRIBL_PLAYER_ID) + '/paper';
    canvasWrap.appendChild(paper);
  }
  // THE PAPER IS THE BUTTON, AND IT COMES OFF THE ARTIST'S WAY (Wrap, step 3:
  // lib/wrapopen.js, fetched only for a wrapped drawing). Play waits the lead
  // open() gives, so the drawing begins a third of the way in; a scrub lets
  // it go at once. Until the module is here, the paper just goes.
  let opener = null;
  // The nib rides the drawing, so it is what stays under the paper.
  if (paper && window.SKRIBL_WRAPOPEN) fetchJs(window.SKRIBL_WRAPOPEN).then(() => { if (paper && window.SkriblWrapOpen) opener = SkriblWrapOpen.cover(paper, data.wrap.paper, () => play(), pPlay, nib); });
  // ITS TUNE (Wrap, step 4: lib/gifttune.js, fetched only for a wrap whose
  // paper plays one): it plays as the paper comes off and hands over to the
  // drawing's own music, which waits for it (musicAt) and rises as the tune
  // falls (musicXf). Its bytes are asked for with the page, the sound on (it
  // starts on), so a phone's connection has them by the tap; it plays from
  // the tap, never before.
  const giftTune = !!(paper && data.wrap.paper.tune === true && window.SKRIBL_GIFTTUNE);
  const giftSrc = window.SKRIBL_PLAYER_BASE + '/' + encodeURIComponent(window.SKRIBL_PLAYER_ID) + '/paper/tune';
  if (giftTune) fetchJs(window.SKRIBL_GIFTTUNE).then(() => { if (!muted && window.SkriblGiftTune) SkriblGiftTune.ask(giftSrc); });
  let gift = null, musicAt = 0, musicXf = 0;
  const unwrap = (quick) => {
    let lead = 0, took = 0;   // how long the drawing waits; how long the paper takes from here (a pulled one, the rest of its way)
    if (opener) { lead = opener.open(quick); took = opener.took; }
    else if (paper) paper.remove();
    if (paper && !quick && giftTune && !muted && window.SkriblGiftTune) {   // muted, it is not played
      gift = SkriblGiftTune.start({
        ctx: audioCtx, on: !muted, music: !!(audioCtx && post.hasAudio),
        src: giftSrc, fade: data.wrap.paper.fade,
        ms: took,
        ended: () => syncAudioSession() });
      if (gift && gift.at) { musicAt = gift.at; musicXf = gift.xf; }
    }
    paper = opener = null;
    return lead;
  };
  // A pause, a scrub, Restart or Watch again: the tune is over, and the
  // drawing's music is its own again, held for nothing.
  const giftOff = () => {
    if (gift) gift.stop();
    gift = null;
    musicAt = musicXf = 0;
  };
  let lapping = false;   // a loop's lap (onEnded): the tune plays on through it

  const pPlay = document.getElementById('playerPlayBtn');
  const pRestart = document.getElementById('playerRestartBtn');
  const pLoop = document.getElementById('playerLoopBtn');
  const pMute = document.getElementById('playerMuteBtn');
  const pFull = document.getElementById('playerFullBtn');
  const pCopy = document.getElementById('playerCopyBtn');
  const pFill = document.getElementById('playerProgressFill');
  const pTrack = document.getElementById('playerProgress');
  const pAt = document.getElementById('playerAt');
  const pDur = document.getElementById('playerDur');
  // THE ARTIST'S CLOCK under the track, for a Pad: where the drawing is, in
  // the time it took to draw, and how long that was -- the numbers the line
  // beneath them talks in (lib/replayline.js clockMap). A Flip has no such
  // clock and keeps the replay's.
  const clock = SkriblReplayLine.clock;
  const _map = isFlip ? null : SkriblReplayLine.clockMap(timeline, strokes);
  const atMs = ms => _map ? _map(ms) : ms;
  if (pDur) pDur.textContent = clock(atMs(totalMs));
  // WHICH SITTING, BETWEEN THE CLOCKS (round four's A): "0:04 · sitting 4 of 9 ·
  // 0:14", in the clocks' own ink, for a drawing made in more than one.
  const pSit = !isFlip && sittingFracs && pDur ? pDur.parentNode.insertBefore(document.createElement('span'), pDur) : null;
  let strip = null;   // the scrubber (below), painted with the progress

  const ICON_PLAY_P = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>';
  const ICON_PAUSE_P = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/></svg>';
  const ICON_SOUND_P = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 5 6 9H2v6h4l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M19 5a9 9 0 0 1 0 14"/></svg>';
  const ICON_MUTED_P = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 5 6 9H2v6h4l5 4z"/><path d="m16 9 5 6"/><path d="m21 9-5 6"/></svg>';

  let running = false;
  // Play pressed while a far jump races there (seekRacing): it starts when the
  // drawing lands, and the button says Pause meanwhile, as it will then.
  let queued = false, flipWarm = null;
  let rafId = null;
  let elapsedBase = 0;   // ms elapsed before the current run segment
  let segStart = 0;      // performance.now() at the current segment's start
  let waitAudio = false; // the paper still coming off: the music starts with the drawing (frame)
  let idx = 0;           // next timeline index to draw
  // OFF to start, like every other player of a Skribl since Nov 15 (the
  // owner: "Start with it off by default"): it plays once and rests on the
  // finished drawing; the button ships unlit to match, and turns it on.
  // UNLESS ITS ARTIST PICKED ON A LOOP (the Post sheet's Plays, Dec 20:
  // `playLoop: true`): then it starts lit, and the button still stops it.
  let loop = !!data.playLoop;
  let strokeComp = null; // wet/dry stroke compositor for low-opacity replay (flag-gated)
  let muted = false;
  let _fade = null;      // the controls stepping back in full screen (below)
  let _smart = null, _smartWas = null;   // the band's colours read from the drawing (below)
  let barAt = 0;         // where the progress bar stands, 0 to 1 (setProgress)
  // lib/seekcache.js: copies of the canvas a seek starts from (see editorSeek).
  const seekCache = (!isFlip && timeline.length && window.SkriblSeekCache)
    ? SkriblSeekCache.make(canvas, timeline) : null;

  function setPlayIcon() {
    if (!pPlay) return;
    pPlay.innerHTML = running || queued ? ICON_PAUSE_P : ICON_PLAY_P;
    pPlay.setAttribute('aria-label', running || queued ? 'Pause' : 'Play');
    // Stopped, the controls come back, whoever stopped it. Only stopped: a
    // drawing that repeats starts over without stopping (onEnded), and a poke
    // there brought them back every lap -- for good, on anything shorter than
    // the fade's quiet spell.
    if (_fade && !running) _fade.poke();
    // A play, a pause or the end changes what lies under the band.
    const now = running || queued;
    if (_smart && now !== _smartWas) { _smartWas = now; _smart.read(); }
  }
  function setProgress(frac) {
    barAt = frac;
    if (pFill) pFill.style.width = Math.max(0, Math.min(1, frac)) * 100 + '%';
    if (pAt) pAt.textContent = clock(atMs(Math.max(0, Math.min(1, frac)) * totalMs));
    if (pSit) pSit.textContent = SkriblReplayLine.sitting(sittingFracs, frac);
    if (strip) strip.paint(frac);
    // A slider that only reports its value on keypress is wrong the moment
    // playback moves on its own, which is most of the time.
    if (pTrack && window.SkriblScrub) window.SkriblScrub.sync(pTrack, frac);
  }
  // A small nib that rides the current replay point so watching reads as a hand
  // drawing rather than lines appearing. Player-only; positioned in display px
  // inside canvasWrap (which loadSkribl/sizePlayerCanvas size to the fitted
  // display rect). It reads the same timeline points the replay draws — no new
  // timing loop, no effect on the drawing itself.
  const nib = document.createElement('div');
  nib.className = 'player-nib';
  nib.hidden = true;
  if (canvasWrap) canvasWrap.appendChild(nib);
  // THE CANVAS, NOT THE WRAPPER. This measured canvasWrap on the premise stated
  // above it -- that layoutPlayerCanvas sizes the wrapper to the fitted display
  // rect -- which is true on the page and false in full screen: the Fullscreen
  // UA stylesheet forces the top-layer element to `width: 100% !important`, so
  // the wrapper becomes the whole screen and the canvas is CENTRED inside it.
  // The nib was then scaled by the screen's width over the drawing's and placed
  // from the screen's corner, and rode across the display nowhere near its own
  // line. The in-post player had the same defect from the same premise and
  // fixed it the same way (inlineplayer.js's setNib); this is that fix, on the
  // other implementation, where it was never made.
  //
  // Reduces to the old arithmetic at rest, where the two boxes coincide and
  // both offsets are zero -- so one mapping serves the page, full screen, and
  // whatever sizes the wrapper next.
  function nibGeom() {
    const cr = canvas.getBoundingClientRect();
    const wr = canvasWrap.getBoundingClientRect();
    return { s: (authorW && cr.width) ? cr.width / authorW : 1,
             ox: cr.left - wr.left, oy: cr.top - wr.top };
  }
  // replayTimelineToCanvas returns the NEXT index, so the point just drawn is
  // nextIdx - 1. Nothing drawn yet (index 0) -> keep the nib hidden.
  //
  // A SIZE IN THE PEN, by the same rule and for the reasons inlineplayer.js
  // states at length: `p.size * s` is how wide the stroke comes out on this
  // screen, and a nib is a little over that. It answers to the scale and to the
  // pen at once, and cannot be out of proportion with the line it is making,
  // because it is defined against that line.
  //
  // 1.9x rather than 1.4x, which is the shape of THIS bead and not a different
  // opinion: it is a radial gradient whose inner 30% is the only opaque part,
  // so the element has to be wider than a solid dot for the visible point to
  // come out the same size.
  //
  // Out here rather than in the body for the reason playerFitScale's note
  // gives: a counted span includes its prose.
  function showNibAtIndex(nextIdx) { showNibAt(nibOf(timeline, nextIdx)); }
  function showNibAt(p) {
    if (!p) { nib.hidden = true; return; }
    const g = nibGeom();
    const s = g.s;
    nib.style.setProperty('--nb',
      Math.max(5, Math.min(90, 1.9 * (p.size || 8) * s)) + 'px');
    nib.style.left = (g.ox + p.x * s) + 'px';
    nib.style.top = (g.oy + p.y * s) + 'px';
    nib.classList.toggle('erase', !!p.erase);
    // Tint the bead to the ink; erasing keeps the neutral hollow ring.
    if (!p.erase) nib.style.setProperty('--nib-rgb', nibRGB(p.color));
    nib.hidden = false;
  }
  function hideNib() { nib.hidden = true; }
  nibUp = showNibAt;   // a Flip page that draws itself rides it too (drawFlipFrame)
  // Keep a paused/idle nib aligned if the viewport changes scale under it.
  window.addEventListener('resize', () => { if (!nib.hidden) showNibAtIndex(idx); });
  // ---- Player audio: gapless Web Audio loop bed --------------------------
  // Play the SAME loop the post bakes instead of the raw <audio>:
  // buildLoopAudioBuffer() folds the crossfade and slices [trimStart,trimEnd]
  // into one AudioBuffer, played on an AudioBufferSourceNode with loop=true so
  // the wrap is sample-accurate — gapless and drift-free, matching the editor's
  // live monitor. We own a GainNode (mute) and start the source at a phase
  // offset from the drawing clock so play/resume/seek stay aligned under the
  // replay. The decoded source + trim/crossfade state are set by loadSkribl().
  let paSource = null, paFade = null, paGain = null, paBuffer = null, paGen = 0;
  function paLoopBuffer() {
    // Build once and cache — the player's trims/crossfade don't change post-load.
    if (!paBuffer) {
      try { paBuffer = SkriblAudioLoop.loopSource(_loopNow()); } catch (e) {
        // NOT silent any more (v210). This catch swallowed the exception, which
        // made "the builder threw" and "the builder returned null" identical
        // to every caller — and erased the one piece of evidence that would
        // have named the iPhone silence in a day instead of a week. The permanent
        // diagnostic path is a warning; the harness pins the equivalence class.
        console.warn('skribl: loop buffer build failed', e);
        paBuffer = null;
      }
    }
    return paBuffer;
  }
  function paStop() {
    // Bump the generation FIRST: a start awaiting its unlock must not land
    // after the user stopped (v209 review F1 — the counter existed in the Pad
    // path but nothing ever incremented it on stop).
    paGen++;
    if (audioEl && !audioEl.paused) { try { audioEl.pause(); } catch (e) {} }   // native fallback, if it took over (H1)
    // Faded out, not cut off (lib/audioloop.js fadeOut): stopped mid-wave,
    // the sound would jump to silence in one sample, a click.
    if (paSource) { SkriblAudioLoop.fadeOut(paSource, paFade); paSource = paFade = null; }
    if (songClk) songClk.ended();
  }
  // Start the loop bed aligned to a drawing-elapsed position (ms). Returns false
  // (a no-op) if audio isn't decoded yet — the drawing still plays and a later
  // start (next play/seek) picks the audio up once the buffer is ready.
  //
  // v210, and this is the whole bug the iPhone found. The player builds its
  // AudioContext in loadSkribl(), which on a share link runs at PAGE LOAD with
  // no user activation, so iOS hands back a SUSPENDED context. This function
  // used to fire-and-forget resume() and then start() anyway, which sets
  // paSource without producing a sound. A1's repair in play() was then
  // unreachable, because it only retried `if (running && !paSource)` — and
  // paSource was already non-null. A source object existing is NOT the same as
  // audible playback, and treating them as equivalent is what let A1 look
  // fixed for three builds while every shared link was silent on iPhone.
  // Desktop never showed it: its context is running from the start, so the
  // suspended branch is dead code there — including in the harness.
  //
  // So: no source is EVER constructed while the context is suspended. The
  // unlock is awaited, the generation is re-checked after the await (a Stop or
  // a second Play during the wait must win), and only a confirmed 'running'
  // context gets a source. paSource now means "started on a running context".
  function paStartAtElapsed(drawAt) {
    if (!audioCtx || waitAudio) return false;   // the paper still coming off: the music waits for the drawing
    let elapsedMs = drawAt / replayRate * musicRate();   // where the CLIP is: see musicRate()
    const buf = paLoopBuffer();
    if (!buf) return false;
    paStop();
    const gen = ++paGen;
    const mk = () => {
      // Re-check EVERYTHING that could have changed across the await.
      if (gen !== paGen || !audioCtx || audioCtx.state !== 'running') return false;
      // And start where the drawing is BY NOW. An unlock that lands late (iOS)
      // started the song where Play was pressed, and the song's clock then
      // took the drawing back there.
      if (running) elapsedMs = (drawAt = elapsedBase + segElapsed()) / replayRate * musicRate();
      // paGain is the sound switch: the mute button glides it (below).
      if (!paGain) { paGain = audioCtx.createGain(); paGain.gain.value = muted ? 0 : 1; paGain.connect(audioCtx.destination); }
      const dur = buf.to - buf.from;
      const offset = dur > 0 ? (((elapsedMs / 1000) % dur) + dur) % dur : 0;
      const src = audioCtx.createBufferSource();
      src.buffer = buf.buffer; src.loop = true; src.loopStart = buf.from; src.loopEnd = buf.to;
      /* THE MUSIC KEEPS UP, AND PITCH-SHIFTS DOING IT -- the same trade the
         preview path makes a thousand lines up, for the same reason: a clip
         running at its own rate under a 2x drawing drifts a whole take out of
         sync, and a drawing that finishes while its music is halfway through
         is worse to watch than a chipmunk. The stored clip is untouched; this
         is one playback's rate. */
      try { src.playbackRate.value = musicRate(); } catch (e) {}
      // Begun from silence (lib/audioloop.js fadeIn), its own gain ahead of the switch.
      const fade = SkriblAudioLoop.fadeIn(audioCtx, src, paGain);
      // Handed over from the gift's tune: rising as the tune falls.
      if (musicXf && window.SkriblGiftTune) { SkriblGiftTune.rise(fade, musicXf); musicXf = 0; }
      // A moment ahead and as far into the clip (lib/audioloop.js LEAD).
      try { src.start(fade.at, buf.from + (dur > 0 ? (offset + SkriblAudioLoop.LEAD * musicRate()) % dur : 0)); } catch (e) { fade.disconnect(); return false; }
      paSource = src; paFade = fade;
      // In step only while the clip keeps the drawing's rate (musicRate).
      if (songClk && musicRate() === replayRate) songClk.began(audioCtx, drawAt, replayRate, fade.at - SkriblAudioLoop.LEAD);
      return true;
    };
    if (audioCtx.state === 'running') return mk();
    // v211 (v210 review H1): parity with the editor. If Web Audio cannot
    // unlock — resume() rejects, never settles (iOS leaves it pending), or
    // resolves onto a context that still isn't running — hand off to the
    // native <audio> element loadSkribl already created from the same media,
    // aligned to the drawing position. A browser where Web Audio will not
    // unlock but <audio> would play must not stay silent because Web Audio
    // was tried first. Nothing is swallowed: the reason is logged.
    const nativeFallback = (why) => {
      // Guard against a stale attempt (a Stop or a newer Play happened), but
      // NOT against our own paStop(): paStartAtElapsed calls paStop() before
      // bumping to `gen`, so `gen` IS the current generation here.
      if (gen !== paGen) return;
      paGen++;
      console.warn('skribl: player web audio unavailable — ' + why + ' — using native audio');
      if (!audioEl) return;
      try {
        const dur = buf.to - buf.from;
        const off = dur > 0 ? (((elapsedMs / 1000) % dur) + dur) % dur : 0;
        audioEl.currentTime = trimStart + off;
        audioEl.loop = true;
        const pp = audioEl.play();
        if (pp && pp.catch) pp.catch((e) => console.warn('skribl: native audio failed too', e));
      } catch (e) { console.warn('skribl: native audio failed too', e); }
    };
    let p = null;
    try { p = audioCtx.resume(); } catch (e) { nativeFallback('resume threw'); return false; }
    if (p && p.then) {
      let settled = false;
      p.then(() => { settled = true; if (!mk()) nativeFallback('context not running after resume'); },
             (e) => { settled = true; nativeFallback('resume rejected: ' + ((e && e.message) || e)); });
      setTimeout(() => { if (!settled && !paSource) nativeFallback('resume never settled'); }, 600);
    } else if (!mk()) {
      nativeFallback('synchronous resume did not reach running');
    }
    // The drawing never waits on audio; the loop joins when the context is up.
    return false;
  }
  // Loop bed replaces <audio>; the gapless source loops itself, so frame() no
  // longer wraps the audio. elapsedBase carries the aligned position on resume.
  function audioStart() { paStartAtElapsed(elapsedBase); }
  function audioPause() { paStop(); }

  // ---- Scrubbing ----
  // Seek to a fraction of the timeline: recomposite the base frame, then replay
  // from index 0 up to the target elapsed via the shared replay helper (no
  // second loop). elapsedBase carries the seek position; a subsequent play()
  // resumes from there. Audio is moved to the matching point in its loop window
  // so the music follows the scrubber instead of restarting or lagging behind.
  let wasRunning = false;
  function seekTo(frac) {
    unwrap(true);
    giftOff();
    frac = Math.max(0, Math.min(1, frac));
    const targetMs = totalMs * frac;
    cancelAnimationFrame(rafId);
    running = false;
    setPlayIcon();
    if (isFlip) {
      const cycT = flipDurMs ? (targetMs % flipDurMs) : 0;
      // A SCRUB ASKED FOR THIS PAGE: no finish-first guard (lib/holdtiming.js).
      // Its very end is its last page, whole, and Play begins again from there.
      const end = frac === 1 && flipEnds();
      if (end) flipLast();
      else if (flipPlan) {
        const _s = _hold.displayAt(flipPlan, flipFrames, targetMs, null);
        drawFlipFrame(_s.index, _s.progress); lastShown.slot = _s.slot;
      } else drawFlipFrame(flipIndexAt(cycT), 0);
      elapsedBase = end ? 0 : targetMs; setProgress(frac); hideNib();
      return;
    }
    // The bar and the clock are where it was pointed AT ONCE, while a far
    // first jump races there (seekCanvas); a jump that lands at once sets the
    // same. Audio alignment is handled on resume: elapsedBase drives the loop
    // bed's phase in audioStart(), so there's no per-seek audio work.
    elapsedBase = targetMs;
    setProgress(frac);
    // idx 0 is never taken as where the canvas stands (lib/seekcache.js): the
    // finished drawing sits on it before the first Play while idx is still 0.
    seekCanvas(seekCache, timeline, targetMs, idx, strokeComp, (i, comp) => {
      idx = i; strokeComp = comp;
      showNibAtIndex(idx);
      if (queued) { queued = false; play(); }
    }, (i, comp) => { idx = i; strokeComp = comp; showNibAtIndex(idx); });
  }
  // For the suite (verify_replayspeed), as the in-post player's seek(ms) is: an
  // exact place to seek to, and what the canvas then stands on once it lands
  // (a promise, for a far first jump that races there).
  window.__skriblPlayerSeek = (f) => {
    seekTo(f);
    return new Promise((res) => { const t = () => seekRacing() ? requestAnimationFrame(t) : res({ idx, ms: elapsedBase,
      held: seekCache ? seekCache.held() : null, drawn: seekCache ? seekCache.drawn() : null, gap: seekCache ? seekCache.gap() : null }); t(); });
  };
  // ...and which page a Flip stands on (verify_wrap: the page it rests on).
  window.__skriblPlayerPage = () => lastFlipDrawn;
  // A FLIP'S PAINT, WORKED OUT AHEAD (lib/watercolor.js ahead): each page's
  // dried picture, a frame's few ms at a time from here, the page at rest
  // and the one underneath first, so no page waits on its first showing;
  // Play waits for the last of them (queued, as for a seek's race).
  if (isFlip && window.SkriblWatercolor && SkriblWatercolor.ahead) {
    const w = data.wrap && data.wrap.page, rest = Number.isInteger(w) && w >= 0 && w < flipFrames.length ? w
      : (_hold && _hold.posterOf ? _hold.posterOf(flipFrames, data.under) : 0);
    flipWarm = SkriblWatercolor.ahead(flipFrames, [rest].concat(flipUnder ? [flipUnder.page] : []), pageWo, () => {
      flipWarm = null;
      if (queued && !seekRacing()) { queued = false; play(); }
    });
  }
  // Keyboard seeking for the SHARED player, which did not even claim the role:
  // a bare div with mousedown/touchstart, so a link sent to a stranger was
  // pointer-only. Same seekTo() the drag path uses.
  if (pTrack && window.SkriblScrub) {
    window.SkriblScrub.attach(pTrack, {
      seek: (f) => seekTo(f),
      frac: () => isFlip ? barAt : totalMs ? Math.min(1, elapsedBase / totalMs) : 0,
    });
  }

  /* THE VIEWER'S SPEED ("it sometimes draws too fast or slow and I'd
     like to control that"). One number, `replayRate`, already defined above
     for the Pad's preview -- and the comment there says why it is safe to
     reuse: speed describes the ACT OF LOOKING and never the work, which is
     why serializeSkribl() must not learn about it and why there is a pin on
     exactly that. A viewer choosing to watch at half speed is the same kind
     of choice as an author reviewing a draft at double.

     ONLY THE CLOCK IS SCALED. The stored `t` values are the artifact and are
     never touched, so a slow watch cannot rewrite the timing somebody drew.
     Everything downstream -- the flip hold table, the stroke timeline, the
     progress fraction -- keeps working off the scaled elapsed without knowing
     a rate exists. */
  function segElapsed() {
    return (performance.now() - segStart) * replayRate;
  }

  function flipEnds() { return !(flipPlan && flipPlan.forever); }
  function flipLast() { drawFlipFrame(flipPlan ? flipPlan.slots[flipPlan.slots.length - 1] : flipFrames.length - 1, 1); }
  function frame() {
    let elapsed = elapsedBase + segElapsed();
    // THE PAPER IS STILL COMING OFF (unwrap's lead): the clock reads before
    // zero, nothing is drawn, and the drawing and its music begin at zero.
    if (elapsed < 0) { rafId = requestAnimationFrame(frame); return; }
    if (waitAudio && performance.now() >= musicAt) { waitAudio = false; audioStart(); }
    if (songClk) { const t = songClk.at(elapsed); elapsedBase += t - elapsed; elapsed = t; }
    if (songMs && !(isFlip && loop) && paSource && !paSource.over && songMs - elapsed < 500 * replayRate && musicRate() === replayRate) paSource.over = !SkriblAudioLoop.fadeOut(paSource, paFade, songClk.when(songMs));
    if (isFlip) {
      const cycT = flipDurMs ? (elapsed % flipDurMs) : 0;
      /* THROUGH displayAt(): no instant of the live clock supplies progress 1
         while a drawing page is still current, so without it nothing ever
         paints that page's last stroke. See lib/holdtiming.js. */
      const _d = flipPlan ? _hold.displayAt(flipPlan, flipFrames, elapsed, lastShown)
                          : { index: flipIndexAt(cycT), progress: 0 };
      drawFlipFrame(_d.index, _d.progress);
      if (flipPlan) lastShown.slot = _d.slot;
      setProgress(flipDurMs ? (flipPlan ? _hold.wrapMs(flipPlan, elapsed) : cycT) / flipDurMs : 1);
      // The dot is drawFlipFrame's now: shown on a page that draws, hidden on the rest.
      // A FOREVER loop never ends, whatever the player's own loop says: the
      // stretch is meant to keep going for as long as it is on screen.
      if (!loop && flipEnds() && elapsed >= flipEndMs) { flipLast(); onEnded(); return; }
      rafId = requestAnimationFrame(frame);
      return;
    }
    if (timeline.water && !(paSource && musicRate() === replayRate)) elapsed = waterHold(timeline, elapsed, d => segStart += d);
    // The copies a later scrub starts from are taken as playback passes them.
    idx = replayStep(seekCache, timeline, idx, elapsed, strokeComp);
    setProgress(totalMs ? elapsed / totalMs : 1);
    showNibAtIndex(idx);
    if (idx < timeline.length) rafId = requestAnimationFrame(frame);
    // The water dries out before the replay ends, as it did after its Done.
    else if (!waterEnd(timeline)) rafId = requestAnimationFrame(frame);
    else { if (strokeComp) { strokeComp.finish(); strokeComp.present(); showNibAtIndex(idx); } onEnded(); }
  }

  // Late-decode hook (module scopes differ): when the buffer arrives
  // mid-playback, start the loop where the drawing already is.
  window._skriblLateAudio = () => { if (running) paStartAtElapsed(elapsedBase + segElapsed()); };

  // (A FLIP COUNTS NO POINTS, for `fresh` below: held, or pointed at on its bar, it goes on from where its clock stands.)
  function play() {
    if (running || (!timeline.length && !isFlip)) return;
    if (!lapping) giftOff();   // Watch again or Restart: the drawing's music only
    const lead = unwrap();
    document.body.classList.remove('playback-paused');
    // Unlock the AudioContext inside the click gesture — and AWAIT it (v202
    // review amendment, A1): resume() is promise-returning, and iOS Safari can
    // report 'suspended' until that promise resolves. The old fire-and-forget
    // call let AudioBufferSourceNode.start() run against a context that never
    // actually unlocked. The drawing does not wait (begin() runs on its own
    // path); only the AUDIO start is gated on the resolved resume, via the
    // second audioStart() below once the context is genuinely running.
    if (audioCtx && audioCtx.state === 'suspended') {
      // Ask for the unlock INSIDE the gesture — iOS is far happier resuming
      // here than from a later callback. The result is not acted on here:
      // paStartAtElapsed owns the "only start on a running context" rule, so
      // whichever of the two resumes wins, no source exists until the context
      // genuinely reports running. The old retry (`if (running && !paSource)`)
      // is GONE — it was unreachable, because begin() had already set paSource
      // by starting a silent source on the suspended context (v210).
      try { audioCtx.resume(); } catch (e) { console.warn('skribl: resume threw', e); }
    }
    const fresh = !(isFlip ? elapsedBase : idx);
    const begin = () => {
      running = true;
      if (fresh) strokeComp = strokeCompositor(ctx, canvas);
      segStart = performance.now() + lead;
      waitAudio = elapsedBase + segElapsed() < 0 || performance.now() < musicAt;
      audioStart();
      rafId = requestAnimationFrame(frame);
      setPlayIcon();
    };
    // Before the async clearAndRestore() below, because claim() must run inside
    // the click gesture. running is still false here and begin() owns setting
    // it, so the intent is passed explicitly.
    syncAudioSession(true);
    // Mid-race the drawing is not yet where it was pointed, and the first
    // frame would draw the rest of the way at once: the freeze the race is
    // there to avoid. So Play waits for the landing (seekTo comes back here),
    // AFTER the unlock and the claim above, which have to happen in the tap.
    if (seekRacing() || flipWarm) { queued = true; setPlayIcon(); return; }
    if (fresh) {
      elapsedBase = 0;
      setProgress(0);
      hideNib();                // clear any nib left from a prior paused run
      clearAndRestore(begin);   // clear + redraw baseSnapshot, then start
    } else {
      begin();                  // resume: keep the partial drawing on canvas
    }
  }

  // THE SESSION IS HELD ONLY WHILE THIS PLAYER IS ACTUALLY MAKING SOUND.
  // It used to be claimed on the play/pause tap BEFORE the branch that decides
  // which of the two it is, and released nowhere — so a Pause tap claimed the
  // session on its way to stopping the audio, and the first Play held it until
  // the tab closed. The failure is not silence, which is why nothing caught it:
  // it is a Control Center and lock-screen entry saying Skribl is playing when
  // it is not, and the viewer cannot clear it.
  //
  // Routed through one function so the edges cannot drift apart again. claim()
  // is a no-op when the session is already held, which is what keeps a LOOP
  // restart from tearing the session down and reacquiring it every pass.
  // See lib/audiosession.js.
  // `willRun` overrides the CURRENT running flag for the one caller that has to
  // claim before it is set: play() must claim inside the click gesture, but
  // running only becomes true in begin(), which clearAndRestore() may defer to
  // a later tick. Setting running early instead would be a real behaviour
  // change — the frame loop and the scrub handler both read it — so the intent
  // is passed rather than the state being faked.
  const audibleNow = (willRun) =>
    ((post.hasAudio && (willRun === undefined ? running : willRun)) || !!(gift && gift.playing())) && !muted;
  function syncAudioSession(willRun) {
    const s = window.SkriblAudioSession;
    if (!s) return;
    if (audibleNow(willRun)) s.claim(); else s.release();
  }

  function pause() {
    if (queued) { queued = false; setPlayIcon(); syncAudioSession(); }
    if (!running) return;
    running = false;
    cancelAnimationFrame(rafId);
    elapsedBase = Math.max(0, elapsedBase + segElapsed());   // paused while the paper comes off: no lead left
    giftOff();
    audioPause();
    setPlayIcon();
    syncAudioSession();
  }

  function restart() {
    cancelAnimationFrame(rafId);
    running = false;
    queued = false;
    seekStop();   // from the start, not from where a race was going
    audioPause();
    elapsedBase = 0;
    idx = 0;
    play();
  }

  function onEnded() {
    running = false;
    document.body.classList.remove('playback-paused');
    audioPause();
    setProgress(1);
    hideNib();   // finished poster shows without the nib
    // Reset so the next Play restarts cleanly rather than resuming at the end.
    elapsedBase = 0;
    idx = 0;
    // Loop first, and only sync if it does NOT restart: releasing here and
    // reclaiming inside restart() would drop and retake the session on every
    // lap, which is exactly the churn a held session should not produce. The
    // button likewise: a lap goes on saying Pause (restart's play sets it).
    if (loop) { lapping = true; restart(); lapping = false; } else { setPlayIcon(); syncAudioSession(); }
  }

  if (pPlay) pPlay.addEventListener('click', () => {
    // The claim has to happen on the PLAY branch, inside the gesture. This
    // player starts UNMUTED, so on iOS the ringer switch would otherwise
    // silence a shared link's music entirely; claimed here rather than in the
    // mute toggle for that reason. play() and pause() both end by syncing, so
    // the tap only has to pick the right one. See lib/audiosession.js.
    running || queued ? pause() : play();
  });
  if (pRestart) pRestart.addEventListener('click', restart);
  // FULL SCREEN. The profile stage has it and /s/<id> -- the page a person
  // actually sends somebody -- must too. The two players are separate
  // implementations for a reason (this one is the editor's engine; the in-post
  // one is built to a host's byte budget), but that is an argument about CODE,
  // not about which buttons a viewer gets.
  //
  // ON AN IPHONE TOO, through lib/immersive.js. This used to be offered only
  // where the Fullscreen API answered, and iOS Safari has that API for <video>
  // and nothing else, so the phone where a drawing is smallest had no way to
  // make it bigger (owner, from a shared link: "why is there no full screen
  // available on link player?"). The Gallery and the Library had the same gap
  // and took the same fix: the real API where there is one, and where there is
  // not, or it refuses, a CSS state that pins the wrapper over the screen. The
  // button can always work now, so it is always offered.
  // ONE WAY OUT, SHARED: both controls leave through the module's close, so
  // they cannot drift. What this block costs the player is argued at the byte
  // ratchet in verify_player_isolation.py, where the number lives.
  // canvasWrap, not a second handle on it: `.canvas-wrap` IS the canvas's parent.
  // AND ONLY IF THERE IS A WAY OUT. The EDITOR includes this same partial and
  // runs this player for the `#skribl=` fallback, but #playerFullExit lives in
  // skribl_player.html -- so there, full screen would render a subtree with no
  // exit in it. verify_player_isolation drives that page.
  const _fsExit = document.getElementById('playerFullExit');
  if (pFull && _fsExit && window.SkriblImmersive) {
    pFull.hidden = false;
    // THE TRANSPORT TRAVELS WITH THE DRAWING. Only the top-layer subtree
    // renders in full screen, so a transport left in .player-shell is a
    // transport that is not on screen: a screenshot showed a full-screen
    // drawing with a close button and nothing else on it. The row is moved in
    // and moved back, rather than duplicated, so there is one of every control
    // and every handler bound to it stays bound.
    //
    // RESTORED TO A REMEMBERED ANCHOR, not appended: .player-shell is meta,
    // bar, call-to-action, brand, and appending would put the transport under
    // the brand line on the way out. #playerBar's next sibling on the way in
    // is where it goes back.
    const _bar = document.getElementById('playerBar');
    let _barHome = null;
    // THE CONTROLS STEP BACK WHILE IT PLAYS (lib/chromefade.js, the owner's
    // picks for every full screen): after a quiet spell the band and the x
    // fade and the drawing has the whole screen; a move, a key or a tap brings
    // them back, a finger's first tap on a faded screen only that. Up while it
    // is paused part-way, or not started, or while the speed menu is open.
    // Finished -- stopped with the bar at its end -- they come up as it ends
    // and step back again, so the finished drawing is seen whole (the owner,
    // after the full-screen A/B). The in-post player's rule (lib/fullbar.js).
    _fade = window.SkriblChromeFade && SkriblChromeFade.attach(canvasWrap, { tapWakes: true,
      awake: () => !(running || queued) && barAt < 1 || !!(_bar && _bar.querySelector('[aria-expanded="true"]')) });
    // THE BAND TAKES ITS COLOURS FROM THE DRAWING (lib/smartfade.js, the
    // owner's "A, smart fade and yes to all" for every full screen): a fade
    // on the drawing only, in its own colours, and each control and word
    // light or dark by what is under it. Over a photo, which this canvas
    // does not hold, the band keeps its scrim.
    _smart = _bar && window.SkriblSmartFade ? SkriblSmartFade.full(_bar, {
      canvas: () => canvas,
      photo: () => !!(photoBgImg && photoBgImg.src && photoBgImg.style.display !== 'none'),
      glass: '.player-btn:not(.primary), .rl-speed',
      words: '.player-time > span, .rl-drawn, .rl-m, .rl-skip',
      also: [_fsExit]   // the x in the top corner wears the bar's glass (No dinge, the last four)
    }) : null;
    // `on` from the module, which answers for both ways in: our wrapper as
    // the fullscreen element, or its pinned CSS state.
    const _syncFull = on => {
      fsFull = on;
      pFull.setAttribute('aria-pressed', '' + on);
      pFull.setAttribute('aria-label', on ? 'Leave full screen' : 'Full screen');
      if (_bar) {
        if (on) {
          if (!_barHome) _barHome = _bar.nextSibling;
          canvasWrap.appendChild(_bar);
        } else {
          const shell = document.getElementById('playerShell');
          if (shell) shell.insertBefore(_bar, _barHome);
        }
      }
      if (_fade) _fade[on ? 'start' : 'stop']();
      layoutPlayerCanvas();      // the box just changed shape
      if (_smart) _smart[on ? 'start' : 'stop']();
    };
    const _full = SkriblImmersive.attach(canvasWrap, { onChange: _syncFull });
    pFull.addEventListener('click', _full.toggle);
    // The exit control inside the fullscreened subtree — see the note beside
    // it in skribl_player.html. The SAME way out as the button above.
    _fsExit.addEventListener('click', _full.close);
  }

  // Lit as the loop is, from the start (the artist's On a loop) and at each tap.
  const syncLoop = () => { pLoop.classList.toggle('active', loop); pLoop.setAttribute('aria-pressed', loop); };
  if (pLoop) { syncLoop(); pLoop.addEventListener('click', () => { loop = !loop; syncLoop(); }); }
  // Mute toggle — gate on the wrapper's hasAudio flag, NOT on audioEl, because
  // audioEl is created async by loadSkribl() and is still null here. audioStart()
  // applies the muted state whenever playback actually begins.
  if (pMute) {
    // A gift's tune is sound too: its drawing has the switch, music or none.
    if (post.hasAudio || giftTune) {
      pMute.hidden = false;
      pMute.addEventListener('click', () => {
        muted = !muted;
        if (paGain) SkriblAudioLoop.glide(audioCtx, paGain.gain, muted ? 0 : 1);   // over 5ms, no click
        if (gift) gift.mute(muted);
        // Muting is an edge that stops wanting sound, and unmuting mid-play is
        // a gesture that asks for it — both belong to the session.
        syncAudioSession();
        pMute.innerHTML = muted ? ICON_MUTED_P : ICON_SOUND_P;
        pMute.setAttribute('aria-label', muted ? 'Unmute' : 'Mute');
        pMute.setAttribute('aria-pressed', muted ? 'true' : 'false');
      });
    } else {
      pMute.hidden = true;
    }
  }
  // THE SCRUBBER (lib/replayline.js scrub(), the owner's pick S3): the
  // drawing's shape in the bar, the artist's clock in a bubble while
  // dragging, fine scrub by sliding up off it, and a sideways drag on the
  // drawing itself. Playback holds while dragging and carries on after if it
  // was playing and is not at the very end.
  strip = pTrack && SkriblReplayLine.scrub(pTrack, {
    points: () => isFlip ? [] : timeline, total: () => totalMs, map: () => _map,
    sittings: () => isFlip ? null : sittingFracs,
    frac: () => isFlip ? barAt : totalMs ? Math.min(1, elapsedBase / totalMs) : 0,   // a Flip's clock goes on through its rounds
    seek: seekTo,
    // A Play waiting on a race counts as playing; and the end is asked of
    // where the drag left the clock, which a race has not reached yet.
    start: () => { wasRunning = running || queued; pause(); },
    end: () => { if (wasRunning && (isFlip ? idx < timeline.length : elapsedBase < totalMs)) play(); },
  });
  if (strip) strip.drag(canvas, () => true);
  // TAP TO PAUSE, as on the Pad (lib/tappause.js; the owner's pick 6): once
  // the drawing has started, a tap on it pauses and the next carries on, with
  // the glass play mark standing in the middle while it is paused. play(),
  // restart() and the end clear the mark, so nothing else can leave it behind.
  if (window.SkriblTapPause) SkriblTapPause.attach({ surface: canvas, host: canvasWrap,
    playing: () => running || elapsedBase > 0, paused: () => !running && !queued,
    pause: () => { pause(); document.body.classList.add('playback-paused'); }, resume: play });

  /* SPEED, IN THE LINE THAT SAYS WHAT YOU ARE WATCHING (lib/replayline.js;
     the owner's pick B from the mocks). A viewer STARTS where the author
     chose (`playSpeed`, Auto when posted after it existed: as drawn under a
     minute of drawing, Fit over it), and can change it from the line.

     CHANGING SPEED MID-PLAY RE-ANCHORS THE CLOCK. `elapsedBase` is scaled
     time already banked and `segStart` is a wall-clock instant, so a new rate
     must bank the old segment at the OLD rate before it applies -- otherwise
     the whole segment so far is retroactively re-timed and the drawing jumps.
     The audio is restarted at the position the drawing is actually at, which
     is also what picks up the new playbackRate. */
  const _drawn = isFlip ? 0 : SkriblReplayLine.drawnMs(strokes);
  setReplayRate(isFlip ? 1 : SkriblReplayLine.fromPost(authorSpeed, _drawn, timeline.thru), totalMs);
  SkriblReplayLine.attach(document.getElementById('playerLine'), {
    choice: () => replayChoice, playMs: () => totalMs, drawnMs: () => _drawn, madeMs: () => madeOverMs, fit: !isFlip, inTime: () => !!timeline.follows,
    song: () => !!post.hasAudio, songPick: () => songPick,
    pickSong: (p) => { songPick = p; if (running) paStartAtElapsed(elapsedBase + segElapsed()); },
    pick: (c) => {
      const at = running ? elapsedBase + segElapsed() : elapsedBase;
      setReplayRate(c, totalMs);
      // While the paper comes off (at < 0) its lead is real time: left be.
      if (running && at >= 0) {
        elapsedBase = at;
        segStart = performance.now();
        paStartAtElapsed(at);
      }
    },
  });

  // MORE: a disclosure. Open puts focus on its first row; Escape, a tap
  // anywhere else, Share, Copy link or following Gallery closes it, and
  // Escape hands focus back to the button that opened it. (Speed left it for
  // the line under the track, where the speed is said.)
  const pMore = document.getElementById('playerMoreBtn');
  const pMenu = document.getElementById('playerMenu');
  // Kept 8px inside the window (styles.css --menu-shift): at 150% the ⋯
  // wraps to mid-screen and the card ran off the left (owner, L3).
  const placeMenu = () => {
    pMenu.style.removeProperty('--menu-shift');
    const r = pMenu.getBoundingClientRect();
    const s = Math.min(0, r.left - 8) || Math.max(0, r.right + 8 - innerWidth);
    if (s) pMenu.style.setProperty('--menu-shift', s + 'px');
  };
  const setMenu = (open, refocus) => {
    pMenu.hidden = !open;
    pMore.setAttribute('aria-expanded', '' + open);
    if (open) { placeMenu(); pMenu.querySelector('.menu-item').focus(); }
    else if (refocus) pMore.focus();
  };
  if (pMore && pMenu) {
    window.addEventListener('resize', () => { if (!pMenu.hidden) placeMenu(); });
    pMore.addEventListener('click', () => setMenu(pMenu.hidden));
    document.addEventListener('pointerdown', e => {
      if (!pMenu.hidden && !pMore.parentNode.contains(e.target)) setMenu(false);
    });
    pMenu.addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false, true); });
  }

  async function copyLink() {
    if (pMenu) setMenu(false, true);
    try {
      await navigator.clipboard.writeText(location.href);
      showToast('Link copied', null);
    } catch (e) {
      showToast('Couldn\u2019t copy — long-press the address bar', null);
    }
  }
  if (pCopy) pCopy.addEventListener('click', copyLink);
  // SHARE opens the device's own sheet (Messages, AirDrop...). A browser with
  // none -- Firefox on a desktop -- copies the link instead and says so, so
  // the row is never a dead control. Cancelling the sheet is not an error.
  const pShare = document.getElementById('playerShareBtn');
  if (pShare) pShare.addEventListener('click', () => {
    if (!navigator.share) return copyLink();
    setMenu(false, true);
    navigator.share({ title: document.title, url: location.href }).catch(() => {});
  });

  setPlayIcon();
  setProgress(0);
  // The drawing can play: the transport the page laid out (playerPre) comes up.
  if (document.body.classList.replace('player-pending', 'player-ready')) {
    setTimeout(() => document.body.classList.remove('player-ready'), 400);
  }
})();

// ---------- Image / Music on-off toggles ----------
function syncLayerToggle(el, on) {
  if (!el) return;
  el.classList.toggle('on', on);
  el.setAttribute('aria-checked', String(on));
}
function resetPhotoToggle() { photoEnabled = true; syncLayerToggle(document.getElementById('photoToggle'), true); }
function resetMusicToggle() { musicEnabled = true; syncLayerToggle(document.getElementById('musicToggle'), true); }
(function initLayerToggles() {
  const pt = document.getElementById('photoToggle');
  if (pt) pt.addEventListener('click', (e) => {
    e.stopPropagation();
    photoEnabled = !photoEnabled;
    syncLayerToggle(pt, photoEnabled);
    if (photoBgImg) photoBgImg.style.display = (photoEnabled && photoBgImg.src) ? 'block' : 'none';
    if (typeof updateRepositionUI === 'function') updateRepositionUI();
  });
  // The music switch is the music drawer's (lib/musicdrawer.js), as on Flip.
})();


// ===========================================================================
// Canvas magnify (editor only) — zoom + pan of the display, never the drawing.
//
// Mechanic: only #zoomLayer is CSS-transformed (translate + scale). The
// drawing's backing store and every stroke coordinate stay in the fixed
// authored space, so getPos()/eraser-cursor/eyedropper/replay/serialize are all
// untouched — they read canvas.getBoundingClientRect(), which already reflects
// the transform, so they self-correct. .canvas-wrap (overflow:hidden) is the
// fixed viewport clip. Controls (#zoomHud) are a SIBLING of the layer, so they
// stay put while the content magnifies.
//
// The whole module is guarded on #zoomLayer, which the player template does not
// have, so ZoomView stays null there and nothing below runs.
// ===========================================================================

// --- pinch gesture (called from startDraw when a 2nd finger lands) ----------
// Undo the nascent 1-finger stroke the first finger began just before the
// second landed — restore the pre-stroke snapshot startDraw pushed, and if that
// stroke had auto-armed a fresh recording, unwind it too. So a pinch never
// leaves a stray dot or a phantom take.
function abortStrokeForPinch() {
  if (window.SkriblInkPool) window.SkriblInkPool.end();   // a pool stops with its stroke
  const wasAutoArmed = _autoArmedThisStroke;
  if (drawing) {
    const snap = undoStack.pop();
    if (snap) {
      restoreHistoryState(snap);
      strokes = snap.strokes.slice();
      strokeGroups = snap.strokeGroups.slice();
      hasContent = snap.hasContent;
    }
    drawing = false;
    _slActive = false; _wetTooth = false;
    currentStroke = [];
    document.body.classList.remove('stroking');
    if (undoStack.length === 0) undoBtn.disabled = true;
    updateClearVisibility();
    updateEmptyHint();
  }
  // Roll back an auto-armed recording that captured nothing (blank-canvas
  // pinch), as a take undone to nothing is (unwindEmptyTake, editor_draw.js).
  if (wasAutoArmed && recording && strokes.length === 0) unwindEmptyTake();
  _autoArmedThisStroke = false;
}

// beginPinch / the pinch's move and end live in lib/canvaszoom.js since v315,
// with the zoom they drive (one gesture for both editors). What stays here is
// Pad's own half, above: abortStrokeForPinch, passed in as the pinch's onStart.

// --- zoom controller + pill -------------------------------------------------
// The magnifier -- zoom, pan, HUD, grip, wheel and Space-drag -- lives in
// lib/canvaszoom.js since v315 (SK312-003), ONE implementation for both
// editors; this was Pad's copy and is now the lib's base. The player does not
// load the lib, so ZoomView stays null there and every pinch path no-ops.
(function initCanvasZoom() {
  if (document.body.classList.contains('player-mode')) return;
  if (!window.SkriblCanvasZoom) return;
  ZoomView = window.SkriblCanvasZoom.create({
    wrap: canvasWrap, panToast: true,
    pinch: {
      surface: canvas,
      // Image reposition owns its own gestures; leave it alone.
      canStart: function () { return !(typeof repositioning !== 'undefined' && repositioning); },
      onStart: abortStrokeForPinch,
      set: function (on) { pinching = on; }
    }
  });
})();

/* ---- canvas size (Pad) ----------------------------------------------------
   Flip has had this since v110; Pad had nothing, so a drawing's shape was
   whatever the viewport gave it. Same table, same ids, same markup as Flip's
   row — see lib/canvassizes.js.

   THE DIFFERENCE FROM FLIP, and the reason this is not a copy of Flip's
   handler: Pad records STROKE TIMING, and a take is a continuous performance.
   Flip can resize freely because its pages are independent and coordinates are
   simply kept. Here, resizing mid-take would change the space a replay is
   drawn into halfway through the recording it is replaying.

   So the rule is: free while the canvas is empty, refused once there is
   content. Refused, not silently ignored — the note says why, and "clear all"
   or a reload is the way out. Destroying a recording to change a canvas would
   be a far worse trade than declining. */
(function () {
  const seg = document.getElementById('canvasSeg');
  const note = document.getElementById('canvasSegNote');
  const table = window.SkriblCanvasSizes;
  if (!seg || !table) return;

  // Labels come from the table so a preset cannot be renamed there and left
  // stale in the markup — the exact drift that made '9:16' mean 2:3.
  [...seg.querySelectorAll('button')].forEach(b => {
    const preset = table.byId(b.dataset.size);
    if (preset) b.textContent = preset.label;
    else b.remove();
  });

  // The menu ships `hidden`, so at init the buttons have no width and a
  // one-shot position left the pill at opacity 0 — the canvas row showed no
  // selection until you tapped one. lib/segslider.js watches every seg for
  // gaining layout and for its selection moving, so nothing here places it.

  function locked() {
    return hasContent || recording || finishedRecording;
  }

  function sync() {
    const id = table.idFor(authoredW, authoredH);
    [...seg.querySelectorAll('button')].forEach(b => {
      b.classList.toggle('on', b.dataset.size === id);
      // Kept enabled deliberately: a disabled control is low-contrast and shows
      // no explanation on touch. Tapping one says why instead.
      b.setAttribute('aria-pressed', String(b.dataset.size === id));
    });
    if (note) {
      const size = Math.round(authoredW) + ' \u00d7 ' + Math.round(authoredH);
      if (id === 'custom') {
        // Drawings made before Pad had presets are a custom size. Say so rather
        // than show no selection and let it look broken.
        note.textContent = size + ' \u00b7 custom size';
      } else if (locked()) {
        note.textContent = size + ' \u00b7 locked once you start drawing';
      } else {
        note.textContent = size;
      }
    }
  }

  seg.addEventListener('click', e => {
    const b = e.target.closest('button');
    if (!b) return;
    const preset = table.byId(b.dataset.size);
    if (!preset) return;
    if (locked()) {
      if (typeof showToast === 'function') {
        showToast('Canvas is locked once you have drawn — start a New ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl') + ' to change it');
      }
      sync();
      return;
    }
    // establishEditorCanvas + layoutEditorCanvas is the whole sequence — it is
    // exactly what loadSkribl does. No redraw is needed precisely BECAUSE the
    // lock above guarantees the canvas is empty; if that rule is ever relaxed,
    // a repaint has to be added here or strokes will vanish on resize.
    establishEditorCanvas(preset.w, preset.h);
    layoutEditorCanvas();
    sync();
    if (typeof scheduleAutosave === 'function') scheduleAutosave();
  });

  window.syncCanvasSeg = sync;
  sync();
})();

/* Your Skribls is the profile page since v304 (/library, lib/postedui.js
   renders there). The menu row is a link; nothing to wire here. The
   post-time record (lib/posted.js) and the recovery-key panel
   (lib/recoverykey.js) stay in this editor. */
window._skriblPostedUI = null;

// Report sheet — shared via lib/report.js so the two editors collect the same
// context. Null-safe: without the lib the menu item simply does nothing.
if (window.SkriblReport) window.SkriblReport.init();

// Tips toggle — the SAME stored setting as Flip's, surfaced here too.
(function(){
  const seg = document.getElementById('hintSeg');
  if (!seg || !window.SkriblHints) return;
  function sync() {
    const on = window.SkriblHints.isEnabled();
    seg.querySelectorAll('button').forEach(b =>
      b.classList.toggle('on', (b.dataset.hints === 'on') === on));
  }
  seg.addEventListener('click', e => {
    const b = e.target.closest('button');
    if (!b) return;
    // Turning them back ON also forgets what has been seen, or the switch
    // does nothing for anyone who already dismissed every hint.
    if (b.dataset.hints === 'on') window.SkriblHints.reset();
    else window.SkriblHints.setEnabled(false);
    sync();
  });
  window._skriblSyncHintToggle = sync;
  sync();
})();

// Theme switch — the SAME stored setting as Flip's. lib/theme.js owns the key
// and the <html> attribute; this is only the control that drives it.
(function(){
  const seg = document.getElementById('themeSeg');
  if (!seg || !window.SkriblTheme) return;
  function sync() {
    const mode = window.SkriblTheme.mode();   // the CHOICE (system|dark|light), not the effective mode
    seg.querySelectorAll('button').forEach(b =>
      b.classList.toggle('on', b.dataset.theme === mode));
  }
  seg.addEventListener('click', e => {
    const b = e.target.closest('button');
    if (!b || !b.dataset.theme) return;
    window.SkriblTheme.set(b.dataset.theme);
  });
  // Driven by the lib rather than by the click, so a change made in another
  // tab moves this switch too — the setting is per browser, not per page.
  window.SkriblTheme.onChange(sync);
  window._skriblSyncThemeToggle = sync;
  sync();
})();

// Styled tooltips. Native `title` cannot be rounded; this swaps them out.
if (window.SkriblTooltip) window.SkriblTooltip.init();

/* ===================================================================
   v215 — media dot, paint target, inspector, seg pills, Flip guard
   =================================================================== */


// The paint-target seg and the drawer's seg pills are wired by lib/painttarget.js
// (editors only; the player has no drawer).

// Media drawer rows route to the existing photo/music drawers. A router, so
// nothing about their internals changes.

// The Pad leave guard (Flip navigation) moved to editor_draft.js with the
// rest of the draft-durability machinery — it is now keyed to whether the
// current revision is durable, not to whether media is attached.


/* Dismiss the shape picker on a tap outside it. Closing on a PICK is decided
   in the pick handler (editor_shapes.js) rather than here, because the decision
   now depends on whether the chosen kind has a knob to offer -- which is the
   picker's business, not the dismisser's. */
(function shapePopDismiss() {
  const pop = document.getElementById('shapePop');
  if (!pop) return;
  document.addEventListener('click', (e) => {
    if (pop.hidden) return;
    if (e.target.closest('#shapePop') || e.target.closest('#shapeToolBtn')) return;
    pop.hidden = true;
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && !pop.hidden) { pop.hidden = true; }
  });
  // The grip that closes it, and the live shape under the knobs. Shared with
  // Flip (lib/shapecard.js).
  if (window.SkriblShapeCard) window.SkriblShapeCard.attach(pop);
})();

/* ---------- boot marker: the last statement in this file --------------------
   Its only job is to prove that this file reached its end. flip.js and app.js
   are classic scripts of several thousand lines, and a throw ANYWHERE at top
   level silently abandons every line after it — the page keeps rendering, the
   markup is all there, and some arbitrary suffix of the behaviour is simply
   missing. That failure mode cost four separate debugging rounds in one
   session, every one of them a `let` declared below a function that setTool()
   reaches during init, and every one of them presenting as several unrelated
   features breaking at once.

   verify_boot.py asserts this flag. It is the cheapest possible check for the
   most expensive possible bug, and unlike a page-error listener it also catches
   the case where something swallowed the throw. Keep it last. */
window.__skriblBoot = Object.assign(window.__skriblBoot || {}, { pad: true });
