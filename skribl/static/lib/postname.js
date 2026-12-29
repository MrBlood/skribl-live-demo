/* THEIR NAME ON THE POST SHEET'S PICTURE, in the corner it will have on the post, and touched, the drawing becomes its words there and goes back: what whoever
 * meets it will see, before it goes (FUTURE.md 6az; the signature). In place of the picture's two tabs, where a host gives the name of whoever is posting
 * (skribl/models.py signed_for). AND HOW THE WORDS COME, picked there: each way a small picture of this drawing and these words, and the one that is
 * pressed is shown on the big one.
 *
 *   SkriblPostName.on(o) -> { show(on) }
 *       o.frame, o.img   the picture's frame, and it;  o.name   the name's own button (_skribl_post.html postNameTpl)
 *       o.keep()    the page's keeper of the words (_skribl_bloob_keep.html);  o.page()   the drawing as a post has it, its first page the one in the picture
 *       o.field     the row that asks how they come (#postComes)
 *   show(on)       the sheet is open, or something on it has changed: with words, and its picture there to put a name on
 */
(function (global) {
  'use strict';
  var doc = global.document;
  function on(o) {
    var frame = o.frame, img = o.img, name = o.name, field = o.field, box = doc.createElement('div'), W = global.SkriblBloobWatch, up = 0, want = 0, going = false, again = false, B = null, page = null, is = '', tiles = field ? [].slice.call(field.querySelectorAll('[data-comes]')) : [];
    box.className = 'post-words'; box.hidden = true; frame.appendChild(box);
    frame.parentNode.insertBefore(name, frame);
    frame.classList.add('is-signed');
    var me = {
      state: function () { return { state: 'idle', kind: 'flip', elapsedMs: 0, totalMs: 1 }; },
      now: function () {
        page = page || o.page();
        var s = page.canvasSize || {}, f = (page.frames || [])[0] || {};
        return { size: s.cssWidth ? [s.cssWidth, s.cssHeight] : null, strokes: f.strokes || [], upto: 1 / 0, picture: img.naturalWidth ? { of: img, x: 0, y: 0, w: img.naturalWidth, h: img.naturalHeight } : null };
      }
    };
    var N = global.SkriblSignedName.on({ el: frame, me: me, name: name, side: function () { return up; }, busy: function () { return going; }, words: function () { return B; } });

    // The words as they will go, laid on the picture: again wherever they, or how they come, have changed.
    function lay() {
      var K = o.keep(), d = K.kept(), of = JSON.stringify([d.text, d.look, K.comes()]);
      return K.ready().then(function () { return N.comes({ comes: K.comes() }); }).then(function () {
        if (B && B.of === of) return B;
        var as = K.written(), L = as && W ? W.lay(as, 0.11) : null, hue = N.laid(L), paper = N.dress();
        if (B && B.on) B.on.off();
        box.hidden = false; box.textContent = ''; box.style.background = 'rgb(' + (hue ? global.SkriblWays[K.comes()].over(1) : paper).join() + ')';
        B = { of: of, box: box, laid: L, as: as, text: d.text, player: { state: me.state }, on: W ? W.on(box, { text: d.text, as: as }, { ink: global.SkriblPaperTabs && global.SkriblPaperTabs.ink(paper), wears: hue }) : null };
        B.view = box.querySelector('.bw-view');
        if (!W) { box.textContent = d.text; }
        box.hidden = !up;
        return B;
      });
    }
    function turn(k) {
      want = k;
      if (N.flying()) return N.turn(k, landed);
      if (going || up === k) return;
      going = true;
      var slow = global.setTimeout(function () { name.setAttribute('aria-busy', 'true'); }, 200);
      (k ? lay() : Promise.resolve()).then(function () {
        global.clearTimeout(slow); name.removeAttribute('aria-busy');
        if (want !== k || !frame.isConnected) { going = false; return next(); }
        box.hidden = false;
        if (k && B.view) B.view.scrollTop = 0;
        N.turn(k, landed);
      });
    }
    function landed(k) { going = false; up = k; N.say(k); box.hidden = !k; next(); }
    // (Another way was picked while one was being shown: back at the drawing, it has its turn.)
    function next() { if (want !== up) turn(want); else if (!up && again) { again = false; if (!name.hidden) turn(1); } }
    // Back to the drawing at once: it is another, or the sheet has been opened again.
    function reset() { want = 0; page = null; again = false; if (going) return; up = 0; box.hidden = true; N.say(0); N.reset(); }
    name.addEventListener('click', function () { turn(want ? 0 : 1); });

    /* ---- How they come ---- */
    function pressed() { var c = o.keep().comes(); tiles.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-comes') === c)); }); if (field) { var h = field.querySelector('[data-hint]'); h.textContent = h.getAttribute('data-' + c); } }
    function pictures() {
      var K = o.keep(), d = K.kept(), of = JSON.stringify([d.text, d.look, img.src.length, img.src.slice(-60)]);
      if (is === of) return;
      is = of;
      K.ready().then(function () {
        var as = K.written();
        if (!as || !W) { field.hidden = true; return; }      // (without how they are written there is nothing to come any way at all)
        N.dress();
        tiles.reduce(function (then, b) {
          return then.then(function () { return N.small(b.getAttribute('data-comes'), as, 104); }).then(function (c) { if (is !== of) return; var at = b.querySelector('.post-comes-pic'); at.textContent = ''; at.appendChild(c); });
        }, Promise.resolve());
      });
    }
    tiles.forEach(function (b) { b.addEventListener('click', function () {
      o.keep().come(b.getAttribute('data-comes')); pressed();
      if (going) { again = true; want = 0; if (N.flying()) N.turn(0, landed); return; }
      // (Shown as it is picked, from the drawing: up already, the paper is the drawing's again first.)
      if (up) { up = 0; want = 0; box.hidden = true; }
      if (!name.hidden) turn(1);
    }); });

    function show(open) {
      var K = o.keep(), any = open && !!(K && K.kept());
      reset();
      name.hidden = !any;
      if (field) field.hidden = !any;
      if (!any) return;
      N.dress(); N.place(); N.shade();
      if (field) { pressed(); if (img.complete) pictures(); }
    }
    img.addEventListener('load', function () { page = null; if (!name.hidden) { N.place(); N.shade(); if (field) pictures(); } });
    if (global.ResizeObserver) new global.ResizeObserver(function () { if (!name.hidden) N.place(); }).observe(frame);
    return { show: show };
  }
  global.SkriblPostName = { on: on };
})(window);
