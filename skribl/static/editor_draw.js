// Editor-only: the whole stroke CAPTURE path.
//
// startDraw / continueDraw / snapStrokeToFinal / commitActiveStroke /
// commitStrokeWithMirrors / endDraw, and the canvas + window listeners that
// drive them. The fourth carve, after editor_music.js, editor_photo.js and
// editor_shapes.js — and the first one done BEFORE the feature that needed the
// room rather than after it. The shape tool proved the other order costs a
// ratchet raise and a second pass.
//
// WHY THIS BELONGS OUT OF app.js. The player loads app.js and replays a
// finished drawing; it never captures one. Every line here ran only in the
// editor and the player carried all of it, which is where roughly 5 KB of the
// v213 ratchet raises came from.
//
// WHAT STAYS BEHIND, and this is the line that matters: drawLine(), drawDot(),
// getPos(), _eraserSize() and _brushWidth() are all still in app.js, because
// replayTimelineToCanvas hands drawLine/drawDot to the PLAYER as its painters.
//
// THAT REASON COVERS drawLine AND drawDot, AND NEVER COVERED pressureSize,
// which this sentence grouped with them from v213: it had no caller in app.js
// at all and was unreachable from the player's entry point, its only call
// sites the two below. So it is HERE now, with its floor and its harness seam
// (`window.__skriblPressureSize`), unchanged: the eighth carve, Wrap step 3,
// which the link page's opening (lib/wrapopen.js's loader and lead in app.js)
// needed the room for. verify_player_isolation's EDITOR_GLOBALS had named this
// file as its home.
//
// Only the code that turns a gesture into points moved. The
// rule from editor_music.js applies — a binding declared here does not exist
// on the player at all — so the LISTENERS moved with the functions: a
// `canvas.addEventListener('mousedown', startDraw)` left behind in app.js
// would throw a ReferenceError on every player load and take the rest of the
// file down with it.
//
// commitActiveStroke() is reached from app.js's record-stop path, so it is
// published on window and that ONE call site is guarded. Unreachable-today is
// not the same as safe.
//
// LOAD ORDER: classic script reading globals app.js declares (canvas, ctx,
// tool, size, color, strokes, strokeGroups, currentStroke, recording, drawing,
// drawLine, drawDot, getPos). After app.js, and out of skribl_player.html.


/* ---- stylus pressure ------------------------------------------------------
   Pressure scales the existing per-point `size` rather than adding a field, so
   the player, the replay path, every exporter and every already-released
   client honour it without changing, and an old payload stays a valid new one.

   PAD DRAWS ON POINTER EVENTS SINCE v315, as Flip does (SK312-002; the
   bindings are at the end of this file). A stylus is `pointerType
   'pen'` and its `e.pressure` is read here; a finger is `'touch'` and a mouse
   `'mouse'`, and neither is read -- force is also reported for FINGERS on
   force-capable screens, so an ungated read would make ordinary touch drawing
   vary in width, a change to how every existing user's lines look. The
   `Touch.force`/`touchType === 'stylus'` branch below is what Pad read while
   it was on touch events (the first draft here checked pointerType on a
   TouchEvent and silently never fired); it is kept for a caller that still
   passes one. An Android stylus, which touch events never identified, now
   gets pressure too.

   PRESSURE_MIN keeps the lightest touch visible instead of vanishing. Erasing
   is exempt — a variable-width eraser leaves streaks you cannot see. */
const PRESSURE_MIN = 0.35;

function pressureSize(e, base, erase) {
  if (erase || !e) return base;
  let raw = 0;
  if (e.pointerType === 'pen' && typeof e.pressure === 'number') {
    raw = e.pressure;                       // Pointer Events: how Pad draws since v315
  } else if (e.targetTouches || e.touches) {
    // targetTouches first, for the reason given at the pinch guard in
    // editor_draw.js: `touches` counts contacts that never touched the canvas,
    // so a palm resting on an iPad made `length === 1` false and quietly
    // dropped Apple Pencil pressure back to constant width. The length check
    // stays — with two fingers ON the canvas this is a pinch, not a stroke.
    const list = (e.targetTouches && e.targetTouches.length) ? e.targetTouches : e.touches;
    if (list && list.length === 1) {
      const t = list[0];
      if (t && t.touchType === 'stylus' && typeof t.force === 'number') raw = t.force;
    }
  }
  // A stylus commonly reports 0 on the first event of a stroke. Treat that as
  // "no reading yet" rather than as a feather touch, or every line would start
  // at minimum width.
  // Curve, floor and on/off live in lib/pressure.js (shared with Flip). Reading
  // `raw` stays here: both editors are on Pointer Events since v315, but Pad
  // gates on pointerType 'pen' and keeps the Touch.force branch above, so the
  // two extractions are not the same code. Fall back to the shipped curve if
  // the lib is absent.
  return (typeof SkriblPressure !== 'undefined' && SkriblPressure)
    ? SkriblPressure.sizeFrom(base, raw)
    : (raw > 0 ? base * (PRESSURE_MIN + (1 - PRESSURE_MIN) * Math.min(1, raw)) : base);
}
// Exposed for the harness: the stylus path cannot be synthesised in Chromium
// (touchType is an iOS extension with no constructor support), so the mapping
// is asserted directly. This is a measurement seam, not an API.
window.__skriblPressureSize = pressureSize;

/* ---- a see-through stroke under the pen ---------------------------------
   Begin a wet/dry stroke: snapshot the canvas as "dry", clear "wet", stamp the
   first dot opaque. Its layers, presentWet() and the replay's own compositor
   stay in app.js; this one is reached only from startDraw below, so it came
   here in Wrap's ninth carve (Wrap step 3, Before Play: the link page's paper
   that draws itself needed the room in app.js), as pressureSize did in the
   eighth. It writes app.js's _wetAlpha, as startDraw writes _slActive. */
// THE PEN THAT DRAWS THIS LINE ('ink', 'pencil' or none: lib/brushes.js
// PENS), noted on its first point; its paper's pens, app.js penOn. A
// see-through Ink line is on the wet layer, so its feather, which lies under
// it, goes on the dry one.
let _strokePen = '';
function _penDry(color, s, x1, y1, x2, y2) {
  if (_strokePen !== 'ink' || !_dryCtx) return;
  const r = canvasRatio();
  _dryCtx.save(); _dryCtx.setTransform(r, 0, 0, r, 0, 0);
  penOn(_dryCtx, 'ink', color, s, x1, y1, x2, y2);
  _dryCtx.restore();
}
function beginWetStroke(x, y, drawColor, drawSize) {
  ensureStrokeLayers();
  _wetAlpha = parseStrokeAlpha(drawColor);
  _dryCtx.clearRect(0, 0, _dryCanvas.width, _dryCanvas.height);
  _dryCtx.drawImage(canvas, 0, 0);                       // 1:1 copy of current canvas
  const lg = getCanvasLogicalSize();
  _wetCtx.clearRect(0, 0, lg.width, lg.height);          // dpr-scaled → clears full layer
  drawDotOn(_wetCtx, x, y, solidStrokeColor(drawColor), drawSize);
  _penDry(drawColor, drawSize, x, y);
  presentWet();
}


/* ---- the artwork stage and the eyedropper's pick --------------------------
   Here since the tenth carve (FUTURE.md 6ay, M2 and M3): only the editors
   reach them (the eyedropper and its lens, Recolor's lens and run, the pick
   in startDraw below), so the player stopped paying for them, which paid for
   the paint's hook here (M2) and the Pencil's own layer (app.js
   strokeCompositor, M3). Moved unchanged. */
/* The artwork stage lives in lib/artwork.js — ONE implementation shared with
 * Flip. See that file for the rule and for what each surface was getting wrong.
 * Pad deliberately does NOT wrap it in a local paintArtwork(): flip.js already
 * defines that name, and verify_surfaces.py ratchets how many functions the two
 * files define in common. It caught exactly that on a release run. */
const artCv = document.createElement('canvas');

function padArtwork() {
  const dpr = canvasRatio();
  const showing = photoBgImg && photoBgImg.src && photoBgImg.complete
    && photoBgImg.naturalWidth && photoBgImg.style.display !== 'none';
  return window.SkriblArtwork.stage({
    canvas: artCv, w: canvas.width / dpr, h: canvas.height / dpr, dpr: dpr,
    bg: bgColor,
    photo: showing ? { img: photoBgImg, fit: photoFit, offX: photoOffsetX,
                       offY: photoOffsetY, zoom: photoZoom,
                       opacity: photoOpacityVal_, blur: photoBlur_ } : null,
    // THE PAINT (lib/watercolor.js): a canvas of its own under the ink, so
    // the canvas below never holds it; drawn here as the layer draws it, in
    // the drawing's own pixels, or a pick over a wash reads the paper.
    under: (water && window.SkriblWatercolor) ? c => {
      const lg = getCanvasLogicalSize();
      c.setTransform(artCv.width / lg.width, 0, 0, artCv.height / lg.height, 0, 0);
      water.draw(c);
    } : null,
    // Pad's canvas holds artwork only: the nib is a DOM element, and the wet
    // layer is a stroke in progress, which IS artwork.
    strokes: canvas
  });
}

function sampleColorAt(x, y) {
  try {
    const dpr = canvasRatio();
    const art = padArtwork();
    const d = art.getContext('2d').getImageData(Math.round(x * dpr), Math.round(y * dpr), 1, 1).data;
    // The stage is opaque, so this fallback should never fire now. Kept because
    // a zero-sized canvas before first layout would otherwise return black.
    let hex = d[3] < 10 ? bgColor
      : '#' + [d[0], d[1], d[2]].map(v => v.toString(16).padStart(2, '0')).join('');
    setPenColor(hex);
  } catch (err) {}
  stopPicking();
}

// ---- A take with nothing in it ------------------------------------------------
// A TAKE WITH NOTHING IN IT, OVER AN EMPTY CANVAS, ENDS AS IF IT NEVER BEGAN:
// a pinch's phantom first stroke (abortStrokeForPinch, app.js), and a take
// undone to nothing (the Undo button, editor_menu.js; the owner, Nov 6: "i can
// undo all the way (even words), but it doesn't get to the home screen"). That
// take ran on over the empty canvas, its clock counting and Done showing, and
// its saves kept the blank canvas it began on as if it were ink, so a reload
// brought back a Pad that thought it was drawn on: words and strokes were not
// recorded until Record was pressed. The Pad is as it opened now: no take, the
// clock at rest, the empty canvas's hint, and no Record button. Here, not in
// app.js: the player never records.
function unwindEmptyTake() {
  clearInterval(recTimerInterval);
  recording = false;
  recorded = false;
  finishedRecording = false;
  startTime = null;
  // (A base there was, a drawing's from before it was kept only with something
  // on it, is on the canvas still: the next take takes its own picture of it.)
  unrecordedInk = !!preRecordSnapshot;
  preRecordSnapshot = null;
  recordBtn.innerHTML = ICON_RECORD + LABEL_RECORD;
  recordBtn.classList.remove('active');
  recordBtn.title = 'Start recording';
  _recordBtnHome();
  canvasWrap.classList.remove('recording');
  document.body.classList.remove('recording');
  recIndicator.hidden = true;
  document.querySelector('.header').classList.remove('compact');
  updateCanvasLockCue();
  updateClearVisibility();
  syncRecordBtn();
}


// ---- Select tool ------------------------------------------------------------
// Two phases in one tool. With nothing selected, a drag draws a marquee and
// picks the stroke groups it touches. With a selection live, a drag MOVES it.
// Escape clears. Done/undo go through the ordinary history stack rather than an
// inverse-offset of their own: makeHistoryState() is pushed before the first
// move commits, so Ctrl+Z restores the pre-move coordinates with machinery that
// already existed and is already pinned.
//
// The preview uses the same canvas-copy trick as the shape tool, for the same
// reason: this canvas paints incrementally and there is nothing to repaint from.
let selGroups = [], selOrigin = null, selBase = null;
let selMarqueeFrom = null, selMoveFrom = null, selDx = 0, selDy = 0, selPushed = false;

function selCaptureBase() {
  const sz = getCanvasLogicalSize();
  const c = document.createElement('canvas');
  c.width = sz.width; c.height = sz.height;
  c.getContext('2d').drawImage(canvas, 0, 0, sz.width, sz.height);
  selBase = c;
}

function selRestoreBase() {
  if (!selBase) return;
  const sz = getCanvasLogicalSize();
  ctx.save();
  ctx.globalCompositeOperation = 'source-over';
  ctx.globalAlpha = 1;
  ctx.clearRect(0, 0, sz.width, sz.height);
  ctx.drawImage(selBase, 0, 0, sz.width, sz.height);
  ctx.restore();
}

function selOutline(r, dashed) {
  if (!r) return;
  ctx.save();
  ctx.globalCompositeOperation = 'source-over';
  ctx.setLineDash(dashed ? [6, 5] : []);
  ctx.strokeStyle = 'rgba(124,92,255,0.95)';
  ctx.lineWidth = 1.5;
  ctx.strokeRect(r.x, r.y, r.w, r.h);
  ctx.restore();
}

// Repaint the whole drawing from `strokes`, then outline the selection. Needed
// because moving points invalidates the cached bitmap the preview draws over —
// the copy still shows the artwork where it USED to be.
function selRepaint() {
  clearAndRestore(() => {
    // THROUGH THE COMPOSITOR, not the raw painters. This was the one repaint in
    // the editor still passing drawDot/drawLine straight to the replay loop, so
    // every see-through stroke was re-painted segment by segment and its own
    // overlaps stacked back into beads — the exact thing stroke layers exists to
    // prevent, undone by a repaint. Live drawing looked right because it takes
    // the wet path; the beads appeared the moment anything called this.
    //
    // And setTool() calls SkriblSelectTool.clear() on EVERY tool change, so
    // simply picking the eraser re-beaded the whole canvas without erasing
    // anything. Preview, playback and all three export paths already route
    // through makeStrokeCompositor; this is the one that did not.
    const tl = buildPlaybackTimeline();
    const comp = strokeCompositor(ctx, canvas);
    if (comp) {
      replayTimelineToCanvas(tl, 0, Infinity, comp.dotFn, comp.lineFn);
      comp.finish();
      comp.present();
    } else {
      replayTimelineToCanvas(tl, 0, Infinity, drawDot, drawLine);
    }
    selCaptureBase();
    const b = window.SkriblSelect && SkriblSelect.bounds(strokes, selOrigin);
    if (b) selOutline({ x: b.x - 6, y: b.y - 6, w: b.w + 12, h: b.h + 12 }, true);
  });
}

function selClear() {
  // Nothing selected means nothing to erase from the canvas, so a full repaint
  // is pure cost — and setTool() calls this on every tool change. Pad no longer
  // has a Select tool at all, so without this guard the common case was
  // repainting the entire drawing to remove a marquee that was never there.
  const had = selGroups.length > 0 || selOrigin;
  selGroups = []; selOrigin = null; selDx = selDy = 0; selPushed = false;
  if (had) selRepaint();
}

window.SkriblSelectTool = {
  hasSelection: () => selGroups.length > 0,
  clear: selClear,
  begin(pos) {
    selCaptureBase();
    const b = selOrigin && window.SkriblSelect && SkriblSelect.bounds(strokes, selOrigin);
    // Inside the current selection: start a move. Anywhere else: start a new
    // marquee, which also DISCARDS the old selection — the alternative is a
    // tool where a stray tap silently keeps a selection the user has visually
    // moved on from.
    if (b && pos.x >= b.x - 8 && pos.x <= b.x + b.w + 8 &&
             pos.y >= b.y - 8 && pos.y <= b.y + b.h + 8) {
      selMoveFrom = { x: pos.x, y: pos.y };
      selMarqueeFrom = null;
    } else {
      selMarqueeFrom = { x: pos.x, y: pos.y };
      selMoveFrom = null;
      selGroups = []; selOrigin = null; selDx = selDy = 0;
    }
  },
  drag(pos) {
    if (!window.SkriblSelect) return;
    if (selMarqueeFrom) {
      selRestoreBase();
      selOutline(SkriblSelect.rect(selMarqueeFrom, pos), true);
      return;
    }
    if (selMoveFrom && selOrigin) {
      // One history entry per selection, pushed on the FIRST move rather than
      // on every drag frame — otherwise a single reposition fills the 30-deep
      // undo stack and evicts everything the user actually wants back.
      if (!selPushed) {
        // The same three lines startDraw uses, so a moved selection undoes
        // through exactly the machinery a stroke does — no second history path.
        //
        // BUT the selected points must be REPLACED, not mutated. makeHistoryState
        // does `strokes.slice()`, which copies the ARRAY and not the point
        // objects — every stroke lives in the snapshot and in `strokes` at the
        // same address. Editing x/y in place therefore edited the undo state
        // too, and Ctrl+Z restored the moved position: a silent no-op that
        // looked like undo being broken rather than the move being wrong.
        //
        // Every other writer here APPENDS points, so nothing had ever mutated
        // an existing one and the aliasing had never mattered. Cloning just the
        // selected points before the snapshot keeps the fix local to the one
        // path that mutates.
        // ORDER IS LOAD-BEARING: snapshot FIRST, so the snapshot's array holds
        // the ORIGINAL point objects, and only then swap `strokes` over to
        // clones that the move is free to mutate. Cloning first and then
        // snapshotting captures the clones — the same aliasing, one step later,
        // and undo stays a no-op.
        undoStack.push(makeHistoryState());
        SkriblSelect.spans(strokeGroups, selGroups).forEach(([a, b]) => {
          for (let i = a; i < b && i < strokes.length; i++) {
            strokes[i] = Object.assign({}, strokes[i]);
          }
        });
        // Re-snapshot AFTER the clone: selOrigin holds indices, but applyOffset
        // writes through `strokes[i]`, so it must see the new objects.
        selOrigin = SkriblSelect.captureOrigin(
          strokes, SkriblSelect.spans(strokeGroups, selGroups));
        if (undoStack.length > 30) undoStack.shift();
        undoBtn.disabled = false;
        selPushed = true;
      }
      selDx = pos.x - selMoveFrom.x;
      selDy = pos.y - selMoveFrom.y;
      SkriblSelect.applyOffset(strokes, selOrigin, selDx, selDy);
      selRepaint();
    }
  },
  end(pos) {
    if (!window.SkriblSelect) return;
    if (selMarqueeFrom) {
      const r = SkriblSelect.rect(selMarqueeFrom, pos);
      selGroups = SkriblSelect.groupsIn(strokes, strokeGroups, r);
      selOrigin = selGroups.length
        ? SkriblSelect.captureOrigin(strokes, SkriblSelect.spans(strokeGroups, selGroups))
        : null;
      selMarqueeFrom = null;
      selRepaint();
      return;
    }
    if (selMoveFrom) {
      // Re-snapshot at the new position so a SECOND drag starts from where the
      // artwork now is. Without this the origin still describes the pre-move
      // coordinates and the next drag snaps the selection back before moving.
      selMoveFrom = null;
      selOrigin = selGroups.length
        ? SkriblSelect.captureOrigin(strokes, SkriblSelect.spans(strokeGroups, selGroups))
        : null;
      selDx = selDy = 0; selPushed = false;
    }
  },
};

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && selGroups.length) { selClear(); }
});

// ---- WATERCOLOR, AS YOU PAINT (lib/watercolor.js; the owner's "All yes", Dec 16) ----
// The Pad's own water: an engine the drawing's size on its paper, which is the
// water of the points it has laid (PW.laid, in the drawing's order) and of the
// line under the brush. A replay worked through the same points paints the
// same water (lib/watercolor.js track), because:
//   - its clock is the replay's (the sum of the forward gaps between points,
//     lib/replayline.js clockMap), running with the take's own while a take
//     records and has a point, and still between takes;
//   - each water point is written at the later of its own time and the
//     water's earliest (padWaterT), so it lands on the step it was laid on;
//   - a brush lifted after the water moved on ends its line with a point
//     where it lifted, so a replay rests it as long;
//   - a moment of the paper's (Wet paper, Dry paper, a tilt, Done) is a
//     one-point line of its own, and Done dries the water out;
//   - whatever else changes the lines (Undo, Redo, a mirror's copies, a pinch
//     unwinding a stroke, an edit, a new paper or size) is caught up through
//     the replay's own helper (padWaterCatchUp), from the water as it stood
//     before the first point that changed (kept for the newest few water
//     lines), else from the start.
const PW = { wc: null, key: '', laid: [], snaps: [], raf: 0, sumList: null, sumN: 0, sum: 0, sumT: null, busy: false, lapse: null, sign: null };
const PW_SNAPS = 6;
function padWaterKey() { const lg = getCanvasLogicalSize(); return Math.round(lg.width) + 'x' + Math.round(lg.height) + ':' + (bgGrain || ''); }
// The water's clock at the end of `strokes` (cached as the list grows).
function padWaterSum() {
  if (PW.sumList !== strokes || PW.sumN > strokes.length) { PW.sumList = strokes; PW.sumN = 0; PW.sum = 0; PW.sumT = null; }
  for (; PW.sumN < strokes.length; PW.sumN++) {
    const q = strokes[PW.sumN], t = typeof q.t === 'number' && isFinite(q.t) ? q.t : 0;
    if (PW.sumT != null && t > PW.sumT) PW.sum += t - PW.sumT;
    PW.sumT = t;
  }
  return PW.sum;
}
// Whether the take recording now has a point of its own (its clock runs).
function padTakeHasPoint() {
  const k = takes.length ? takes[takes.length - 1] : null;
  return currentStroke.length > 0 || (k ? strokes.length > k.from : strokes.length > 0);
}
// The water's clock at take time t: the lines', the line's under the brush,
// and the take's own since its last point.
function padWaterExt(t) {
  let sum = padWaterSum(), prev = PW.sumT;
  for (const q of currentStroke) { const u = +q.t || 0; if (prev != null && u > prev) sum += u - prev; prev = u; }
  if (t != null && recording && padTakeHasPoint() && prev != null && t > prev) sum += t - prev;
  return sum;
}
// A water point's take time: its own, or later, never before the water's
// earliest, so it lands on the step the water is at (here as in a replay).
function padWaterT(t) {
  if (!PW.wc || !padTakeHasPoint()) return t;
  // never before the take's last point: a point behind it would read, in a
  // replay, as the start of a new take
  const last = currentStroke.length ? currentStroke[currentStroke.length - 1] : strokes[strokes.length - 1];
  if (last && typeof last.t === 'number' && t < last.t) t = last.t;
  const ext = padWaterExt(t), early = PW.wc.earliest();
  return ext < early ? t + (early - ext) : t;
}
function padWaterReach(ms) { for (let i = 0; i < 1e5 && !PW.wc.to(ms); i++); }
// The water the drawing's lines make, made or caught up (until: a deadline,
// or none to finish now). True when it stands where the lines do.
function padWaterCatchUp(until) {
  if (!window.SkriblWatercolor) return true;
  const key = padWaterKey();
  if (!PW.wc || PW.key !== key) {
    if (!PW.wc && !SkriblWatercolor.has(strokes) && !currentStroke.length) return true;
    const lg = getCanvasLogicalSize();
    PW.wc = SkriblWatercolor.create(Math.round(lg.width), Math.round(lg.height), { paper: bgGrain || '', ground: bgColor });
    PW.key = key; PW.laid = []; PW.snaps = [];
  }
  PW.wc.ground(bgColor);
  const L = PW.laid;
  let same = 0;
  const n = Math.min(L.length, strokes.length);
  while (same < n && L[same] === strokes[same]) same++;
  if (same < L.length) {
    // Changed under the water: back to the newest state kept before it.
    let best = null;
    for (const sp of PW.snaps) if (sp.n <= same && sp.pre.length === sp.n && sp.pre.every((q, j) => strokes[j] === q)) if (!best || sp.n > best.n) best = sp;
    if (best) { PW.wc.restore(best.s); PW.laid = strokes.slice(0, best.n); }
    else { PW.wc.reset(); PW.laid = []; }
    PW.snaps = PW.snaps.filter(sp => !best || sp.n <= best.n || sp.pre.every((q, j) => strokes[j] === q));
  } else if (L.length < strokes.length) {
    // Points added after the water's: a redo puts back a line the water has
    // since moved past, so it goes back to the state kept before that line.
    const tr = SkriblWatercolor.track(strokes, { wc: PW.wc, from: L.length });
    for (let k = L.length; k < strokes.length; k++) {
      if (!(tr.flags[k] & 3) || tr.time(k) >= PW.wc.ms()) continue;
      let best = null;
      for (const sp of PW.snaps) if (sp.n <= k && sp.n >= 0 && sp.pre.every((q, j) => strokes[j] === q)) if (!best || sp.n > best.n) best = sp;
      if (best) { PW.wc.restore(best.s); PW.laid = strokes.slice(0, best.n); }
      else { PW.wc.reset(); PW.laid = []; }
      break;
    }
  }
  if (PW.laid.length < strokes.length) {
    const from = PW.laid.length, tr = SkriblWatercolor.track(strokes, { wc: PW.wc, from });
    const done = tr.reach(strokes.length, until);
    PW.laid = strokes.slice(0, tr.at());
    if (!done) return false;
  }
  return true;
}
// The water before a line or a moment begins, kept for Undo (newest few).
function padWaterKeep() {
  PW.snaps.push({ n: PW.laid.length, pre: PW.laid.slice(), s: PW.wc.snapshot() });
  if (PW.snaps.length > PW_SNAPS) PW.snaps.shift();
}
// A water line begins (startDraw): its brush, its colour for a player that
// does not know watercolor, its time; laid on the water. False: no water here.
function padWaterBegin(point) {
  if (!window.SkriblWatercolor || !window.SkriblBrush || !recording) return false;
  padWaterCatchUp();
  if (!PW.wc) { const lg = getCanvasLogicalSize(); PW.wc = SkriblWatercolor.create(Math.round(lg.width), Math.round(lg.height), { paper: bgGrain || '', ground: bgColor }); PW.key = padWaterKey(); }
  padWaterSettleNow();
  padWaterKeep();
  const brush = SkriblBrush.water(), hex = brush.p.length ? SkriblWatercolor.hex(brush.p, 0.55) : '#dfe8f5';
  const r = parseInt(hex.slice(1, 3), 16), g = parseInt(hex.slice(3, 5), 16), b = parseInt(hex.slice(5, 7), 16);
  point.pen = 'water'; point.wc = brush; point.color = 'rgba(' + r + ', ' + g + ', ' + b + ', 0.55)';
  point.x = padWaterR(point.x); point.y = padWaterR(point.y); point.size = padWaterR(point.size);
  point.t = padWaterT(point.t);
  padWaterLay(0);
  water = PW.wc; layWater();
  padWaterKick();
  return true;
}
// currentStroke[i], a water line's, laid on the water at its time.
function padWaterLay(i) {
  const q = currentStroke[i], at = padWaterExt(null);
  padWaterReach(at);
  PW.wc.line(currentStroke, i, currentStroke[0].wc, at, 0);
  PW.laid.push(q);
}
// A water point added to the line under the brush (continueDraw, the snap
// to the final point): its time, its colour, laid.
// A WATER POINT IS KEPT AS IT IS WRITTEN (lib/pointwrite.js: x, y and size to
// 0.01), from the moment it is taken: the water here is then the water of the
// drawing as saved and posted, to the cell. (Ink stays at the pointer's full
// precision until it is written, for the edits that move it; nothing moves a
// water line.)
function padWaterR(v) { return Math.round(v * 100) / 100; }
function padWaterAdd(x, y, sz, t) {
  const q = { x: padWaterR(x), y: padWaterR(y), color: currentStroke[0].color, size: padWaterR(sz), t: 0, erase: false };
  currentStroke.push(q);
  q.t = padWaterT(t);
  padWaterLay(currentStroke.length - 1);
}
// The brush comes off: where the water has moved on since the last point, a
// point where it lifted (so a replay rests it as long), then the lift.
function padWaterLift() {
  if (!PW.wc || _strokePen !== 'water' || !currentStroke.length) return;
  const last = currentStroke[currentStroke.length - 1], t = recording ? Date.now() - startTime : 0;
  if (Math.max(padWaterExt(t), PW.wc.earliest()) > padWaterExt(null)) padWaterAdd(last.x, last.y, last.size, t);
  PW.wc.lift();
}
// A moment of the paper's (Wet paper, Dry paper, a tilt, Let it dry, Done): a
// one-point line of its own, its own step of Undo (Done's is the take's end),
// on the water at its time. `lapse`: Let it dry, a Done that leaves the take
// going and plays its drying as a time-lapse (lib/wetsign.js).
function padWaterMoment(what, deg, lapse) {
  if (!window.SkriblWatercolor || drawing || playing) return false;
  if (!recording) {
    if (finishedRecording || hasContent) return false;
    beginRecording(false);
  }
  padWaterCatchUp();
  if (!PW.wc) { const lg = getCanvasLogicalSize(); PW.wc = SkriblWatercolor.create(Math.round(lg.width), Math.round(lg.height), { paper: bgGrain || '', ground: bgColor }); PW.key = padWaterKey(); }
  padWaterSettleNow();
  if (what !== 'done' || lapse) {
    undoStack.push(makeHistoryState());
    if (undoStack.length > 30) undoStack.shift();
    redoStack = []; undoBtn.disabled = false; redoBtn.disabled = true;
  }
  padWaterKeep();
  const d = what === 'tilt' ? { do: 'tilt', a: Math.max(0, Math.min(60, Math.round(deg) || 0)) } : { do: what };
  const t = padWaterT(Date.now() - startTime);
  const q = { x: 0, y: 0, size: 0.01, t, color: 'rgba(0, 0, 0, 0)', start: true, pen: 'water', wc: d };
  const at = padWaterExt(t);
  strokes = strokes.concat([q]); strokeGroups.push(1);
  padWaterReach(at);
  if (what === 'wet') PW.wc.wet(); else if (what === 'dry') PW.wc.dry(); else if (what === 'tilt') PW.wc.tilt(d.a);
  PW.laid.push(q);
  // Done dries out a frame's few ms at a time; Let it dry as a time-lapse, so
  // long as its moment stands (an Undo calls it off: padWaterTick).
  if (what === 'done' && lapse && window.SkriblWetSign) PW.lapse = { q, k: PW.laid.length - 1, go: SkriblWetSign.lapse(PW.wc) };
  else if (what === 'done') PW.busy = true;
  hasContent = true;
  water = PW.wc; layWater();
  padWaterKick();
  if (typeof scheduleAutosave === 'function') scheduleAutosave();
  if (what === 'wet') { padWetSign(); if (PW.sign) PW.sign.tip(); }
  return true;
}
// A drying still under way (Done's, Let it dry's time-lapse) is finished at
// once before anything new is laid on the water: every replay dries it out
// before its next point, and the water here is the water a replay paints.
function padWaterSettleNow() {
  if (!PW.wc || !(PW.busy || PW.lapse)) return;
  for (let i = 0; i < 1e5 && !PW.wc.settle(); i++);
  PW.busy = false; PW.lapse = null;
}
// Done (app.js endRecordingTake, while the take still records): the take's
// end on the water, which then dries out.
function padWaterDone() { if (PW.wc && recording) padWaterMoment('done'); }
// The water, a frame at a time: caught up with the lines, run on the take's
// clock, a Done's drying, and painted. Stops when nothing moves.
function padWaterTick() {
  PW.raf = 0;
  if (!PW.wc && !(window.SkriblWatercolor && SkriblWatercolor.has(strokes))) { padWetSign(); return; }
  if (!PW.wc && (playing || drawing || !padWaterCatchUp(performance.now() + 6))) { PW.raf = requestAnimationFrame(padWaterTick); return; }
  const until = performance.now() + 6;
  let more = false;
  if (!playing && !drawing) more = !padWaterCatchUp(until);
  if (PW.lapse && PW.laid[PW.lapse.k] !== PW.lapse.q) PW.lapse = null;   // its moment undone
  if (PW.lapse) { if (!more && PW.lapse.go.run(until)) PW.lapse = null; else more = true; }
  else if (PW.busy) { if (PW.wc.settle(until)) PW.busy = false; else more = true; }
  else if (!more) PW.wc.to(padWaterExt(recording ? Date.now() - startTime : null), until);
  if (!playing) { if (water !== PW.wc) { water = PW.wc; layWater(); } else drawWater(); }
  padWetSign();
  if (more || drawing || PW.wc.busy() || (recording && padTakeHasPoint())) PW.raf = requestAnimationFrame(padWaterTick);
}
// THE PAINT IS STILL MOVING (lib/wetsign.js; the owner's "All yes", Dec 16):
// the drop beside the take's dot, breathing while the paint moves, an outline
// while the paper is damp, gone when it is dry, and Let it dry lit in the
// drawer's paper row while it is not. Only while a take records: the water
// stands still otherwise, and Let it dry is a moment of the take's.
PW.sign = window.SkriblWetSign ? SkriblWetSign.create({
  button: document.getElementById('wetDrop'), letDry: document.getElementById('wcLetDry'),
  panel: document.getElementById('drawPanel'), open: () => openDrawer('draw')
}) : null;
function padWetSign() {
  if (!PW.sign) return;
  PW.sign.update(!PW.wc || !recording || playing ? '' : PW.wc.moving() ? 'moving' : PW.wc.busy() ? 'damp' : '');
}
function padWaterKick() {
  if (PW.raf || !window.SkriblWatercolor) return;
  if (PW.wc || SkriblWatercolor.has(strokes)) PW.raf = requestAnimationFrame(padWaterTick);
}
// THE WATER IN A PICTURE OF THE DRAWING (editor_post.js buildPreviewCanvas:
// the post's card, a draft's, a re-wrap's), under the ink, at w x h: the
// drawing as it rests, its water dried out (the Pad's own, its state kept and
// put back), or as it stood at the wrap's moment (`upto` points, worked out
// afresh).
function padWaterPicture(octx, w, h, upto) {
  if (!window.SkriblWatercolor || !SkriblWatercolor.has(strokes)) return;
  const lg = getCanvasLogicalSize();
  octx.save();
  octx.setTransform(w / lg.width, 0, 0, h / lg.height, 0, 0);
  if (upto) {
    const tr = SkriblWatercolor.track(strokes, { w: Math.round(lg.width), h: Math.round(lg.height), paper: bgGrain || '', ground: bgColor });
    for (let g = 0; g < 1e5 && !tr.reach(upto); g++);   // whole: a call goes a few hundred steps at most
    tr.draw(octx);
  } else {
    padWaterCatchUp();
    if (PW.wc) {
      const kept = PW.wc.snapshot();
      for (let i = 0; i < 1e4 && !PW.wc.settle(); i++);
      PW.wc.draw(octx);
      PW.wc.restore(kept);
    }
  }
  octx.restore();
}
// The Pad's water, for app.js stopPlayback after a replay showed its own.
window._skriblPadWater = () => { padWaterKick(); return PW.wc; };
// Watercolor's buttons in the drawer (_skribl_draw_drawer.html, the Pad's).
(function () {
  const on = (id, fn) => { const b = document.getElementById(id); if (b) b.addEventListener('click', fn); };
  on('wcWet', () => padWaterMoment('wet'));
  on('wcDry', () => padWaterMoment('dry'));
  // LET IT DRY: while the take's paint is wet or damp (the drop says so).
  on('wcLetDry', () => { if (PW.wc && recording && PW.wc.busy()) padWaterMoment('done', 0, true); });
  on('wcWetness', (e) => {
    const b = e.currentTarget, v = b.getAttribute('aria-pressed') !== 'true';
    b.setAttribute('aria-pressed', String(v));
    if (PW.wc) { PW.wc.wetness(v); drawWater(); }
  });
  const tilt = document.getElementById('wcTilt'), tv = document.getElementById('wcTiltVal');
  if (tilt) {
    const say = () => { if (tv) tv.textContent = +tilt.value ? tilt.value + '°' : 'flat'; };
    tilt.addEventListener('input', () => { say(); tilt.style.setProperty('--slider-fill', (+tilt.value / 60 * 100) + '%'); });
    tilt.addEventListener('change', () => { padWaterMoment('tilt', +tilt.value); });
    say(); tilt.style.setProperty('--slider-fill', (+tilt.value / 60 * 100) + '%');
  }
})();

function startDraw(e) {
  // Playback surface, never a drawing one. Bound at load, before player-mode
  // is set, so the guard belongs here. See verify_player_isolation.py.
  if (document.body.classList.contains('player-mode')) return;
  // Space held = grab-pan mode; never a stroke (v211).
  if (window._skriblSpaceHeld && window._skriblSpaceHeld()) return;
  // Two (or more) fingers ON THE CANVAS → magnify/pan gesture, never a stroke.
  // Since v315 that is decided by the canvas's own touchstart listener (below
  // the bindings at the end of this file), not here: this is reached from
  // pointerdown, which carries no Touch list. The check stays for a caller
  // that passes a TouchEvent, and the rule it encodes stands:
  //
  // targetTouches, NOT touches. `touches` is every contact on the SCREEN,
  // including ones that never came near the canvas — a thumb resting on the
  // header while holding the phone, a palm on an iPad. Reading it meant one
  // resting finger anywhere on the page turned every drawing gesture into a
  // pinch: measured on a 430px viewport, the drag captured ZERO stroke points
  // and silently switched the magnifier ON. The user drew and nothing appeared.
  // `targetTouches` is the subset that started on this element, which is what
  // "two fingers on the canvas" always meant.
  const _canvasTouches = e.targetTouches || e.touches;
  if (ZoomView && _canvasTouches && _canvasTouches.length >= 2) { ZoomView.beginPinch(e); return; }
  e.preventDefault();
  _autoArmedThisStroke = false;
  // Ignore non-primary mouse buttons (right/middle click). A right-click
  // mousedown would otherwise enter here mid-stroke and reset currentStroke,
  // wiping the in-progress stroke from the replay array (still painted live,
  // but gone on playback). Touch events have no .button, so guard on != null
  // so touch drawing still works.
  if (e.button != null && e.button !== 0) return;
  // A preview is playing (or being scrubbed): the canvas is a playback surface,
  // not a drawing surface. Block every pointer-initiated action so a stray tap
  // can't start a stroke, sample, or reposition mid-replay. (Record/Play/Stop
  // still work via their own buttons.)
  if (playing) return;
  // Eyedropper: this press drives the lens — a drag aims and lifting picks, a
  // touch tap moves it, a click picks (lib/eyedropper.js). Allowed even on a
  // locked canvas — it only reads. The one-shot tap sample stays as the
  // fallback if the lens declines (created without its wiring).
  if (pickingColor) {
    if (_eyedropper && _eyedropper.beginPick && _eyedropper.beginPick(e)) return;
    const p = getPos(e); sampleColorAt(p.x, p.y); return;
  }
  // Photo reposition mode: this drag moves the background, never the drawing.
  // Returns before the lock check and the undo push, so it can't start a stroke,
  // fire the lock toast, or create an undo entry. Ignored during recording so a
  // take is never blocked.
  if (repositioning && !recording) { beginPhotoDrag(e); return; }
  // A PRESS ON THE DRAWING DRAWS, WITH A DRAWER OPEN TOO (the owner's "All
  // yes", Dec 17, to "The drawer stays open while you draw": "when you are
  // drawing/painting you need to change colors, or color settings frequently
  // so it's a pain to have to open the drawer all the time"). It put the
  // drawer away and drew nothing ("no stray dot"). A drawer stays open until
  // it is put away (its button again, its tab beside the drawing, the grey
  // bar on a phone), and fades with the header and the dock while the pen
  // is down (styles.css, THE DRAWERS RECEDE). Flip's is the same (flip.js).
  // Recolor (lib/recolor.js, wired in editor_tools.js): the press recolours
  // the line under it, or each line a drag crosses, and draws nothing. Above
  // the post-record lock, as the eyedropper is: it adds no ink, so a finished
  // take may take it.
  if (window.SkriblPadRecolor && SkriblPadRecolor.isArmed() && SkriblPadRecolor.press(e)) return;
  // TEXT (editor_text.js, lib/textwrite.js): the press says WHERE the words
  // go, opening the typing sheet there or moving the words already in it.
  // Above the lock, as the eyedropper and Recolor are: it lays no ink, and
  // Write it carries a finished take on as Keep drawing does (the owner's
  // iPhone: on a finished drawing the press was refused). Above the auto-arm
  // too: nothing is recorded until Write it.
  if (window.SkriblTextTool && window.SkriblTextTool.wants()) {
    const _sp = document.getElementById('shapePop');
    if (_sp && !_sp.hidden) _sp.hidden = true;
    window.SkriblText.press(e, getPos(e));
    return;
  }
  // A LINE CHOSEN FOR ITS MOMENT IN THE SONG (editor_music.js, TAP A LINE ON
  // THE DRAWING): above the lock, as Recolor is, for it lays no ink. Asked for by name: a press on a slow phone may
  // come before that file has, and it is a line (Dec 22: it threw, and the line was lost).
  if (window.padLinePress && padLinePress(e)) return;
  // Post-record lock: the completed replay can't be drawn over. The visible
  // answer is the on-canvas "+ Keep drawing" pill — nudge it so the eye lands on
  // the way forward, right where the press just failed; the toast explains.
  if (finishedRecording && !recording) {
    const pill = document.getElementById('addTakePill');
    if (pill && !pill.hidden) {
      pill.classList.remove('nudge');
      void pill.offsetWidth;   // restart the animation on every press
      pill.classList.add('nudge');
    }
    if (!lockToastShown) {
      showToast('Saved. Tap Keep drawing to add more, or New ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl') + ' to start over', recordBtn);
      lockToastShown = true;
      setTimeout(() => { lockToastShown = false; }, 3000);
    }
    return;
  }
  // The shape picker is tool OPTIONS, not a dialog: the press that starts
  // your shape shoves it aside, and the SAME gesture draws — not close-on-
  // release, not tap-to-close-tap-again-to-draw. Hide, don't return; tap
  // Shape for it back.
  //
  // BELOW every guard that swallows the press, and that placement is the
  // bug it fixes: this used to run before the post-record lock, so on a
  // locked canvas the press closed the picker AND drew nothing — a menu
  // that reacts to a press the canvas then ignores reads as a broken tool
  // ("it goes away when I start, but it doesn't draw it"). The
  // picker now steps aside only for a press that actually draws; a
  // swallowed press leaves it standing while the toast explains.
  {
    const _shapePop = document.getElementById('shapePop');
    if (_shapePop && !_shapePop.hidden) _shapePop.hidden = true;
  }
  // Auto-arm: on a blank, unlocked canvas the first stroke starts recording on
  // its own, so a first-time user who "just draws" still gets a replay to post
  // without knowing to press Record first. Only fires when nothing is drawn yet
  // and no take is in progress or finished; every other entry path is unchanged.
  // beginRecording captures the (blank) base and flips `recording` true before we
  // read `t` below, so this first point lands at t≈0 like a normal take start.
  if (!recording && !finishedRecording && !hasContent) {
    beginRecording(false);
    _autoArmedThisStroke = true;
  }
  const pos = getPos(e);
  drawing = true;
  document.body.classList.add('stroking');
  lastPos = pos;
  smoothPt = { x: pos.x, y: pos.y };
  lastRawPos = { x: pos.x, y: pos.y };
  currentStroke = [];
  undoStack.push(makeHistoryState());
  if (undoStack.length > 30) undoStack.shift();
  padFloorKeep();   // a floor under Undo (editor_draw.js)
  undoBtn.disabled = false;
  redoStack = [];
  redoBtn.disabled = true;
  const t = recording ? Date.now() - startTime : 0;
  const erase = tool === 'eraser';
  const drawColor = erase ? bgColor : penColorFor(color);
  // A stroke's FIRST point has no previous point, so the taper must start from
  // zero speed — i.e. full width. Carrying _brushLastPt over from the previous
  // stroke would taper the start of each new line by however far the pointer
  // happened to travel between strokes, which on a long reposition is the whole
  // canvas and draws the first segment hairline-thin.
  _brushLastPt = null;
  const drawSize = _brushWidth(pressureSize(e, _eraserSize(size, erase), erase), pos, erase);
  _brushLastPt = { x: pos.x, y: pos.y };
  const point = { x: pos.x, y: pos.y, color: drawColor, size: drawSize, t, start: true, erase };
  _strokePen = (!erase && tool === 'pen' && window.SkriblBrush && SkriblBrush.penNote) ? SkriblBrush.penNote() : '';
  if (_strokePen) point.pen = _strokePen;
  currentStroke.push(point);
  // The shape tool lives in editor_shapes.js — see the note there. Guarded by
  // the hook's existence, not by `tool` alone: the player loads this file and
  // must not depend on a binding that only the editor declares.
  if (tool === 'select' && window.SkriblSelectTool) {
    window.SkriblSelectTool.begin(pos);
    currentStroke = [];
    return;
  }
  if (tool === 'shape' && window.SkriblShapeTool) {
    window.SkriblShapeTool.begin(pos, t);
    currentStroke = [];
    hasContent = true;
    updateClearVisibility();
    updateEmptyHint();
    return;
  }
  // WATERCOLOR: the water lays it (padWaterBegin above); no ink.
  if (_strokePen === 'water') {
    if (!padWaterBegin(point)) { currentStroke = []; drawing = false; document.body.classList.remove('stroking'); undoStack.pop(); return; }
    hasContent = true;
    updateClearVisibility();
    updateEmptyHint();
    return;
  }
  // A Pencil on a paper is laid in the wet layer, opaque or not, and shown
  // through the paper's tooth (app.js penTooth, presentWet), with stroke
  // layers off too (app.js strokeCompositor).
  _wetTooth = !erase && penTooth(_strokePen);
  _slActive = !erase && ((strokeLayersOn() && parseStrokeAlpha(drawColor) < 1) || _wetTooth);
  if (_slActive) {
    beginWetStroke(pos.x, pos.y, drawColor, drawSize);
  } else {
    drawDot(pos.x, pos.y, drawColor, drawSize, erase, _strokePen);
  }
  // INK POOLS WHERE THE PEN RESTS (lib/inkpool.js, shared with Flip): points at
  // the resting nib, this stroke's own, timed and painted as a move's are.
  if (window.SkriblInkPool && !erase) window.SkriblInkPool.begin({
    live: () => drawing && tool !== 'eraser',
    last: () => currentStroke[currentStroke.length - 1],
    count: () => currentStroke.length,
    add: (p) => {
      currentStroke.push({ x: p.x, y: p.y, color: p.color, size: p.size, t: recording ? Date.now() - startTime : 0, erase: false });
      if (_slActive) { _penDry(p.color, p.size, lastPos.x, lastPos.y, p.x, p.y); drawLineOn(_wetCtx, lastPos.x, lastPos.y, p.x, p.y, solidStrokeColor(p.color), p.size); presentWet(); }
      else drawLine(lastPos.x, lastPos.y, p.x, p.y, p.color, p.size, false, _strokePen);
      lastPos = { x: p.x, y: p.y };
      _brushLastPt = { x: p.x, y: p.y };
    }
  });
  hasContent = true;
  updateClearVisibility();
  updateEmptyHint();
}

let _constrainActive = false;   // Shift held during the last move of this stroke
function continueDraw(e) {
  e.preventDefault();
  if (pinching) return;
  if (!drawing) return;
  const pos = getPos(e);
  lastRawPos = pos;
  if (tool === 'select') {
    if (window.SkriblSelectTool) window.SkriblSelectTool.drag(pos);
    return;
  }
  if (tool === 'shape') { _constrainActive = !!(e && e.shiftKey);
    if (window.SkriblShapeTool) window.SkriblShapeTool.preview(pos, _constrainActive);
    return; }
  // EVERY SAMPLE THE BROWSER CAUGHT, not just the one a frame it hands this
  // listener (lib/inputsamples.js, Flip's since v230). The screen samples a
  // pen or finger at 120-240Hz and a pointermove comes once a frame, so a fast
  // circle was stored as a polygon. Thinned from the last point stored, so a
  // slow stroke costs what it always did; whole events, so each sample keeps
  // its own pressure. The batch shares one `t`, as on Flip: it came together.
  const S = window.SkriblInputSamples;
  const batch = S
    ? S.thin(S.extract(e).map((ev) => { const q = getPos(ev); return { ev: ev, x: q.x, y: q.y }; }), _brushLastPt, S.MIN_DIST)
    : [{ ev: e, x: pos.x, y: pos.y }];
  const t = recording ? Date.now() - startTime : 0;
  const erase = tool === 'eraser';
  const drawColor = erase ? bgColor : penColorFor(color);
  _constrainActive = !!(e && e.shiftKey);
  for (const s of batch) {
    // Stabilizer: ease the drawn point toward the raw position. At smoothingAlpha
    // === 1 this is a no-op (dp is the sample), so "Off" stores what was caught.
    // The smoothed point is what gets stored, so replay reproduces it exactly.
    if (!smoothPt) smoothPt = { x: lastPos.x, y: lastPos.y };
    smoothPt = {
      x: smoothPt.x + (s.x - smoothPt.x) * smoothingAlpha,
      y: smoothPt.y + (s.y - smoothPt.y) * smoothingAlpha
    };
    let dp = smoothingAlpha >= 1 ? { x: s.x, y: s.y } : smoothPt;
    // Shift-to-constrain (lib/constrain.js). Anchored at the stroke's FIRST
    // point, so every captured point is collinear with it and the line is
    // genuinely straight; see the note in that file about why per-segment
    // snapping staircases. Applied AFTER the stabilizer so the two do not fight.
    if (_constrainActive && typeof SkriblConstrain !== 'undefined' && currentStroke.length) {
      dp = SkriblConstrain.apply(currentStroke[0], dp, true);
    }
    const drawSize = _brushWidth(pressureSize(s.ev, _eraserSize(size, erase), erase), dp, erase);
    _brushLastPt = { x: dp.x, y: dp.y };
    if (_strokePen === 'water') { padWaterAdd(dp.x, dp.y, drawSize, t); lastPos = dp; continue; }
    currentStroke.push({ x: dp.x, y: dp.y, color: drawColor, size: drawSize, t, erase });
    if (_slActive) { _penDry(drawColor, drawSize, lastPos.x, lastPos.y, dp.x, dp.y); drawLineOn(_wetCtx, lastPos.x, lastPos.y, dp.x, dp.y, solidStrokeColor(drawColor), drawSize); }
    else drawLine(lastPos.x, lastPos.y, dp.x, dp.y, drawColor, drawSize, erase, _strokePen);
    lastPos = dp;
  }
  if (window.SkriblInkPool && batch.length) window.SkriblInkPool.moved();   // the pen moved: no pool yet
  if (_slActive) presentWet();   // once for the batch: a frame shows it once anyway
  if (_strokePen === 'water') drawWater();
}

// With smoothing on, the drawn line lags the finger, so a stroke would end
// slightly short of where you lifted. Extend it to the true final point on
// release. No-op when smoothing is off or already there. Runs before the stroke
// is committed, so the final point rides into the replay array normally.
function snapStrokeToFinal() {
  if (!drawing || smoothingAlpha >= 1) return;
  if (!currentStroke.length || !lastRawPos || !lastPos) return;
  // Settle to the axis, not to the raw pointer: an unconstrained final point
  // would kink the line off the axis at the very end of every Shift stroke.
  const _final = (_constrainActive && typeof SkriblConstrain !== 'undefined' && currentStroke.length)
    ? SkriblConstrain.apply(currentStroke[0], lastRawPos, true)
    : lastRawPos;
  const dx = _final.x - lastPos.x, dy = _final.y - lastPos.y;
  if (dx * dx + dy * dy < 0.25) return;   // within ~0.5px: nothing to add
  const t = recording ? Date.now() - startTime : 0;
  const erase = tool === 'eraser';
  const drawColor = erase ? bgColor : penColorFor(color);
  // Carry the stroke's final captured width. This read the nominal slider value,
  // which was invisible at constant width but with pressure would snap the last
  // point back to full thickness — a blob on the end of every tapered stroke.
  const _lastPt = currentStroke[currentStroke.length - 1];
  const drawSize = (_lastPt && typeof _lastPt.size === 'number') ? _lastPt.size : (_eraserSize(size, erase));
  if (_strokePen === 'water') { padWaterAdd(_final.x, _final.y, drawSize, t); lastPos = lastRawPos; return; }
  currentStroke.push({ x: _final.x, y: _final.y, color: drawColor, size: drawSize, t, erase });
  if (_slActive) {
    _penDry(drawColor, drawSize, lastPos.x, lastPos.y, lastRawPos.x, lastRawPos.y);
    drawLineOn(_wetCtx, lastPos.x, lastPos.y, lastRawPos.x, lastRawPos.y, solidStrokeColor(drawColor), drawSize);
    presentWet();
  } else {
    drawLine(lastPos.x, lastPos.y, lastRawPos.x, lastRawPos.y, drawColor, drawSize, erase, _strokePen);
  }
  lastPos = lastRawPos;
}

// _mirrorPainting, the re-entry guard for the mirrored paint below, is app.js's
// (declared beside drawLine, so the shared player has it too).

// Commit a finished stroke, plus any mirrored copies (lib/mirror.js).
//
// Each reflection is its own GROUP, never appended to the original. A single
// stroke holding both halves would draw a connecting line straight across the
// canvas the moment the replay joins consecutive points — the same class of
// bug as the stray line, except baked into the payload instead of being a
// live-draw artifact.
//
// The axis is the CANVAS centre, so it is stable across strokes; a mirror
// anchored to wherever the stroke began drifts and cannot be aimed.
function commitStrokeWithMirrors(plain) {
  if (!recording || currentStroke.length === 0) {
    // A stroke laid while NOT recording never enters `strokes` — its pixels
    // live only on the canvas, so history states must carry real snapshots
    // until the next base capture bakes it in (see unrecordedInk, app.js).
    if (!recording && currentStroke.length > 0) unrecordedInk = true;
    currentStroke = [];
    return;
  }
  strokes = strokes.concat(currentStroke);
  strokeGroups.push(currentStroke.length);
  // `plain`: Text's strokes (editor_text.js). Mirrored words read backwards.
  if (!plain && window.SkriblMirror && SkriblMirror.active()) {
    const { width: cw, height: ch } = getCanvasLogicalSize();
    const n = SkriblMirror.count();
    for (let r = 0; r < n; r++) {
      const copy = currentStroke.map(pt => {
        const m = SkriblMirror.reflect(pt, cw, ch)[r];
        return Object.assign({}, pt, { x: m.x, y: m.y });
      });
      strokes = strokes.concat(copy);
      strokeGroups.push(copy.length);
    }
  }
  currentStroke = [];
  padUndoKeep();
}

// UNDO WITHOUT PAINTING IT ALL AGAIN (polish list item 2). A history state is
// the stroke list and its base, never pixels (makeHistoryState, app.js: a copy
// per stroke once pinned half a gigabyte), so every Undo painted the whole
// drawing again: on a two-hour piece, 145,200 points, about 1.6 s at this
// box's own pace, every press. So as each stroke is laid, while the canvas
// holds exactly the drawing, it is copied into one of three canvases kept for
// it, the oldest first: three, never one per stroke. Undo and Redo ask
// padUndoRestore before they repaint (editor_menu.js). A state whose points
// are the very objects a copy was taken of, in order (an edit makes new point
// objects: the select move and the recolour copy a point before changing it),
// on the same base, canvas size and stroke layers, is put back with one
// drawImage: the canvas as it was when that drawing was last on it. Anything
// else repaints as before.
//
// A LIGHT DRAWING KEEPS NOTHING, as a light Flip page keeps nothing (flip.js
// KEEP_MIN_POINTS, the same 4,000 points). A copy is the whole canvas, 18 MB
// on a phone (1593 x 2832), so three were 54 MB for any doodle, and making
// them cost each of the first three strokes 62 to 91 ms at its end with the
// CPU 4x slower, where it had been 2 to 4. Under 4,000 points the repaint an
// Undo makes is quick. A stroke laid under it drops the copies, so a doodle
// holds none at all; an Undo from there back to a busier drawing repaints, as
// every Undo did before.
const _padKept = [];
let _padKeptNext = 0;
const PAD_KEEP_MIN_POINTS = 4000;
function padUndoKeep() {
  if (unrecordedInk || !canvas.width || !canvas.height) return;
  if (strokes.length < PAD_KEEP_MIN_POINTS) {
    for (const k of _padKept) { k.c.width = k.c.height = 0; }
    _padKept.length = 0; _padKeptNext = 0;
    return;
  }
  const k = _padKept[_padKeptNext] || (_padKept[_padKeptNext] = { c: document.createElement('canvas') });
  _padKeptNext = (_padKeptNext + 1) % 3;
  if (k.c.width !== canvas.width || k.c.height !== canvas.height) {
    k.c.width = canvas.width; k.c.height = canvas.height;
  }
  const x = k.c.getContext('2d');
  x.clearRect(0, 0, k.c.width, k.c.height);
  x.drawImage(canvas, 0, 0);
  // ...and the paper it was laid on, which a pen's line is painted on (penOn).
  k.pts = strokes.slice(); k.base = preRecordSnapshot; k.layers = strokeLayersOn(); k.grain = bgGrain;
}
function padUndoRestore(state) {
  if (!state || state.image) return false;
  const pts = state.strokes;
  const k = _padKept.find(k => k.pts && k.pts.length === pts.length && k.base === state.base
    && k.c.width === canvas.width && k.c.height === canvas.height && k.layers === strokeLayersOn()
    && k.grain === bgGrain && k.pts.every((p, i) => p === pts[i]));
  if (k) { _padLay(k.c); return true; }
  const f = _padFloorUnder(state);
  if (!f) return false;
  _padLay(f.c);
  if (pts.length > f.n) padPaintAbove(pts.slice(f.n), pts);
  return true;
}
// The strokes above a floor (`pts`, the end of `whole`), painted as the
// whole repaint paints them: a floor is a shortcut, never another picture.
// Two things decide what the stroke layers do, and both are read here.
// - WHOSE COUNT. The repaint lays see-through strokes in a layer of their own
//   only while the whole drawing has 24 or fewer (lib/strokelayers.js
//   overBudget); past that, none. These few alone would come in under it, so
//   the whole drawing's count decides, and past the budget they are painted
//   with the layers off, as the repaint paints them.
// - OPAQUE INK paints the same through the layers or straight onto the canvas
//   ("byte-identical", app.js, above makeStrokeCompositor), and straight costs
//   nothing to set up, where the layers are two more canvases the size of this
//   one, made and seeded for each paint: about 200 ms of a 260 ms Undo with the
//   CPU 4x slower. So strokes with no see-through ink are painted with them off.
function padPaintAbove(pts, whole) {
  const see = pts.some(p => !p.erase && anyStrokeAlpha(p.color) < 1);
  if (see && !_padOverBudget(whole)) paintStrokesStatic(pts);
  else padLayersOff(() => paintStrokesStatic(pts));
}
function _padOverBudget(pts) {
  const sl = window.SkriblStrokeLayers;
  return !!(sl && sl.overBudget && sl.overBudget(pts, parseStrokeAlpha, anyStrokeAlpha));
}
// The layers' switch off for one call (it is synchronous), and put back as it was.
function padLayersOff(fn) {
  const was = window.SKRIBL_STROKE_LAYERS;
  window.SKRIBL_STROKE_LAYERS = false;
  try { fn(); } finally {
    if (was === undefined) delete window.SKRIBL_STROKE_LAYERS; else window.SKRIBL_STROKE_LAYERS = was;
  }
}
function _padLay(c) {
  ++_histRestoreSeq;   // a repaint still decoding its base must not land on this
  unrecordedInk = false;
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalCompositeOperation = 'source-over';
  ctx.globalAlpha = 1;
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.drawImage(c, 0, 0);
  ctx.restore();
}

// A FLOOR UNDER UNDO (FUTURE 6z, after v330). The copies above serve the last
// two Undos and the Redo back; the third Undo and every one after it painted
// the whole drawing again: on the two-hour piece, a phone with the CPU 4x
// slower, 6 to 7 s a press. But Undo reaches only thirty states down, the
// deepest of them undoStack[0]. So two more canvases are kept, each the canvas
// as it stood when a state was pushed (a stroke's start, a recolour's, a line
// of text's: the canvas is exactly that state then; not a move's, whose
// outline is painted on the canvas, selOutline above): the FLOOR, at or
// under the deepest state, and, once the history is full and the deepest
// state starts to move up, the NEXT, which becomes the floor when the deepest
// state reaches it. An Undo or a Redo no copy holds lays the highest of them
// its drawing begins with (the very points, base, canvas size and stroke
// layers, as a copy is matched) and paints only the strokes above it: under
// sixty strokes, where it had been all of them.
//
// THE STROKES ABOVE A FLOOR are painted as the whole repaint paints them
// (padPaintAbove, below): a floor is a shortcut, never another picture. The
// floor itself is the canvas as it was, like the copies: opaque ink is what
// the repaint paints too, pixel for pixel (verify_undofast reads both), and a
// see-through stroke drawn below it this session comes back as it was drawn,
// as it does from a copy, where the whole repaint of a drawing past the
// layering budget lays it without its layer.
//
// WITH NO FLOOR UNDER IT (a recolour or a move made new points under the
// floors, the canvas grew, the stroke layers were switched), padUndoRepaint
// paints the drawing from its base as before and takes a floor on the way, at
// the deepest state left, so only that Undo pays. A draft that comes back
// with its history takes its floor the same way, in its first paint
// (editor_draft.js renderPrefix).
//
// Two canvases more, 36 MB on a phone at 3x, for a busy drawing only
// (PAD_KEEP_MIN_POINTS): a light one keeps none, as it keeps no copies.
const _padFloors = [];
// Every point when a floor is to be laid; at a push, which only chooses what
// to keep, one point in sixteen and the last (a recolour or a move makes new
// points stroke by stroke), so a stroke's start is not held reading two
// drawings through: 16 ms of a press at a phone's pace, read every point.
function _padFloorFits(f, state, step) {
  const pts = state.strokes;
  if (f.base !== state.base || f.layers !== strokeLayersOn() || f.grain !== bgGrain || f.n > pts.length
      || f.c.width !== canvas.width || f.c.height !== canvas.height) return false;
  if (f.n && f.pts[f.n - 1] !== pts[f.n - 1]) return false;
  for (let i = 0; i < f.n; i += step || 1) if (f.pts[i] !== pts[i]) return false;
  return true;
}
function _padFloorUnder(state, step) {
  let best = null;
  for (const f of _padFloors) if ((!best || f.n > best.n) && _padFloorFits(f, state, step)) best = f;
  return best;
}
// The canvas as it is now, kept as the drawing `state` holds (its first n
// points); into `c`, a canvas let go a moment ago, when there is one.
function _padFloorTake(state, n, c) {
  c = c || document.createElement('canvas');
  if (c.width !== canvas.width || c.height !== canvas.height) { c.width = canvas.width; c.height = canvas.height; }
  const x = c.getContext('2d');
  x.clearRect(0, 0, c.width, c.height);
  x.drawImage(canvas, 0, 0);
  _padFloors.push({ c, pts: state.strokes, n, base: state.base, layers: strokeLayersOn(), grain: bgGrain });
}
// After a state is pushed: a stroke's start (below), a recolour's
// (editor_tools.js) and a line of text's (editor_text.js).
function padFloorKeep() {
  const s = undoStack[undoStack.length - 1], u = undoStack[0];
  // Never under the select tool or a selection: a press with the select tool
  // pushes a state as a stroke's start does, and the selection's outline is
  // painted on the canvas (selOutline above), so the canvas is not the state.
  if (tool === 'select' || selGroups.length) return;
  if (!s || s.image || unrecordedInk || !canvas.width || !canvas.height) return;
  let spare = null;
  const free = (f) => {
    _padFloors.splice(_padFloors.indexOf(f), 1);
    if (spare) spare.width = spare.height = 0;
    spare = f.c;
  };
  if (s.strokes.length < PAD_KEEP_MIN_POINTS) {
    while (_padFloors.length) free(_padFloors[0]);
  } else {
    for (const f of _padFloors.slice()) if (!_padFloorFits(f, s, 16)) free(f);
    const floor = _padFloorUnder(u, 16);   // the highest under the deepest: any lower one is no use
    if (floor) for (const f of _padFloors.slice()) if (f !== floor && f.n <= floor.n) free(f);
    // The NEXT is taken once the history is full, when the deepest state starts
    // to move up; until then the floor under it serves every state.
    if (!_padFloors.some(f => f !== floor)
        && !(floor && (floor.n === s.strokes.length || undoStack.length < 30))) {
      _padFloorTake(s, s.strokes.length, spare);
      spare = null;
    }
  }
  if (spare) spare.width = spare.height = 0;
}
// What Undo and Redo do when padUndoRestore has no copy: the repaint
// (restoreHistoryState, app.js), for a busy drawing in two parts with a floor
// taken between, at the deepest state left when its drawing begins this one.
function padUndoRepaint(state) {
  const pts = state.strokes, u = undoStack[0];
  // A pixel state, a light drawing, or a base still to decode: as before.
  if (state.image || pts.length < PAD_KEEP_MIN_POINTS || !canvas.width || !canvas.height
      || (state.base && !(_baseImgCache && _baseImgCache.src === state.base && _baseImgCache.img.complete))) {
    restoreHistoryState(state);
    return;
  }
  const at = u && u !== state && u.base === state.base && u.strokes.length < pts.length
    && u.strokes.every((p, i) => p === pts[i]) ? u.strokes.length : pts.length;
  // Its first part laid as the whole would be: past the budget, layers off.
  const part = Object.assign({}, state, { strokes: pts.slice(0, at) });
  if (at < pts.length && _padOverBudget(pts)) padLayersOff(() => restoreHistoryState(part));
  else restoreHistoryState(part);
  padFloorAt(at === pts.length ? state : u);
  if (at < pts.length) padPaintAbove(pts.slice(at), pts);
}
// The canvas holds `state` now: it becomes the only floor (the others are let
// go, one canvas reused). padUndoRepaint above and a draft's paint
// (editor_draft.js renderPrefix) call it on their way.
function padFloorAt(state) {
  let spare = null;
  while (_padFloors.length) {
    const f = _padFloors.pop();
    if (spare) spare.width = spare.height = 0;
    spare = f.c;
  }
  if (unrecordedInk || !canvas.width || !canvas.height || state.image) {
    if (spare) spare.width = spare.height = 0;
    return;
  }
  _padFloorTake(state, state.strokes.length, spare);
}

function endDraw() {
  if (!drawing) return;
  if (window.SkriblInkPool) window.SkriblInkPool.end();   // the lift: the pool stops where it is
  if (tool === 'select') {
    if (window.SkriblSelectTool) window.SkriblSelectTool.end(lastRawPos);
    drawing = false;
    document.body.classList.remove('stroking');
    currentStroke = [];
    return;
  }
  if (tool === 'shape') {
    if (window.SkriblShapeTool) window.SkriblShapeTool.commit(lastRawPos, _constrainActive);
    // A TAP WITH NO DRAG MAKES NO SHAPE (after v326, the Pad review): Oval and
    // Poly give no outline for a zero-size drag, but the press had already
    // marked the canvas drawn on and, on a blank one, started a take, so the
    // next drawing after Done was never recorded. Nothing drawn, nothing
    // kept: unwound exactly as a pinch unwinds the stroke its first finger began.
    if (!currentStroke.length) { abortStrokeForPinch(); return; }
    drawing = false;
    document.body.classList.remove('stroking');
    commitStrokeWithMirrors();
    if (typeof showTakeHint === 'function') showTakeHint();   // the first take says so, once (app.js)
    return;
  }
  snapStrokeToFinal();
  padWaterLift();
  drawing = false;
  document.body.classList.remove('stroking');
  _slActive = false; _wetTooth = false;
  commitStrokeWithMirrors();
  padWaterKick();
  if (typeof showTakeHint === 'function') showTakeHint();   // the first take says so, once (app.js)
  if (PW.sign) PW.sign.tip();   // ...then wet paint, once, when no other tip is up (lib/wetsign.js)
}

// Commit an in-progress stroke into the replay array WITHOUT a normal mouseup —
// for when a context menu, focus loss, or off-canvas release interrupts the
// drag before endDraw fires. Idempotent with endDraw (both bail when !drawing),
// so a stroke can never be double-added.
function commitActiveStroke() {
  if (!drawing) return;
  if (window.SkriblInkPool) window.SkriblInkPool.end();
  snapStrokeToFinal();
  padWaterLift();
  drawing = false;
  document.body.classList.remove('stroking');
  _slActive = false; _wetTooth = false;
  padWaterKick();
  const laid = recording && currentStroke.length > 0;
  if (laid) {
    strokes = strokes.concat(currentStroke);
    strokeGroups.push(currentStroke.length);
  } else if (currentStroke.length > 0) {
    unrecordedInk = true;   // pixels the stroke list can't rebuild — see app.js
  }
  currentStroke = [];
  if (laid) padUndoKeep();
}

// ---- Input: POINTER EVENTS, as Flip (SK312-002, v315) -----------------------
// Pad bound mouse* and touch* separately while Flip bound Pointer Events: two
// input state machines for one drawing surface, and the one on the product's
// main editor was the older. Now one: a stroke BELONGS TO ONE POINTER (its
// pointerId, captured on down), which is Flip's rule for the reason Flip's
// pointerdown note gives -- a palm or second finger must not steer or restart
// a stroke another pointer is drawing. Capture also replaces the window
// mousemove that used to keep a stroke following the cursor off the canvas:
// the captured pointer's moves arrive HERE wherever it goes.
//
// THE PINCH STAYS ON TOUCH EVENTS, exactly as in Flip: lib/pinchgesture.js
// works on Touch lists, and a second finger's pointerdown arrives BEFORE the
// touchstart that reports two fingers -- so that pointerdown is refused by the
// ownership guard below, and the touchstart then aborts the first finger's
// stroke and starts the pinch.
//
// preventDefault() on pointerdown (startDraw) SUPPRESSES the compatibility
// mouse events for that press. Everything Pad hangs off a stroke therefore
// listens for pointer events: photo drag, the eraser/shape cursor, the
// autosave trigger. A mousemove/mouseup listener added for a canvas press
// would never fire -- verify_pointerpad drives each of them with a real mouse.
let strokePointerId = null;
function _canvasDown(e) {
  if (pinching) return;
  if (drawing && strokePointerId !== null && e.pointerId !== strokePointerId) return;
  startDraw(e);
  if (drawing) {
    strokePointerId = e.pointerId;
    try { canvas.setPointerCapture(e.pointerId); } catch (_) { /* synthetic or already released */ }
  }
}
canvas.addEventListener('pointerdown', _canvasDown);
canvas.addEventListener('pointermove', (e) => {
  if (drawing && strokePointerId !== null && e.pointerId !== strokePointerId) return;
  continueDraw(e);
});
function _endStrokeFor(e) {
  if (strokePointerId !== null && e && e.pointerId !== strokePointerId) return;
  strokePointerId = null;
  if (drawing) endDraw();
}
canvas.addEventListener('pointerup', _endStrokeFor);
canvas.addEventListener('pointercancel', _endStrokeFor);
// Two fingers ON THE CANVAS: the pinch. targetTouches for the reason given at
// startDraw's note; ZoomView-guarded so a surface without zoom never pinches.
canvas.addEventListener('touchstart', (e) => {
  const t = e.targetTouches || e.touches;
  if (t && t.length >= 2) return;   // the pinch: lib/canvaszoom.js's own touchstart takes it
  // iOS SAFARI, NOT CSS, DECIDES WHETHER A FINGER ON THE CANVAS ZOOMS THE PAGE.
  // Pad's touch listeners used to preventDefault every touchstart/touchmove on
  // the canvas, and that -- more than `touch-action: none`, which iOS honours
  // less completely than Chromium -- is what kept a drawing gesture, a quick
  // double tap or a pinch from zooming or scrolling the whole page and pushing
  // the header off the screen. The pointer migration dropped those calls; the
  // owner's first look on a phone found the header gone. They are restored
  // here, touch-only: pointer events have already fired by now, so this
  // suppresses the browser's gesture and nothing of Pad's.
  if (e.cancelable) e.preventDefault();
}, { passive: false });
canvas.addEventListener('touchmove', (e) => { if (e.cancelable) e.preventDefault(); }, { passive: false });
// THE CHROME MUST NEVER STAY FADED. body.stroking dims the header and toolbar
// to a whisper while a stroke is down; any release anywhere -- including one
// the canvas never hears on a platform that drops a pointer event -- ends
// that state, and ends the stroke with it.
function _releaseChrome(e) {
  if (drawing && (strokePointerId === null || !e || e.pointerId === undefined || e.pointerId === strokePointerId)) _endStrokeFor(e);
  if (!drawing) document.body.classList.remove('stroking');
}
window.addEventListener('pointercancel', _releaseChrome, true);
window.addEventListener('touchend', (e) => { if (!e.touches || e.touches.length === 0) _releaseChrome(null); }, true);
window.addEventListener('touchcancel', () => _releaseChrome(null), true);
canvas.addEventListener('lostpointercapture', (e) => { if (drawing && e.pointerId === strokePointerId) _endStrokeFor(e); });
// AND WHEN NONE OF THOSE COMES (after v325, the owner's iPhone): a finger that
// lifted without the page hearing it kept its stroke "down", and the next
// finger was refused as if it were a second one. lib/lostlift.js, shared with
// Flip: once the stroke's own touch is off the glass, a refused finger ends
// the stuck stroke, kept as it stands, and draws its own, whatever else rests
// on the glass; so does any lift that leaves it off. Not on the player, which
// has no lib/lostlift.js.
if (window.SkriblLostLift) {
  window.SkriblLostLift.watch(canvas, {
    owner: () => (drawing ? strokePointerId : null),
    end: () => _endStrokeFor(null),
    down: _canvasDown
  });
}
// WHAT THE SCREEN SAID (lib/inputlog.js, shared with Flip): nothing at all
// unless the page was opened with ?inputlog, and then every press and lift,
// with what the Pad was doing, for the phone the bug only shows on.
if (window.SkriblInputLog) {
  window.SkriblInputLog.watch(canvas, {
    editor: 'Pad',
    state: () => ({ d: drawing, id: strokePointerId, pin: pinching, play: playing, fin: finishedRecording, tool: tool, g: strokeGroups.length })
  });
}
/* NO pointerleave -> endDraw.
 *
 * It ended the stroke the moment the cursor crossed the canvas edge, so
 * sweeping a line out past the border and back produced two strokes with a gap
 * — and a stroke that ends where you did not lift the button is a stroke you
 * did not draw. Touch never had this, because there is no mouseleave, which is
 * why the same gesture behaved differently on a phone.
 *
 * Continuing outside is the drawing-app convention: the line follows the
 * pointer, the canvas clips what falls outside, and coming back resumes the
 * same stroke. The window handlers below still commit on mouseup anywhere and
 * on losing focus, so a stroke can never be left painted but unrecorded. */
// (The window mousemove that did this before pointer capture is gone, and
// with it the double-capture it had to guard against: 21 moves had produced
// 41 points once. Capture delivers each move exactly once, to the canvas.)

// Right-click on the canvas: commit the current stroke, then suppress the
// browser context menu so it can't interrupt drawing mid-stroke.
canvas.addEventListener('contextmenu', (e) => {
  commitActiveStroke();
  e.preventDefault();
});
// Releasing the mouse outside the canvas, or the window losing focus, also
// commits — otherwise an interrupted stroke stays painted but unrecorded.
window.addEventListener('pointerup', _endStrokeFor);
window.addEventListener('blur', () => { if (drawing) commitActiveStroke(); });

// TAP TO PAUSE (lib/tappause.js): the other side of startDraw's `if (playing)
// return`. While a replay runs the canvas is a playback surface, and its one
// gesture is a tap that pauses it. A pause holds the replay where it is, its
// place kept in the drawing's own time as a scrub keeps it (lastTargetMs), and
// holds the music with it; resume carries both on from there. A paused replay
// still scrubs, and Play (now Stop) still ends it.
//
// HERE, NOT IN app.js, for verify_player_isolation's reason: the player loads
// app.js whole and never pauses an editor's replay. What has to stay there is
// playPaused and the few guards that read it, beside the replay loop, its stop
// and the music's own clocks.
// How the music was playing when paused, so the resume restarts the same one.
// Set by every pause before a resume can read it, so a stop need not clear it.
let pausedMusic = null;
function pausePlayback() {
  if (!playing || playPaused) return;
  playPaused = true;
  if (!scrubbing) lastTargetMs = Math.min(playTotal, (performance.now() - playStart) * replayRate);
  if (_waLoop.playing()) { stopWebAudioLoop(); pausedMusic = 'wa'; }
  else if (audioEl && !audioEl.paused) { audioEl.pause(); pausedMusic = 'native'; }
  document.body.classList.add('playback-paused');
}
function resumePlayback() {
  if (!playing || !playPaused) return;
  playPaused = false;
  document.body.classList.remove('playback-paused');
  playStart = performance.now() - lastTargetMs / replayRate;
  // The loop began with the drawing and runs at musicRate(), so the drawing's
  // time, over the drawing's rate and times the music's, says where in the
  // clip it had got to (the same number, between half and double speed).
  const clip = _waLoop.duration();
  if (pausedMusic === 'wa') startWebAudioLoop(null, clip > 0 ? (lastTargetMs / replayRate * musicRate() / 1000) % clip : 0);
  else if (pausedMusic === 'native' && audioEl) audioEl.play().catch(() => {});
  pausedMusic = null;
  requestAnimationFrame(editorReplayFrame);
}
if (window.SkriblTapPause) {
  window.SkriblTapPause.attach({ surface: canvas, host: canvasWrap,
    playing: () => playing, paused: () => playPaused, pause: pausePlayback, resume: resumePlayback });
}

// THE LINE UNDER THE PREVIEW (lib/replayline.js): "Drawn in 47 min · watching
// at 8×", and the speed in it is the button that opens the speeds. It took the
// place of Canvas settings' "Preview speed" row (the owner's pick B): a speed
// is chosen while watching, where it is said, not before, in a sheet.
//
// THE PAD REMEMBERS ITS OWN LAST PICK, in this browser only, and it is also
// what the Post sheet offers as the speed viewers start at. The player never
// reads it: a viewer starts where the author chose.
//
// A PICK MID-PLAY RE-ANCHORS THE CLOCK, as the player's does: the position is
// banked in the drawing's time at the OLD rate (or taken from a pause or a
// scrub, which already hold it), then playStart is moved so the new rate
// carries on from exactly there. The music restarts where its loop is, which
// picks up the new playbackRate (musicRate()).
//
// HERE, NOT IN app.js, for the player's byte budget: the player loads app.js
// whole and has its own line (app.js, the orchestrator).
//
// PLAY SHOWS THE WHOLE DRAWING (lib/drawerdetent.js revealTop, Flip's too):
// on a short phone an open drawer scrolls the page, the sticky header keeps
// Play in reach, and the drawing played with its top under the header. Bound
// after app.js's own Play handler, so `playing` says which way the tap went.
playBtn.addEventListener('click', () => {
  if (playing && window.SkriblDrawerDetent) SkriblDrawerDetent.revealTop(canvas);
  // A replay is no drawing to recolour: the mode ends, as a colour pick does.
  if (playing && window.SkriblPadRecolor) SkriblPadRecolor.disarm();
});
const SPEED_KEY = 'skribl_replay_rate';
/* THE SONG'S PICK (lib/replayline.js, the Song pill): kept as the speed is, and
   a song playing now restarts at its new speed, from where it would be had it
   played from the start at that speed (musicRate), as a resume does. */
const SONG_KEY = 'skribl_replay_song';
function setSongPick(p) {
  songPick = p;
  try { localStorage.setItem(SONG_KEY, p || ''); } catch (e) {}
  if (!playing || playPaused || !_waLoop.playing()) return;
  const at = scrubbing ? lastTargetMs : Math.min(playTotal, (performance.now() - playStart) * replayRate);
  const clip = _waLoop.duration();
  startWebAudioLoop(null, clip > 0 ? (at / replayRate * musicRate() / 1000) % clip : 0);
}
function setPreviewSpeed(c) {
  const now = performance.now();
  const at = (playPaused || scrubbing) ? lastTargetMs : Math.min(playTotal, (now - playStart) * replayRate);
  setReplayRate(c, playTotal || getPlaybackDuration());
  try { localStorage.setItem(SPEED_KEY, String(c)); } catch (e) {}
  if (!playing) return;
  lastTargetMs = at;
  playStart = now - at / replayRate;
  if (!playPaused && _waLoop.playing()) startWebAudioLoop(null, _waLoop.elapsed());
}
// REPEAT (the owner, of the Pad's replay: "should there be a loop button?";
// of the mock, "all yes"): beside the speed, in the line under the drawing
// while it plays and in the pill beside Play on a desk, off to start and
// remembered as the speed is. On a phone the line has no room for it (two
// rows for most drawings, onto the drawing at 813), so there it sits at the
// end of the bar, inline and in full screen (place, below; the owner's pick
// A on the Undo, reach and Repeat page). On, Play goes round until you stop it, each
// round from the first point with its music from the loop's start
// (replayAgain, below), as a link page's round does; off, Play shows it once,
// as before. The music drawer's "Play with my drawing" is this Play, so it
// follows. Turned off mid-round, that round is the last. Posts are not this:
// they repeat unless the person watching stops them. Not for Flip, whose Play
// already goes round and whose Loop repeats a stretch of pages. Its words are
// its tooltip (lib/tooltip.js keeps a title as data-tip); the words last set
// are remembered, so a sync never sets them again only to have them taken.
const REPEAT_KEY = 'skribl_replay_repeat';
const REPEAT_SAYS = { true: 'Repeat: on. Play goes round until you stop it.', false: 'Repeat: off. Play shows it once.' };
const REPEAT_ROOM = 42;   // at the bar's end: Repeat's 34px (styles.css) and 8 between
let padRepeat = false;
try { padRepeat = localStorage.getItem(REPEAT_KEY) === '1'; } catch (e) {}
const repeatBtns = [];
function syncRepeat(b) {
  const w = REPEAT_SAYS[padRepeat];
  b.setAttribute('aria-pressed', String(padRepeat));
  if (b._skTitle !== w) {
    b._skTitle = w;
    if (b.hasAttribute('data-tip')) b.setAttribute('data-tip', w); else b.title = w;
  }
}
function makeRepeat() {
  const b = document.createElement('button');
  b.type = 'button';
  b.className = 'rl-repeat';
  b.setAttribute('aria-label', 'Repeat');
  // The posts' own loop (_skribl_inline_player.html, the loop button): the
  // infinity sign since Nov 19, where it was two arrows in a ring.
  b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 12c-2-2.67-4-4-6-4a4 4 0 1 0 0 8c2 0 4-1.33 6-4Zm0 0c2 2.67 4 4 6 4a4 4 0 0 0 0-8c-2 0-4 1.33-6 4Z"/></svg>';
  b.addEventListener('click', () => {
    padRepeat = !padRepeat;
    try { localStorage.setItem(REPEAT_KEY, padRepeat ? '1' : '0'); } catch (e) {}
    repeatBtns.forEach(syncRepeat);
  });
  repeatBtns.push(b);
  syncRepeat(b);
  return b;
}
// At the drawing's end, app.js asks here before it stops: with Repeat on, the
// replay begins again as Play begins it (app.js, Play's own click; here
// rather than shared there, for the bytes the player pays for app.js): the
// canvas back to what the take was drawn on, the clock from 0 and the music
// from its loop's start.
// THE SAME TWO LAYERS EACH ROUND, seeded again from the base (the
// compositor's reseed). A new pair at every turn was two canvases the
// drawing's size and a copy into one, in the frame the round turns on: about
// 20 ms of a turn at phone pace (Chromium, the CPU 4x slower), and one turn
// held 208 ms on main after #668. Reused, a turn at that pace held 40 ms at
// the median and 56 at most, against 53 and 109. The canvas keeps its bitmap
// while a replay is under way (canvasBusy), so the layers still fit it.
function replayAgain() {
  if (!padRepeat || !playing) return false;
  lastTargetMs = 0;
  clearAndRestore(() => {
    playIndex = 0;
    const begin = () => {
      // Kept while it is the kind a fresh one would be (app.js strokeCompositor).
      if (playComp && playComp.layers === strokeLayersOn()) playComp.reseed();
      else playComp = strokeCompositor(ctx, canvas);
      playStart = performance.now();
      requestAnimationFrame(editorReplayFrame);
    };
    if (audioEl && musicEnabled && typeof playMusicLooped === 'function') playMusicLooped(playTotal, begin);
    else begin();
  });
  return true;
}
const padLine = document.getElementById('padLine');
let padFull = null;   // lib/watchfull.js, attached with the line below
if (window.SkriblReplayLine) {
  try {
    const v = localStorage.getItem(SPEED_KEY), c = v === 'fit' ? v : parseFloat(v);
    if (c === 'fit' || SkriblReplayLine.RATES.indexOf(c) >= 0) setReplayRate(c, getPlaybackDuration());
    const s = localStorage.getItem(SONG_KEY);
    if (s === 'with' || s === 'own') songPick = s;
  } catch (e) {}
}
if (padLine && playScrub && window.SkriblReplayLine) {
  /* ONE CHOICE, THREE PLACES TO MAKE IT: the line under the drawing while a
     replay plays; the "Watching speed" row in Canvas settings, under Pauses,
     at any time (owner's pick 2: nothing on the drawing, the top bar
     untouched on every phone); and the pill beside Play on a desk (D1).
     Whichever is used, all three say so. */
  const hosts = [];
  const all = (c) => { setPreviewSpeed(c); hosts.forEach(h => h.update()); };
  // THE SONG'S PILL, in all three places as the speed is: for a drawing whose
  // replay plays its song, and remembered as the speed is.
  const songs = { song: () => !!(audioEl && musicEnabled), songPick: () => songPick,
                  pickSong: (p) => { setSongPick(p); hosts.forEach(h => h.update()); } };
  const line = SkriblReplayLine.attach(padLine, Object.assign({
    choice: () => replayChoice,
    playMs: () => playTotal || getPlaybackDuration(),
    drawnMs: () => SkriblReplayLine.drawnMs(strokes),
    inTime: () => typeof padFollowOn === 'function' && padFollowOn(),   // editor_music.js, loaded after this
    pick: all,
  }, songs));
  hosts.push(line);
  // FULL SCREEN WHILE IT PLAYS (lib/watchfull.js, Flip's too; the owner's
  // picks): the way in sits at the end of this line, beside the speed, so it
  // is there only while a drawing plays and never on the drawing.
  const fullBtn = window.SkriblWatchFull ? SkriblWatchFull.makeButton() : null;
  if (fullBtn) padLine.querySelector('.rl-speed').after(fullBtn);
  // Repeat between the two, next to the speed (REPEAT, above), and on a
  // phone at the bar's end instead, beside it in the page so the two share
  // where they are placed from.
  padLine.querySelector('.rl-speed').after(makeRepeat());
  const barRepeat = makeRepeat();
  barRepeat.id = 'padBarRepeat';
  barRepeat.classList.add('at-bar');
  barRepeat.hidden = true;
  playScrub.after(barRepeat);
  // The row and the pill are the same line with its sentence hidden
  // (styles.css, .speed-only): the button and its chips are what show, and
  // the button is named here for what it is as well as what it is at. Built
  // in the editor, not in lib/replayline.js, which the player loads on a
  // byte budget.
  const speedOnly = (host) => {
    if (!host) return null;
    const l = SkriblReplayLine.attach(host, Object.assign({
      choice: () => replayChoice, playMs: () => playTotal || getPlaybackDuration(), pick: all,
    }, songs));
    const b = host.querySelector('.rl-speed');
    // "Watching speed", Flip's word for its own row (the owner's, "all yes").
    const name = () => b.setAttribute('aria-label', 'Watching speed, ' + b.textContent);
    name();
    const h = { update() { l.update(); name(); }, close: l.close, button: b };
    hosts.push(h);
    return h;
  };
  const desk = speedOnly(document.getElementById('padSpeed'));
  if (desk) desk.button.after(makeRepeat());
  const row = speedOnly(document.getElementById('tuneSpeed'));
  // "Fit" reads in the drawing's own length, which changes as it is drawn:
  // brought up to date as each is about to be used.
  if (desk) document.getElementById('playWrap').addEventListener('pointerenter', () => desk.update());
  const tuneBtn = document.getElementById('tuneBtn');
  if (row && tuneBtn) tuneBtn.addEventListener('click', () => row.update());
  // The pill's chips open down over the top of the drawing, where a toast
  // sits ("Saved. Play to watch it ..."); a toast never covers a control being used,
  // so opening the speed sends it away.
  if (desk) desk.button.addEventListener('click', () => {
    if (typeof toast !== 'undefined' && toast) toast.classList.remove('show');
  });
  /* WHERE IT SITS follows the scrubber, which positionScrub (app.js) places:
     under it at a desk, where the canvas has room below; ABOVE it on a phone,
     where the scrubber is in the faded toolbar's band and the screen ends
     below it. Its speeds open upward at both (styles.css #padLine) and close
     again on a pick. It goes with the scrubber when the replay ends: kept
     after the replay (#386), it sat over the frame's edge and under Keep drawing
     on the owner's iPhone, so the speed's place at rest is the Canvas
     settings row instead. Observed rather than called, so app.js (the
     player's budget) carries none of this. */
  const place = () => {
    const hide = playScrub.hidden;
    if (padLine.hidden !== hide) { padLine.hidden = hide; if (!hide) line.update(); else line.close(); }
    const up = !hide && playScrub.classList.contains('in-bar');
    if (barRepeat.hidden === up) barRepeat.hidden = !up;
    if (hide) return;
    padLine.classList.toggle('in-bar', up);
    padLine.style.left = playScrub.style.left;
    padLine.style.width = playScrub.style.width;
    let top = parseFloat(playScrub.style.top) || 0;
    if (up) {
      /* ROOM TO BREATHE (owner, iPhone, pick B): the bar sits low in the
         toolbar's band, 24px clear of the screen's foot (the swipe-home strip),
         and slim (styles.css, 18px; it still grabs at 44). The line goes in the
         middle of what that leaves between the drawing and the bar, on ONE row:
         two rows sat 21px onto the drawing on every phone but the tallest.
         "long pauses skipped" shows with the speeds, where it explains them.
         The canvas does not move; only the bar and the line do. */
      const a = playScrub.offsetParent.getBoundingClientRect();
      const band = document.getElementById('toolBar').getBoundingClientRect();
      const want = Math.min(band.bottom, innerHeight - 24) - playScrub.offsetHeight - a.top;
      /* REPEAT AT THE BAR'S END: the bar gives up REPEAT_ROOM at its right
         end (Repeat's 34px and 8 between), and the line keeps the band's
         whole width, positionScrub's (app.js): toolbar-wide less 16px a side. */
      const span = band.width - 32, bar = span - REPEAT_ROOM;
      if (Math.abs(want - top) > 0.5 || Math.abs((parseFloat(playScrub.style.width) || 0) - bar) > 0.5) {
        playScrub.style.top = want + 'px';
        playScrub.style.width = bar + 'px';
        return;   // observed: places again
      }
      padLine.style.width = span + 'px';
      barRepeat.style.left = ((parseFloat(playScrub.style.left) || 0) + span - barRepeat.offsetWidth) + 'px';
      barRepeat.style.top = (top + (playScrub.offsetHeight - barRepeat.offsetHeight) / 2) + 'px';
      const rim = canvasWrap.getBoundingClientRect().bottom - a.top;
      const h = padLine.querySelector('.rl-text').offsetHeight;
      padLine.style.top = '';
      padLine.style.bottom = (padLine.parentNode.clientHeight - top + Math.max(4, (top - rim - h) / 2)) + 'px';
    }
    else { padLine.style.bottom = ''; padLine.style.top = (top + playScrub.offsetHeight + 10) + 'px'; }
  };
  new MutationObserver(place).observe(playScrub, { attributes: true, attributeFilter: ['hidden', 'style', 'class'] });
  // In full screen the scrubber and this line travel into the band, and the
  // band's Play is this preview's own: Play, then pause and resume as a tap does.
  if (fullBtn) {
    padFull = SkriblWatchFull.attach({
      wrap: canvasWrap, button: fullBtn, carry: [playScrub, barRepeat, padLine], fit: padFullFit,
      playing: () => playing, paused: () => playPaused,
      play: () => { if (!playing) playBtn.click(); }, pause: pausePlayback, resume: resumePlayback,
      // The band's colours, read from the drawing; a photo is a picture of
      // its own under this canvas, and keeps the scrim.
      canvas: () => canvas,
      photo: () => !!(photoBgImg && photoBgImg.src && photoBgImg.style.display !== 'none'),
    });
  }
}

// THE DRAWING AT THE SIZE OF THE SCREEN while full screen is up. Every layout
// of the canvas asks here first (app.js layoutEditorCanvas), so a rotation or
// a resize keeps it fitted. Uncapped, as the link page's full screen is: past
// the size it was drawn at the lines soften a little, and the mock said so.
function padFullFit(on) {
  if (on) {
    const s = Math.min(canvasWrap.clientWidth / authoredW, canvasWrap.clientHeight / authoredH);
    canvas.style.width = Math.round(authoredW * s) + 'px';
    canvas.style.height = Math.round(authoredH * s) + 'px';
    if (window._skriblSyncPadGrid) window._skriblSyncPadGrid();
    layGrain();   // the paper on the canvas's new box (app.js)
    return;
  }
  layoutEditorCanvas();
  if (playing) positionScrub();
}
window._skriblFullFit = () => { if (!padFull || !padFull.isOn()) return false; padFullFit(true); return true; };

// THE SCRUBBER (lib/replayline.js scrub(), the owner's pick S3): the
// drawing's shape in the bar, the artist's clock in a bubble while dragging,
// fine scrub by sliding up off it, and a sideways drag on the drawing while
// the preview runs. A drag holds the clock (scrubbing) and the release carries
// on from where it was left, in the drawing's time; a paused preview stays
// paused. Each Play builds a new timeline, so the shape and the clock are
// rebuilt when the bar appears.
let padMap = null;
// Where each sitting after the first began, as fractions of this replay (round
// four's A): the breaks in the strip, worked out when the bar appears
// (editor_draft.js sittingStarts, the takes a post's line groups by its rule).
let padSit = null;
if (playScrub && window.SkriblReplayLine) {
  padStrip = SkriblReplayLine.scrub(playScrub, {
    points: () => playTimeline || [], total: () => playTotal, map: () => padMap,
    sittings: () => padSit,
    frac: () => (playTotal ? (playPaused || scrubbing ? lastTargetMs
      : Math.min(playTotal, (performance.now() - playStart) * replayRate)) / playTotal : 0),
    seek: editorSeek,
    start: () => { scrubbing = true; },
    end: () => { scrubbing = false; playStart = performance.now() - lastTargetMs / replayRate; },
  });
  padStrip.drag(canvas, () => playing);
  new MutationObserver(() => {
    if (playScrub.hidden || !playTimeline) return;
    padMap = SkriblReplayLine.clockMap(playTimeline, strokes);
    padSit = typeof sittingStarts === 'function' && playTotal
      ? sittingStarts().map(p => { const e = playTimeline.find(q => q.i >= p); return (e ? e.playT : playTotal) / playTotal; }) : [];
    if (!padSit.length) padSit = null;
    padStrip.reset();
    padStrip.paint(0);
  }).observe(playScrub, { attributes: true, attributeFilter: ['hidden'] });
}


// Published for app.js's record-stop path — the only caller outside this file.
window.SkriblCapture = { commitActiveStroke: commitActiveStroke };

// THE PEN IS HERE. What was drawn while the page was still bringing it (the few lines in the page itself that drew it then,
// _skribl_early_pen.html) is given to the paper now, press by press and at its own times, and a line still under the finger
// goes on. Last of all: everything above has to be listening.
if (window.SkriblEarly) window.SkriblEarly();
