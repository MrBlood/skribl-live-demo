// Editor-only: the Text tool's Pad side. lib/textwrite.js is the tool (the
// typing sheet, the lettering, the words as strokes, writing them in time),
// shared with Flip; this hands it what only the Pad knows: its canvas, its
// pen, its take clock and its Undo.
//
// WHERE IT STARTS. Text is the fifth kind in Shape's picker (editor_shapes.js).
// With it chosen, a press on the canvas says where the words go and opens
// the sheet (editor_draw.js asks window.SkriblTextTool before anything is
// drawn or a take is armed): nothing is ink, and nothing is recorded, until
// Write it.
//
// WHAT WRITING IS, HERE. The same steps a pen stroke takes: the take arms on
// a blank canvas as the pen's first stroke arms it, one history state is
// pushed so one Undo takes the whole line back, and each stroke is kept by
// commitStrokeWithMirrors -- told to leave Mirror out, because mirrored words
// read backwards. Each point's t is the take clock's when the words began
// plus the time the plan gives it, so the replay writes them at the pace
// they were written. If the words are finished early (any press or key while
// they write), the clock is moved on by what was left, so the next line comes
// after them and the take's times keep running forward.
//
// LOAD ORDER: classic script reading globals app.js and editor_draw.js
// declare (canvas, size, color, recording, startTime, undoStack, drawLine,
// drawDot, penColorFor, commitStrokeWithMirrors). After editor_shapes.js,
// whose shapeKind it reads; out of skribl_player.html.
(function () {
  'use strict';
  if (!window.SkriblText || window.SKRIBL_LETTERS === true) return;

  // TEXT LEAVES THE RECORDER AS IT FOUND IT (the owner: "Shouldn't the editor
  // shut the recorder off once it's written the words?", then "all yes"). A
  // take Write it began, on a blank canvas or a finished take, ends when the
  // words have written themselves out, as Done ends one ("Saved. Play to
  // watch it, or Keep drawing to add more"). A take that was recording before
  // is the person's, and goes on. So does one whose words were hurried along
  // by a press or a key: the person is already at the next thing, often a
  // stroke that same press begins, and a finished take would refuse it.
  let begun = false;

  // TEXT IS ONE OF THE PAD'S DRAWERS (the owner: "Shouldn't text be a
  // drawer? Not a popup?", then yes): joined to the drawers app.js made, so
  // one is open at a time, the page comes to it and goes home after, and
  // another drawer opening closes it (the words with it).
  const drawers = (typeof _padDrawerCtl !== 'undefined') ? _padDrawerCtl : null;
  if (drawers && drawers.add) {
    drawers.add('text', { panel: 'txSheet', onClose: () => window.SkriblText.closed() });
  }

  window.SkriblText.attach({
    canvas: canvas,
    changed: function () { if (typeof scheduleAutosave === 'function') scheduleAutosave(); },
    logical: getCanvasLogicalSize,
    pen: function () { return { color: penColorFor(color), size: size }; },
    paper: function () { return bgColor; },
    begin: function () {
      // As startDraw does for a pen: a blank canvas starts its take. A
      // finished take carries on, as Keep drawing does (app.js addTakePill):
      // Write it is as deliberate as that press. One history state for the
      // whole line.
      if (playing) stopPlayback();
      const was = recording;
      if (finishedRecording && !recording) beginRecording(strokes.length > 0);
      else if (!recording && !hasContent) beginRecording(false);
      begun = !was && recording;
      undoStack.push(makeHistoryState());
      if (undoStack.length > 30) undoStack.shift();
      padFloorKeep();   // a floor under Undo (editor_draw.js)
      undoBtn.disabled = false;
      redoStack = [];
      redoBtn.disabled = true;
      hasContent = true;
      updateClearVisibility();
      updateEmptyHint();
      return recording ? Date.now() - startTime : 0;
    },
    draw: function (pts, from, to) {
      if (from === 0) drawDot(pts[0].x, pts[0].y, pts[0].color, pts[0].size, false);
      for (let i = Math.max(1, from); i <= to; i++) {
        drawLine(pts[i - 1].x, pts[i - 1].y, pts[i].x, pts[i].y, pts[i].color, pts[i].size, false);
      }
    },
    stroke: function (pts, t0) {
      currentStroke = pts.map((p, i) => ({
        x: p.x, y: p.y, color: p.color, size: p.size,
        // (a point that is no start says nothing of it: lib/pointwrite.js)
        t: recording ? t0 + p.t : 0, ...(i === 0 ? { start: true } : {}), erase: false
      }));
      commitStrokeWithMirrors(true);
    },
    end: function (n, ms, hurried) {
      const stop = begun && recording && !hurried;
      begun = false;
      if (stop) endRecordingTake();   // as Done does: Saved, and Keep drawing to add more
      else if (typeof showTakeHint === 'function') showTakeHint();   // the first take says so, once (editor_bar.js)
      if (typeof scheduleAutosave === 'function') scheduleAutosave();
    },
    skip: function (ms) { if (recording) startTime -= ms; },
    say: function (words) { if (typeof showToast === 'function') showToast(words, null); },
    drawer: function (open) {
      if (!drawers || !drawers.add) { document.getElementById('txSheet').hidden = !open; return; }
      if (open) drawers.open('text');
      else if (drawers.isOpen('text')) drawers.open(null);
    },
    dock: function () { return document.getElementById('toolBar'); },
    active: function () { return tool === 'shape' && shapeKind === 'text'; },
  });

  // The badge by a mouse pointer says what a press makes (app.js
  // _SHAPE_GLYPH): for Text, a T. Added here, so the player's copy of app.js
  // carries nothing for a tool it never has.
  if (typeof _SHAPE_GLYPH !== 'undefined') _SHAPE_GLYPH.text = '<path d="M4 4.5h10M9 4.5V15"/>';

  // editor_draw.js asks this before a press draws anything.
  window.SkriblTextTool = {
    wants: function () { return tool === 'shape' && shapeKind === 'text'; },
  };
})();
