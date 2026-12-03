/* WRAPPING PAPER (Wrap, step 2; DECISIONS.md, "Wrap, mocked", answer 2), one
 * module for both editors.
 *
 * The artist wraps the drawing in paper: what shows before Play is the paper
 * over the drawing (or over its wrapped moment, or page), as see-through as
 * they say (0% solid, the exact slider on the Post sheet). The paper is
 * stretched to the drawing's shape. It is never part of the replay, the
 * drawing's own pictures of itself or its file: it lies over the drawing and
 * leaves.
 *
 *   choose(name)     a ready-made paper (Confetti, Stars, Plaid), by name;
 *                    resolves once its picture is there
 *   restore(p, src)  a wrap's paper as stored ({ see, ready }), its picture
 *                    from `src` when it is not a ready-made one (Wrap it
 *                    again: the post's own paper, /s/<id>/paper)
 *   none()           no paper
 *   see(n)           how see-through, 0..100
 *   on()             whether a paper is chosen and its picture is there
 *   over(canvas)     lays the paper over a canvas holding the drawing, in
 *                    place: the editors' picture of what is posted
 *   picture(w, h)    the paper alone at the drawing's shape, a data: URL
 *                    (posted as `wrapPaper`; kept beside the post)
 *   json()           the wrap's `paper` ({ see, ready? }), or null
 *   state()          { name, see } for the sheet
 *
 * The ready-made papers were drawn through the real Pad with the pen
 * (skribl/static/papers/), each one shown to the owner.
 */
(function () {
  'use strict';
  var me = document.currentScript && document.currentScript.src;
  var BASE = me ? me.replace(/lib\/wrappaper\.js(\?.*)?$/, 'papers/') : '/static/skribl/papers/';
  var READY = { confetti: 'Confetti', stars: 'Stars', plaid: 'Plaid' };
  var cur = null;     // { name, img, ready: bool }
  var seeN = 0;

  function load(src) {
    return new Promise(function (res) {
      var img = new Image();
      img.decoding = 'async';
      img.onload = function () { res(img); };
      img.onerror = function () { res(null); };
      img.src = src;
    });
  }
  function choose(name) {
    if (!READY[name]) return Promise.resolve(false);
    var pick = { name: name, img: null, ready: true };
    cur = pick;
    return load(BASE + name + '.webp').then(function (img) {
      if (cur !== pick) return false;
      if (!img) { cur = null; return false; }
      pick.img = img;
      return true;
    });
  }
  function restore(p, src) {
    if (!p || typeof p !== 'object') { cur = null; seeN = 0; return Promise.resolve(false); }
    seeN = Math.max(0, Math.min(100, p.see | 0));
    if (p.ready && READY[p.ready]) return choose(p.ready);
    if (!src) { cur = null; return Promise.resolve(false); }
    var pick = { name: 'yours', img: null, ready: false };
    cur = pick;
    return load(src).then(function (img) {
      if (cur !== pick) return false;
      if (!img) { cur = null; return false; }
      pick.img = img;
      return true;
    });
  }
  function on() { return !!(cur && cur.img); }
  function over(canvas) {
    if (!on() || !canvas) return canvas;
    var c = canvas.getContext('2d');
    c.save();
    c.globalAlpha = 1 - seeN / 100;
    c.imageSmoothingQuality = 'high';
    c.drawImage(cur.img, 0, 0, canvas.width, canvas.height);
    c.restore();
    return canvas;
  }
  function picture(w, h) {
    if (!on() || !(w > 0 && h > 0)) return null;
    // Twice the drawing's size, for a crisp paper on a sharp screen, within
    // 2048px on its long side.
    var k = Math.min(2, 2048 / Math.max(w, h));
    var c = document.createElement('canvas');
    c.width = Math.max(1, Math.round(w * k));
    c.height = Math.max(1, Math.round(h * k));
    var x = c.getContext('2d');
    x.imageSmoothingQuality = 'high';
    x.drawImage(cur.img, 0, 0, c.width, c.height);
    // A JPEG: a paper is opaque, a PNG of a pattern this size can run to
    // megabytes, and the server gives back a PNG or a JPEG (not a WebP).
    return c.toDataURL('image/jpeg', 0.9);
  }
  function json() {
    if (!on()) return null;
    var p = { see: seeN };
    if (cur.ready) p.ready = cur.name;
    return p;
  }

  window.SkriblWrapPaper = {
    READY: READY,
    choose: choose,
    restore: restore,
    none: function () { cur = null; },
    see: function (n) { seeN = Math.max(0, Math.min(100, Math.round(+n) || 0)); },
    on: on,
    over: over,
    picture: picture,
    json: json,
    state: function () { return { name: cur ? cur.name : null, label: cur ? (READY[cur.name] || 'Your paper') : '', see: seeN }; }
  };
})();
