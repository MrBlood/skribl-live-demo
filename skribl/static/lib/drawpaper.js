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
 *   KEPT WHILE IT IS DRAWN (lib/composekeep.js, Dec 21), as a drawing over a
 *   page is: closed before Use this paper, or gone with a reload, it is there
 *   when Draw on it is opened again. One for each drawing and what it was
 *   begun on (doorOf): a paper begun for this drawing is never shown for
 *   another. Used, it is the wrap's, and the next one starts blank.
 *
 * THE PAD'S SIDE, in the layer (window.SKRIBL_PAPER): a ready-made paper,
 * sent as the frame's `guide`, goes into the photo drawer as a photo picked
 * there does, at its full strength; the drawer stays the person's.
 *
 * ADD A TUNE (Wrap, step 4; "Wrap, mocked", answer 10: "'Add a tune' opens
 * the editors' own music drawer"), the same layer for the gift's music:
 *   SkriblDrawPaper.tune({ from, done })
 *     from    the tune as it is, for Change ({ data, name, seconds, song?,
 *             start?, end?, tempo? }), or null for Add a tune
 *     done    called with the tune when "Use this tune" is pressed: { data
 *             (the stretch, a WAV data: URL), seconds, name, song (the whole
 *             song, or null), of (its length), start, end, tempo }
 *   It opens the Pad at ?compose=1&tune=1 (data-tune), its music drawer
 *   open and nothing else asked of it: the one music drawer both editors
 *   share, in a page of its own, so the drawing's own music, in the editor
 *   under the layer, is never touched. Nothing drawn there goes with it.
 * The Pad's side (window.SKRIBL_TUNE): the drawer opens as the page does,
 * and Change's tune comes back into it as a draft's song does, its stretch
 * kept (editor_draft.js); editor_post.js useTune hands the tune back.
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

  /* ---- a gift's tune, in the layer ------------------------------------ */
  if (global.SKRIBL_TUNE) {
    /* CHANGE: the tune as it was, back in the music drawer, its stretch kept
       as a draft's song keeps its loop (app.js applyPendingMusicSettings):
       the whole song when it came with it, else the stretch alone. */
    global.SkriblComposeLoad = function (p) {
      var t = p && p.tune, input = doc.getElementById('musicInput');
      var src = t && (typeof t.song === 'string' ? t.song : t.data);
      if (!input || typeof src !== 'string' || src.indexOf('data:audio/') !== 0) return;
      fetch(src).then(function (r) { return r.blob(); }).then(function (b) {
        var whole = typeof t.song === 'string', name = t.name || 'Your tune';
        if (typeof pendingMusicMeta !== 'undefined') pendingMusicMeta = {
          name: name, enabled: true, crossfadeMs: 0, cut: false,
          trimStart: whole ? +t.start || 0 : 0, trimEnd: whole ? +t.end || 0 : +t.seconds || 0,
          tempo: whole && t.tempo ? t.tempo : null };
        var dt = new DataTransfer();
        dt.items.add(new File([b], name, { type: b.type || 'audio/wav' }));
        input.files = dt.files;
        input.dispatchEvent(new Event('change', { bubbles: true }));
      }, function () {});
    };
    /* The music drawer, open as the page is: it is what this layer is for. */
    var up = function () { if (typeof openDrawer === 'function') openDrawer('music'); };
    if (doc.readyState === 'complete') up();
    else global.addEventListener('load', up);
    return;
  }

  /* ---- the editor's side ---------------------------------------------- */
  var me = doc.currentScript;
  /* One layer for each, made the first time it is asked for: Draw on it
     (`paper`) and Add a tune (`tune`). */
  var KINDS = {
    paper: { src: (me && me.getAttribute('data-pad')) || '', label: 'Draw your wrapping paper' },
    tune: { src: (me && me.getAttribute('data-tune')) || '', label: 'Choose your gift\u2019s music' }
  };
  var SRC = KINDS.paper.src;
  var layer = null, frame = null, host = null, cb = null, back = null, kind = null;

  function make(k) {
    var K = KINDS[k];
    kind = k;
    if (K.layer) { layer = K.layer; frame = K.frame; host = K.host; return; }
    layer = K.layer = doc.createElement('div');
    layer.className = 'drawpaper-layer';
    layer.setAttribute('role', 'dialog');
    layer.setAttribute('aria-modal', 'true');
    layer.setAttribute('aria-label', K.label);
    layer.hidden = true;
    frame = K.frame = doc.createElement('iframe');
    frame.className = 'drawpaper-frame';
    frame.title = K.label;
    frame.setAttribute('allow', 'clipboard-write');
    layer.appendChild(frame);
    doc.body.appendChild(layer);
    var H = host = K.host = global.SkriblComposeHost.create({
      frame: frame,
      src: K.src,
      onDone: function (payload, preview) {
        var f = cb;
        if (k === 'tune') {
          // The sheet shows the tune before the layer goes, and says where
          // the focus lands then (Add a tune, which opened it, has gone).
          var to = f && payload && payload.tune && payload.tune.data ? f(payload.tune) : null;
          if (to && to.focus) back = to;
          shut();
          return;
        }
        shut();
        if (f && preview) { f({ picture: preview, drawing: recordingOf(payload) }); H.forget(); }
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
    var L = layer, F = frame, H = host, k = kind;
    var gone = function () {
      L.hidden = true;
      if (back && back.focus) back.focus();
      back = null;
      /* A tune's page goes with its layer: nothing it was playing plays on,
         and the next Add a tune starts afresh (Change brings its tune). */
      if (k === 'tune') { H.clear(); return; }
      try { F.contentWindow.postMessage({ type: 'skribl:paper:gone' }, global.location.origin); } catch (e) {}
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
  /* What a paper is kept as while it is drawn: the drawing it wraps, told by its
     first line as it was put down (the same however long the drawing grows), and
     what the paper was begun on (New, or the paper drawn on). */
  function doorOf(under, from) {
    var f = (under.frames || [])[0] || {}, a = (f.strokes || []).slice(0, 12), h = 5381;
    var on = from ? from.picture || '' : '';
    var t = a.map(function (p) { return [p.x, p.y, p.t].join(','); }).join(';') + '|' + on.length + on.slice(-200);
    for (var i = 0; i < t.length; i++) h = (h * 33 ^ t.charCodeAt(i)) >>> 0;
    return 'paper/' + h.toString(36);
  }
  function open(o) {
    if (!SRC || !global.SkriblComposeHost || !o || !o.under) return false;
    make('paper');
    cb = o.done || null;
    back = doc.activeElement;
    var from = o.from || null, door = doorOf(o.under, from), begun = null;
    host.keep(door);
    try { begun = global.localStorage.getItem('skribl_kept:' + door + '/pad'); } catch (e) { /* none kept */ }
    /* The pill says what this is in two words, whole on a phone beside its
       Your drawing button (the owner's A, Dec 3: "Wrapping paper · your
       dra…" was cut); Your drawing says the rest. */
    host.say({ button: 'Use this paper', lead: 'Wrapping paper' });
    host.underlay({ payload: lines(o.under), own: true, paper: true });
    if (from && from.drawing) host.setPayload(from.drawing, 'pad');
    // ...its picture under the pen, unless what was begun on it is coming back with it.
    else if (from && from.picture && !begun) fileOf(from.picture).then(function (f) { host.guide(f); }, function () {});
    layer.style.transition = still() ? 'none' : '';
    layer.hidden = false;
    doc.documentElement.classList.add('drawpaper-open');
    // The layer rises (Kind transitions): on the next frame, so it glides.
    global.requestAnimationFrame(function () { layer.classList.add('is-up'); });
    return true;
  }
  /* ADD A TUNE, OR CHANGE IT: the Pad's music drawer in the layer. What the
     music is for is the page's own heading there (skribl_editor.html, A
     GIFT'S TUNE), not a pill: that page has no canvas for one to float over,
     and it scrolls. */
  function tune(o) {
    if (!KINDS.tune.src || !global.SkriblComposeHost || !o) return false;
    make('tune');
    cb = o.done || null;
    back = doc.activeElement;
    host.clear();
    host.say({ button: 'Use this tune' });
    host.setPayload(o.from && o.from.data ? { tune: o.from } : null, 'pad');
    host.open();
    layer.style.transition = still() ? 'none' : '';
    layer.hidden = false;
    doc.documentElement.classList.add('drawpaper-open');
    global.requestAnimationFrame(function () { layer.classList.add('is-up'); });
    return true;
  }

  global.SkriblDrawPaper = { open: open, tune: tune, close: shut,
    can: function () { return !!(SRC && global.SkriblComposeHost); },
    canTune: function () { return !!(KINDS.tune.src && global.SkriblComposeHost); } };
})(window);
