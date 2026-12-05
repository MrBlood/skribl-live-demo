/* DRAW ON IT: a wrapping paper drawn in the Pad, over the drawing it wraps
 * (Wrap, step 2; DECISIONS.md, "Wrap, mocked", answer 2: "Draw on it, the
 * Pad on the paper with the drawing faint under the pen (lib/drawback.js's
 * faint layer, its corner button "Your drawing": faint, full, hidden)").
 * One module for both editors, and both sides of the frame.
 *
 * THE EDITOR'S SIDE (the Pad's or Flip's Post sheet, lib/postsheet.js):
 *   SkriblDrawPaper.open({ under, from, done })
 *     under   the drawing, as a post carries it: faint under the pen, its
 *             shape and paper the canvas's
 *     from    the paper drawn on, or null for New (+): { drawing } (New, or
 *             one of Yours: its own recording, drawn on further) or
 *             { picture } (a ready-made one: under the pen as the paper's
 *             photo, so drawing on it makes a new paper of yours and leaves
 *             the ready-made one as it was)
 *     done    called with { picture, drawing } when "Use this paper" is
 *             pressed; nothing when it is closed.
 *   It opens the Pad in a layer over the editor (?compose=1&paper=1, the
 *   address the template gives on this script's data-pad), the way a host's
 *   composer opens it (lib/composehost.js), so the paper is a real drawing,
 *   recorded like one, and nothing the editor holds is touched: its drawing,
 *   its draft and its sheet wait under the layer. The Pad there keeps no
 *   draft (compose mode) and posts nothing (it hands the paper back).
 *
 * THE PAD'S SIDE, in the layer (window.SKRIBL_PAPER): a ready-made paper,
 * sent as the frame's `guide`, goes into the photo drawer as a photo picked
 * there does, at its full strength; the drawer stays the person's.
 *
 * Never on the player (verify_player_isolation): the editors load it.
 */
(function (global) {
  'use strict';
  var doc = global.document;

  /* ---- the Pad in the layer ------------------------------------------- */
  if (global.SKRIBL_PAPER) {
    global.addEventListener('message', function (e) {
      if (e.origin !== global.location.origin) return;
      var d = e.data;
      /* THE LAYER HAS GONE (shut(), below): a take "Use this paper" left
         recording, so its header did not change while the layer went
         (app.js), ends now, out of sight, without its "Saved" toast. */
      if (d && d.type === 'skribl:paper:gone') {
        if (typeof recording !== 'undefined' && recording && typeof endRecordingTake === 'function') endRecordingTake(true);
        return;
      }
      if (!d || d.type !== 'skribl:compose:guide' || !d.file) return;
      var input = doc.getElementById('photoInput');
      if (!input) return;
      try {
        var dt = new DataTransfer();
        dt.items.add(d.file instanceof File ? d.file : new File([d.file], 'paper', { type: d.file.type || 'image/webp' }));
        input.files = dt.files;
      } catch (er) { return; }
      input.dispatchEvent(new Event('change', { bubbles: true }));
    });
    return;
  }

  /* ---- the editor's side ---------------------------------------------- */
  var me = doc.currentScript;
  var SRC = (me && me.getAttribute('data-pad')) || '';
  var layer = null, frame = null, host = null, cb = null, back = null;

  function make() {
    if (layer) return;
    layer = doc.createElement('div');
    layer.className = 'drawpaper-layer';
    layer.setAttribute('role', 'dialog');
    layer.setAttribute('aria-modal', 'true');
    layer.setAttribute('aria-label', 'Draw your wrapping paper');
    layer.hidden = true;
    frame = doc.createElement('iframe');
    frame.className = 'drawpaper-frame';
    frame.title = 'Draw your wrapping paper';
    frame.setAttribute('allow', 'clipboard-write');
    layer.appendChild(frame);
    doc.body.appendChild(layer);
    host = global.SkriblComposeHost.create({
      frame: frame,
      src: SRC,
      onDone: function (payload, preview) {
        var f = cb;
        shut();
        if (f && preview) f({ picture: preview, drawing: recordingOf(payload) });
      },
      onCancel: function () { shut(); }
    });
  }
  /* Reduce Motion keeps it still: here rather than in the stylesheet, whose
     Reduce Motion blocks all ship to the player (its byte budget), which
     never has this layer. */
  function still() { return !!(global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches); }
  function shut() {
    cb = null;
    if (!layer || layer.hidden) return;
    layer.style.transition = still() ? 'none' : '';
    layer.classList.remove('is-up');
    var gone = function () {
      layer.hidden = true;
      if (back && back.focus) back.focus();
      back = null;
      try { frame.contentWindow.postMessage({ type: 'skribl:paper:gone' }, global.location.origin); } catch (e) {}
    };
    if (still()) gone();
    else setTimeout(gone, 220);
    doc.documentElement.classList.remove('drawpaper-open');
  }
  /* A ready-made paper's picture, as a file for the Pad's photo drawer. */
  function fileOf(src) {
    return fetch(src).then(function (r) { return r.blob(); })
      .then(function (b) { return new File([b], 'paper', { type: b.type || 'image/webp' }); });
  }
  /* WHAT A PAPER KEEPS OF ITS RECORDING (Dec 4): the drawing as it was
     made, with its photo (a ready-made paper drawn on is one), and nothing
     the Pad made to post it: not its two cards, nor the two pictures a
     draw-back sends (this layer is one: the drawing faint under the pen),
     nor its sound, which a paper never plays. Measured on a New paper,
     those four pictures were 233,252 of its recording's 413,639
     characters, kept in every draft and posted with every paper that draws
     itself (the server keeps none of them either: skribl/wrapping.py
     paper_recording). */
  function recordingOf(p) {
    if (!p || typeof p !== 'object') return null;
    var q = {};
    for (var k in p) if (Object.prototype.hasOwnProperty.call(p, k) && k.indexOf('thumbnail') !== 0 && k !== 'music') q[k] = p[k];
    if (Array.isArray(p.frames)) q.frames = p.frames.map(function (f) {
      var g = {};
      for (var j in f) if (Object.prototype.hasOwnProperty.call(f, j) && j !== 'music') g[j] = f[j];
      return g;
    });
    return q;
  }
  /* The drawing's lines only: its photo and music stay where they are (the
     faint layer draws lines, and the paper goes on its own ground). */
  function lines(p) {
    var q = {};
    for (var k in p) if (Object.prototype.hasOwnProperty.call(p, k) && k !== 'photo' && k !== 'music') q[k] = p[k];
    if (Array.isArray(p.frames)) q.frames = p.frames.map(function (f) {
      var g = {};
      for (var j in f) if (Object.prototype.hasOwnProperty.call(f, j) && j !== 'photo' && j !== 'music') g[j] = f[j];
      return g;
    });
    return q;
  }
  function open(o) {
    if (!SRC || !global.SkriblComposeHost || !o || !o.under) return false;
    make();
    cb = o.done || null;
    back = doc.activeElement;
    var from = o.from || null;
    /* The pill says what this is in two words, whole on a phone beside its
       Your drawing button (the owner's A, Dec 3: "Wrapping paper · your
       dra…" was cut); Your drawing says the rest. */
    host.say({ button: 'Use this paper', lead: 'Wrapping paper' });
    host.underlay({ payload: lines(o.under), own: true, paper: true });
    if (from && from.drawing) host.setPayload(from.drawing, 'pad');
    else if (from && from.picture) fileOf(from.picture).then(function (f) { host.guide(f); }, function () {});
    layer.style.transition = still() ? 'none' : '';
    layer.hidden = false;
    doc.documentElement.classList.add('drawpaper-open');
    // The layer rises (Kind transitions): on the next frame, so it glides.
    global.requestAnimationFrame(function () { layer.classList.add('is-up'); });
    return true;
  }

  global.SkriblDrawPaper = { open: open, close: shut, can: function () { return !!(SRC && global.SkriblComposeHost); } };
})(window);
