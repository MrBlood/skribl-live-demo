/* Draw back: somebody's drawing faint under your pen, so you draw with them,
 * never over them (the owner's "All yes", Nov 19, to the Draw back mock;
 * DECISIONS.md, "Draw back, mocked"). A host's composer hands the editor the
 * original (lib/composehost.js underlay, editor_compose.js), and this lays it
 * down.
 *
 * WHERE IT SITS. The canvas takes the original's shape and its ground (the
 * paper it was drawn on, Paper where it named none), so the new strokes sit
 * exactly where the old ones do: on the Pad's dark canvas the faint ink
 * vanished in the mock, which is why it opens on the original's paper. The
 * original is painted on a canvas of its own in the zoom layer, over the
 * drawing and taking no touch, as Draw along's guide is (lib/drawalong.js):
 * it zooms and pans with the drawing, and it is never part of it, never
 * recorded, posted or exported. The host's site joins the two when it posts
 * (the Skribl site's social/drawback.py), from the original as it is stored.
 *
 * HOW IT LOOKS (choice 3): in its own colours, faded, so you see what they
 * drew and always know which line is yours (about 2:1 on its paper against
 * yours, about 15:1). Each stroke is painted whole on a canvas of its own and
 * laid down faded at once, so where a line crosses itself it does not bead.
 * One button, Theirs: faint, full, hidden. A pill under the header says what
 * is happening, in Draw along's pill, until the first stroke; then it folds
 * into its Theirs button alone in the drawing's top-left corner (fold,
 * below).
 *
 * HER PICTURE AND HER MUSIC (the owner's yes, Nov 19: "only let a drawback be
 * on author's background and music"). Her photo lies under the canvas, where
 * the Pad's own photo would (a canvas of its own, never the Pad's photo, so
 * nothing of hers is recorded as his), placed by the player's own rule
 * (lib/photofit.js), at her opacity and blur; and under his lines in the
 * picture the post rests on (paintUnder). Her song is not played here: it
 * plays under both drawings in the posted draw-back, which the site joins.
 *
 * WHAT STEPS ASIDE WHILE DRAWING BACK (the owner's "All yes", Nov 19): the
 * eraser (a draw-back replays as one drawing, so an eraser over her lines
 * would erase them too: "you add, never erase"; Undo still takes back a line
 * of yours) and the background: her paper's colour and the picture and music
 * drawer ("the original reserves the right for a background", the owner's
 * own words), her paper's grain with its colour (the papers, A). Each is dimmed and, tapped, says why in the editor's own
 * toast. The eraser is held at the one switch every way to it goes through
 * (setTool: its button, its key, Tune's), so none slips by.
 *
 * RECOLOR WORKS, ON HIS LINES (the owner's "all yes", Nov 25, to the Recolor
 * While Drawing Back mock; Two Hands' fifth answer: "each person recolours
 * only their own strokes"). It stepped aside too until then. Her lines are
 * on this layer, never among the editor's, so Recolor finds only his; a tap
 * that finds none of his but lands on one of hers says whose it is
 * (tapOnHers, asked by lib/recolor.js as SkriblDrawBack.hers: "That line is
 * Ana's. Recolor changes yours."),
 * and Recolor's lens lays this layer in, faint as shown (under()). The site
 * keeps each hand's recolours to its own lines (social/drawback.py).
 *
 * Pad and Flip: one module. A FLIP, PAGE FOR PAGE (the owner's "all yes",
 * Nov 25, to the Flip Draw Back mock, five answers A): her pages are kept page
 * by page, and the page under the pen is the page Flip is on (page(), which
 * Flip's render() tells); her pages faint under his in the page strip
 * (inkPage, from Flip's tile painter); the editor itself lays her pages, her
 * timing, her shape, paper and picture (a host: window.SkriblDrawBackHost,
 * flip.js), and what would add, move or delete a page, or change her timing,
 * steps aside as the eraser does: dimmed, and saying why (refuse(), asked by
 * every one of Flip's ways in). The Pad, one page, is as it was. */
(function () {
  'use strict';
  var FAINT = 0.32;
  var STATES = [
    { key: 'faint', alpha: FAINT, word: 'Theirs: faint' },
    { key: 'full', alpha: 1, word: 'Theirs: full' },
    { key: 'hidden', alpha: 0, word: 'Theirs: hidden' }
  ];
  var run = null;

  function target() { return document.getElementById('canvas') || document.getElementById('pad'); }
  /* Her strokes, each a list of points, from one page's points. */
  function strokesIn(pts) {
    var out = [], cur = null;
    (pts || []).forEach(function (p) {
      if (!p || typeof p.x !== 'number' || typeof p.y !== 'number') return;
      if (p.start || !cur) { cur = []; out.push(cur); }
      cur.push(p);
    });
    return out;
  }
  /* Her drawing, page by page: a drawing's one page (or, from before pages,
     its points at the top), a Flip's every one. */
  function pagesOf(payload) {
    var fr = payload && Array.isArray(payload.frames) && payload.frames.length ? payload.frames : null;
    if (!fr) return [strokesIn(payload && payload.strokes)];
    return fr.map(function (f, i) {
      return strokesIn((f && f.strokes) || (!i && fr.length === 1 && payload.strokes) || []);
    });
  }
  function strokesOf() { return run ? run.pages[run.page] || [] : []; }
  function photoOf(payload) {
    var f0 = payload && payload.frames && payload.frames[0];
    var ph = (f0 && f0.photo && f0.photo.data) ? f0.photo : (payload && payload.photo && payload.photo.data) ? payload.photo : null;
    return ph && typeof ph.data === 'string' ? ph : null;
  }
  /* Her photo on `ctx`, `w` x `h` pixels, as the player lays it. */
  function lay(ctx, w, h) {
    var ph = run && run.photo, img = run && run.photoImg;
    if (!ph || !img || !img.complete || !img.naturalWidth) return;
    var F = window.SkriblPhotoFit;
    var off = ph.offset || {};
    var r = F ? F.rect(img.naturalWidth, img.naturalHeight, w, h, { fit: ph.fit, zoom: ph.zoom, offX: off.x, offY: off.y })
              : { x: 0, y: 0, w: w, h: h };
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = typeof ph.opacity === 'number' ? Math.max(0, Math.min(1, ph.opacity)) : 1;
    // As soft as it is everywhere else, by the one hand for it (lib/photoblur.js, which both editors load).
    if (ph.blur > 0 && window.SkriblPhotoBlur) window.SkriblPhotoBlur.paint(ctx, img, r, ph.blur, w / run.size.w, w, h);
    else ctx.drawImage(img, r.x, r.y, r.w, r.h);
    ctx.restore();
  }
  function paintPhoto() {
    if (!run || !run.photoCanvas) return;
    var cv = target(), g = run.photoCanvas;
    if (!cv) return;
    var w = cv.offsetWidth, h = cv.offsetHeight, dpr = window.devicePixelRatio || 1;
    g.style.left = cv.offsetLeft + 'px';
    g.style.top = cv.offsetTop + 'px';
    g.style.width = w + 'px';
    g.style.height = h + 'px';
    g.width = Math.max(1, Math.round(w * dpr));
    g.height = Math.max(1, Math.round(h * dpr));
    var c = g.getContext('2d');
    c.clearRect(0, 0, g.width, g.height);
    lay(c, g.width, g.height);
  }

  function groundOf(payload) {
    var f0 = payload && payload.frames && payload.frames[0];
    var c = (f0 && f0.background && f0.background.color) || (payload && payload.background && payload.background.color);
    if (typeof c === 'string' && /^#[0-9a-f]{3}([0-9a-f]{3})?$/i.test(c)) return c;
    return window.SkriblCanvasGround ? window.SkriblCanvasGround.PAPER : '#f6f2ea';
  }
  /* Her paper's grain (the papers, A), where her colour is read: '' for Plain. */
  function grainOf(payload) {
    var f0 = payload && payload.frames && payload.frames[0];
    var g = (f0 && f0.background && f0.background.grain) || (payload && payload.background && payload.background.grain);
    return typeof g === 'string' ? g.slice(0, 24) : '';
  }

  function paint() {
    if (!run) return;
    var cv = target(), g = run.guide;
    if (!cv) return;
    var w = cv.offsetWidth, h = cv.offsetHeight, dpr = window.devicePixelRatio || 1;
    g.style.left = cv.offsetLeft + 'px';
    g.style.top = cv.offsetTop + 'px';
    g.style.width = w + 'px';
    g.style.height = h + 'px';
    var bw = Math.max(1, Math.round(w * dpr)), bh = Math.max(1, Math.round(h * dpr));
    g.width = bw;
    g.height = bh;
    var c = g.getContext('2d');
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.clearRect(0, 0, bw, bh);
    var a = STATES[run.state].alpha;
    if (!a) return;
    // The original, opaque, on a canvas of its own, then laid down at once.
    var o = run.off || (run.off = document.createElement('canvas'));
    o.width = bw;
    o.height = bh;
    var oc = o.getContext('2d');
    if (run.words) lay(oc, bw, bh);      // (words no pen can write are their picture, and as faint as their ink would be: Skribl's bloobink.py)
    ink(oc, (w / run.size.w) * dpr);
    c.globalAlpha = a;
    c.drawImage(o, 0, 0);
    c.globalAlpha = 1;
  }

  /* Her strokes, opaque, at `s` canvas pixels to one of hers (`sy` down,
     where a picture is not her shape: Flip's page tiles), on page `i` (the
     page under the pen when not said). HER PENS ON HER PAPER (the pens on
     the papers, B; FUTURE.md 6ay, M3): a Pencil's line laid whole and then
     through her paper's tooth, an Ink's with its feathers on a thirsty one,
     by lib/grain.js as every player lays them; without it her Pencil rested
     plain in the picture a draw-back rests on. Plain, or the module not
     here, each line as it always was. */
  function ink(ctx, s, i, sy, ex, ey) {
    var page = run.pages[i == null ? run.page : i] || [];
    var G = window.SkriblGrain, grain = run.grain || '', W = run.size.w, H = run.size.h;
    ctx.save();
    ctx.setTransform(s, 0, 0, sy == null ? s : sy, ex || 0, ey || 0);
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    page.forEach(function (st) {
      var pen = grain && G && st[0] ? st[0].pen : null;
      if (pen === 'pencil' && !st[0].erase && G.pencilRun) {
        var laid = false;
        try { laid = G.pencilRun(ctx, grain, W, H, st); } catch (e) {}
        if (laid) return;
      }
      for (var j = 0; j < st.length; j++) {
        var p = st[j], q = j ? st[j - 1] : p, done = false;
        if (p.erase) continue;
        if (pen && G.pen) {
          try { done = G.pen(ctx, grain, W, H, pen, p.color || '#1f1b2e', Math.max(0.6, p.size || 4), q.x, q.y, p.x, p.y); } catch (e) {}
          ctx.lineCap = 'round';
          ctx.lineJoin = 'round';
        }
        if (done) continue;
        ctx.strokeStyle = p.color || '#1f1b2e';
        ctx.lineWidth = Math.max(0.6, p.size || 4);
        ctx.beginPath();
        ctx.moveTo(q.x, q.y);
        ctx.lineTo(p.x + (q === p ? 0.01 : 0), p.y);
        ctx.stroke();
      }
    });
    ctx.restore();
  }

  /* THE PICTURE A DRAW-BACK RESTS ON (editor_post.js buildPreviewCanvas):
     her drawing whole, whatever Theirs is showing, under his lines, as the
     site posts the two (social/drawback.py). Without it the card was his
     lines alone, and the site's join kept no picture at all: a draw-back
     rested as an empty box until played (the owner, Nov 19: "there's no
     image on the drawbacks"). `w`: the drawing's own pixels across. */
  function paintUnder(ctx, w) {
    // A WRAPPING PAPER is the paper alone: the drawing it was drawn over
    // was only a guide, never part of it.
    if (!run || run.paper || !ctx || !w) return false;
    lay(ctx, w, w * run.size.h / run.size.w);
    ink(ctx, w / run.size.w);
    return true;
  }

  /* HER PAGE `i` ON A PICTURE OF HIS (Flip's page tiles, its card, and what
     its Fill floods against): her strokes, opaque on a canvas of their own
     and laid down at `alpha` at once, so a line crossing itself never beads,
     in `ctx`'s own transform (the drawing's units to its pixels). */
  function inkPage(ctx, i, alpha) {
    if (!run || !ctx || !run.pages[i] || !run.pages[i].length || !(alpha > 0)) return false;
    var cv = ctx.canvas, m = ctx.getTransform ? ctx.getTransform() : { a: 1, d: 1, e: 0, f: 0 };
    var o = run.tile || (run.tile = document.createElement('canvas'));
    if (o.width !== cv.width) o.width = cv.width;
    if (o.height !== cv.height) o.height = cv.height;
    var oc = o.getContext('2d');
    oc.setTransform(1, 0, 0, 1, 0, 0);
    oc.clearRect(0, 0, o.width, o.height);
    ink(oc, m.a, i, m.d, m.e, m.f);
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = alpha;
    ctx.drawImage(o, 0, 0);
    ctx.restore();
    return true;
  }

  /* THE PAGE UNDER THE PEN (a Flip's: its render() says which page is on
     screen). Painted again only when it changes. */
  function page(i) {
    if (!run || i === run.page || !(i >= 0 && i < run.pages.length)) return;
    run.page = i;
    paint();
  }

  function place() {
    if (!run) return;
    if (run.folded) { corner(); return; }
    var head = document.querySelector('.header');
    var b = head ? head.getBoundingClientRect().bottom : 0;
    run.pill.style.top = Math.max(8, b + 8) + 'px';
  }

  /* ---- the pill folds at the first stroke ---------------------------------- */
  /* THE OWNER'S B, Nov 24 ("Four Small Picks" 1: "Can we click/toggle the
     theirs icon in upper left"; Nov 23: "the drawing back on someone's
     drawing toast never goes away when drawing back so you can't draw there
     (under it)"). The pill's words say what is happening until the first
     stroke; then it folds into its Theirs button alone, 44px and round, in
     the drawing's top-left corner, where a click or a tap still cycles
     faint, full and hidden. It glides there: the words fade, then the button
     travels and settles round. It lives in the canvas's area, placed from
     the drawing's frame as the play bar is (app.js positionScrub), so it
     rides the page with the drawing; never under the header, never past the
     drawing's foot. Under Reduce Motion it fades out where it was and in
     where it lands. */
  var INSET = 10, CHIP = 44;
  function frameOf() {
    var cv = target();
    // The Pad's frame, or Flip's (its stage holds it, as the Pad's area does).
    var wrap = cv && cv.closest ? cv.closest('.canvas-wrap, .flip-wrap') : null;
    return wrap && wrap.parentNode ? { wrap: wrap, area: wrap.parentNode } : null;
  }
  function corner() {
    var f = run && run.folded && frameOf();
    if (!f) return;
    var a = f.area.getBoundingClientRect(), w = f.wrap.getBoundingClientRect();
    var head = document.querySelector('.header'), hb = head ? head.getBoundingClientRect().bottom : 0;
    var foot = Math.max(w.top + INSET, w.bottom - CHIP - INSET), top = Math.min(Math.max(w.top + INSET, hb + INSET), foot);
    if (run.words && !clear(w, top)) top = foot;
    run.pill.style.left = Math.round(w.left - a.left + INSET) + 'px';
    run.pill.style.top = Math.round(top - a.top) + 'px';
  }
  /* SOMEBODY'S WORDS ARE THERE TO BE READ (a Bloob under the pen: its payload says how long that takes, `reads`; FUTURE.md 6az), so nothing of this
     stays on them: its button goes to the paper's foot, which every Bloob leaves free, where the top corner has a word in it, and the pill, where it
     lies on one, folds by itself once it has been read. */
  function clear(w, top, wide, high) {
    var k = run.size.w / w.width, x0 = INSET * k, x1 = (INSET + (wide || CHIP)) * k, y0 = (top - w.top) * k, y1 = y0 + (high || CHIP) * k;
    if (wide) { x0 = (run.pill.getBoundingClientRect().left - w.left) * k; x1 = x0 + wide * k; }
    return !strokesOf().some(function (st) { return st.some(function (p) { return p.x > x0 && p.x < x1 && p.y > y0 && p.y < y1; }); });
  }
  function aside() {
    var r = run, f = r && r.words && !r.folded && frameOf(), p = f && r.pill.getBoundingClientRect();
    if (!f || clear(f.wrap.getBoundingClientRect(), p.top, p.width, p.height)) return;
    setTimeout(function () { if (run === r && !r.folded) fold(); }, 2600);
  }
  function still() {
    return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }
  function fold() {
    var f = run && !run.folded && frameOf();
    if (!f) return;
    var r = run, p = r.pill, words = p.querySelector('.db-where');
    r.folded = true;
    window.addEventListener('scroll', r.onScroll, { passive: true });
    function land() {
      if (run !== r) return;
      // Where it was, its button at the right end inside the pill's padding,
      // so the glide starts exactly there.
      var from = p.getBoundingClientRect(), pad = getComputedStyle(p).paddingRight;
      p.classList.add('db-folded');
      f.area.appendChild(p);
      corner();
      if (!p.animate) return;
      if (still()) { p.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 160, easing: 'ease' }); return; }
      var to = p.getBoundingClientRect(), a = f.area.getBoundingClientRect();
      p.animate([{ left: (from.left - a.left) + 'px', top: (from.top - a.top) + 'px', width: from.width + 'px',
                   height: from.height + 'px', paddingRight: pad, borderRadius: (from.height / 2) + 'px' },
                 { left: (to.left - a.left) + 'px', top: (to.top - a.top) + 'px', width: to.width + 'px',
                   height: to.height + 'px', paddingRight: '0px', borderRadius: (to.height / 2) + 'px' }],
                { duration: 420, easing: 'cubic-bezier(.37, 0, .63, 1)' });
    }
    if (!p.animate) { land(); return; }
    var out = still() ? p.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 120, easing: 'ease', fill: 'forwards' })
                      : words.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 140, easing: 'ease', fill: 'forwards' });
    out.onfinish = function () { land(); out.cancel(); };
  }

  function say() {
    if (!run) return;
    var st = STATES[run.state];
    var word = run.paper ? st.word.replace('Theirs', 'Your drawing') : st.word;
    run.btn.setAttribute('aria-label', word);
    run.btn.setAttribute('data-state', st.key);
    run.btn.title = word;
    document.body.setAttribute('data-drawback', st.key);
  }

  /* ---- what steps aside --------------------------------------------------- */
  var guarded = false;
  function tell(words, near) {
    if (typeof window.showToast === 'function') window.showToast(words, near || null);
    else if (typeof window.chip === 'function') window.chip(words);
  }
  function hers() { return run && run.own ? 'the original\u2019s' : run && run.first ? run.first + '\u2019s' : 'theirs'; }
  /* A FLIP'S PAGES ARE HERS (answer 1): one of his on each, in her order and
     at her timing. Said as the owner said it, and for her timing, whose. */
  function pagesWords() { return 'Pages can\u2019t be added, moved or deleted while drawing back.'; }
  function timingWords() { return 'The timing is ' + hers() + ' while drawing back.'; }
  function shapeWords() { return 'The shape is ' + hers() + ' while drawing back.'; }
  var ASIDE = [
    { sel: '.bg-swatch[data-bg], .bg-custom-wrap, #grainSeg [data-grain]',      /* (its rainbow whole: a door lies over it, lib/flower.js) */
      words: function () { return 'The background is ' + hers() + '.'; } },
    { sel: '#mediaOpenBtn, #sideTabs [data-drawer="photo"], #sideTabs [data-drawer="music"]', words: function () { return 'The background and music are ' + hers() + '.'; } }
  ];
  /* A FLIP'S PAGES AND TIMING: every way in (its buttons, keys, the \u22ef, a hold
     on a tile, the menu's shape) is a function of Flip's that asks first and
     refuses (flip.js dbHeld), so a door is never only a button; what it says
     is said here, the same way each time. Its buttons are dimmed by
     flip.css. */
  function refuse(kind, near) {
    if (!run) return false;
    tell(kind === 'timing' ? timingWords() : kind === 'shape' ? shapeWords() : pagesWords(), near || null);
    return true;
  }

  /* ---- Recolor, on his lines (the header's RECOLOR WORKS) ------------------ */
  /* Whether one of her lines on the page under the pen lies within `slack` of
     `p` (both in her drawing's units), while her lines show; if so, says
     whose it is, in the editor's own toast. Asked by lib/recolor.js when a
     tap finds none of his (SkriblDrawBack.hers). */
  function tapOnHers(p, slack) {
    if (!run || !p || !STATES[run.state].alpha) return false;
    var page = run.pages[run.page] || [], s = Math.max(0, +slack || 0);
    for (var k = 0; k < page.length; k++) {
      var st = page[k];
      for (var j = 0; j < st.length; j++) {
        var b = st[j], a = j ? st[j - 1] : b;
        if (b.erase || a.erase) continue;
        var dx = b.x - a.x, dy = b.y - a.y, L = dx * dx + dy * dy, t = 0;
        if (L > 0) { t = ((p.x - a.x) * dx + (p.y - a.y) * dy) / L; t = t < 0 ? 0 : t > 1 ? 1 : t; }
        var d = Math.hypot(a.x + t * dx - p.x, a.y + t * dy - p.y) - Math.max(a.size || 1, b.size || 1) / 2;
        if (d <= s) {
          tell(run.own ? 'That line is in the original. Recolor changes your new lines.'
                       : 'That line is ' + (run.first ? run.first + '\u2019s' : 'theirs') + '. Recolor changes yours.');
          return true;
        }
      }
    }
    return false;
  }
  /* Her layer as shown (faint or full), for Recolor's lens; null when hidden
     or not drawing back. */
  function under() {
    return run && STATES[run.state].alpha ? run.guide : null;
  }
  function guard() {
    if (guarded) return;
    guarded = true;
    if (typeof window.setTool === 'function') {
      var real = window.setTool;
      window.setTool = function (t) {
        if (run && !run.paper && t === 'eraser') {
          tell('The eraser is off while drawing back. Undo takes back your last line.',
               document.getElementById('eraserToolBtn'));
          return;
        }
        return real.apply(this, arguments);
      };
    }
    ['click', 'input', 'pointerdown'].forEach(function (type) {
      document.addEventListener(type, function (e) {
        if (!run || run.paper || !e.target || !e.target.closest) return;
        for (var i = 0; i < ASIDE.length; i++) {
          var hit = e.target.closest(ASIDE[i].sel);
          if (!hit) continue;
          e.preventDefault();
          e.stopImmediatePropagation();
          if (type === 'click') tell(ASIDE[i].words(), hit);
          return;
        }
      }, true);
    });
  }

  function stop() {
    if (!run) return;
    if (run.photoCanvas) run.photoCanvas.remove();
    run.guide.remove();
    run.pill.remove();
    document.body.classList.remove('drawback');
    document.body.removeAttribute('data-drawback');
    window.removeEventListener('resize', run.onResize);
    window.removeEventListener('scroll', run.onScroll);
    document.removeEventListener('pointerdown', run.onDown, true);
    document.removeEventListener('pointermove', run.onMove, true);
    document.removeEventListener('pointerup', run.onUp, true);
    document.removeEventListener('pointercancel', run.onUp, true);
    if (run.ro) run.ro.disconnect();
    run = null;
  }

  /* take({ payload, first, own, paper }): `payload` the original, as its
     player is handed it; `first` its maker's first name, for the pill; `own`
     when it is the person's own drawing ("Drawing back on your own drawing");
     `paper` when what is drawn over it is its wrapping paper. */
  function take(o) {
    var payload = o && o.payload;
    var cv = target();
    if (!payload || !cv) return false;
    stop();
    var cs = payload.canvasSize || {};
    var size = (cs.cssWidth && cs.cssHeight) ? { w: +cs.cssWidth, h: +cs.cssHeight } : { w: 816, h: 612 };
    // FLIP LAYS HER PAGES ITSELF (flip.js, the host): one empty page of his
    // for each of hers at her timing, on her shape, her paper and her
    // picture, which its own backdrop paints (so its tiles, its card and its
    // Fill see it too) and its post leaves out (hers stay hers).
    var host = window.SkriblDrawBackHost || null;
    // Her paper is never moved, by the theme or by Watercolor's (lib/canvasground.js).
    if (window.SkriblCanvasGround) window.SkriblCanvasGround.keep();
    if (host && host.lay) host.lay({ payload: payload, size: size, ground: groundOf(payload), grain: grainOf(payload), photo: photoOf(payload) });
    else {
      // Her shape and her paper, before anything is drawn (app.js, editor_draft.js).
      if (typeof establishEditorCanvas === 'function') {
        establishEditorCanvas(size.w, size.h);
        if (typeof layoutEditorCanvas === 'function') layoutEditorCanvas();
        if (window.growBeforePaint) window.growBeforePaint();
        if (window.syncCanvasSeg) window.syncCanvasSeg();
      }
      if (typeof setCanvasGround === 'function') setCanvasGround(groundOf(payload));
      if (typeof setCanvasGrain === 'function') setCanvasGrain(grainOf(payload));
    }
    cv = target();
    var guide = document.createElement('canvas');
    guide.className = 'da-guide db-under';
    guide.setAttribute('aria-hidden', 'true');
    cv.parentNode.insertBefore(guide, cv.nextSibling);
    var first = String((o && o.first) || '').slice(0, 40);
    var pill = document.createElement('div');
    pill.className = 'da-pill db-pill';
    pill.setAttribute('role', 'region');
    pill.setAttribute('aria-label', 'Drawing back');
    var words = document.createElement('span');
    words.className = 'da-where db-where';
    var b = document.createElement('b');
    b.textContent = 'Drawing back';
    words.appendChild(b);
    // On your own drawing: "Drawing back on your own drawing" (the owner,
    // Nov 19: "it's Mr. Blood's drawing (mine)").
    words.appendChild(document.createTextNode(o && o.own ? ' on your own ' + (payload.reads >= 0 ? 'Bloob' : 'drawing') : first ? ' on ' + first + '’s' : ''));
    // A WRAPPING PAPER (Wrap, step 2; lib/drawpaper.js): the paper is drawn
    // over the person's own drawing, faint under the pen, and is never part
    // of it. Its button says whose it is ("Your drawing"), and nothing steps
    // aside: the paper is all theirs, its eraser and its background too.
    if (o && o.paper) { b.textContent = 'Wrapping paper'; words.lastChild.textContent = ' · your drawing is faint under it'; }
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'da-skip db-theirs';
    btn.innerHTML = '<svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true" focusable="false">'
      + '<circle cx="10" cy="10" r="7.25" fill="none" stroke="currentColor" stroke-width="1.8"/>'
      + '<path class="db-half" d="M10 2.75a7.25 7.25 0 0 1 0 14.5z" fill="currentColor"/></svg><span>' + (o && o.paper ? 'Your drawing' : 'Theirs') + '</span>';
    pill.appendChild(words);
    pill.appendChild(btn);
    document.body.appendChild(pill);
    document.body.classList.add('drawback');
    run = { pages: pagesOf(payload), page: 0, size: size, grain: grainOf(payload), guide: guide, pill: pill, btn: btn, state: 0, off: null,
            first: first, own: !!(o && o.own), paper: !!(o && o.paper), words: payload.reads >= 0, folded: false, host: host,
            onResize: function () { place(); paint(); paintPhoto(); }, onScroll: function () { corner(); } };
    // THE FIRST STROKE folds the pill (fold, above): down on the drawing and
    // up after moving, as Draw along counts one (lib/drawalong.js); a pinch
    // that takes the finger away is no stroke.
    var down = null;
    run.onDown = function (e) {
      down = (run && !run.folded && e.isPrimary && e.target === target()) ? { x: e.clientX, y: e.clientY, d: 0 } : null;
    };
    run.onMove = function (e) {
      if (down && e.isPrimary) down.d = Math.max(down.d, Math.abs(e.clientX - down.x) + Math.abs(e.clientY - down.y));
    };
    run.onUp = function (e) {
      var was = down;
      down = null;
      if (was && was.d > 6 && e.type === 'pointerup') fold();
    };
    document.addEventListener('pointerdown', run.onDown, true);
    document.addEventListener('pointermove', run.onMove, true);
    document.addEventListener('pointerup', run.onUp, true);
    document.addEventListener('pointercancel', run.onUp, true);
    // HER PHOTO, under the canvas where the Pad's own would lie (Flip's lies
    // in Flip's own backdrop: the host's).
    var ph = photoOf(payload);
    run.photo = ph;
    if (ph && run.words) {
      run.photoImg = new Image();
      run.photoImg.onload = function () { if (run && run.photo === ph) paint(); };
      run.photoImg.src = ph.data;
    } else if (ph && !host) {
      var pc = document.createElement('canvas');
      pc.className = 'photo-bg-img db-photo';
      pc.setAttribute('aria-hidden', 'true');
      cv.parentNode.insertBefore(pc, cv);
      run.photo = ph;
      run.photoCanvas = pc;
      run.photoImg = new Image();
      run.photoImg.onload = function () { if (run && run.photoCanvas === pc) paintPhoto(); };
      run.photoImg.src = ph.data;
    }
    guard();
    // What the editor says goes under the pill, never over it: lib/drawalong.js keepNotesClear, the one
    // keeper for both pills. THAT FILE COMES ONCE THE PAGE IS UP (since Dec 23, _skribl_vendor.html), and a
    // draw-back begins as its page opens: so it is asked for here BY NAME and waited for. Asked of it only if
    // it happened to be there, the guard found nothing, threw nothing and did nothing, and the eraser's words
    // lay on "Drawing back on Ana's" again (main red after #1488, verify_socialdrawback, both lanes).
    keepNotesClear();
    // If the eraser was in hand, the pen takes over (the Pad's tool, Flip's).
    if (((typeof tool !== 'undefined' && tool === 'eraser') || (typeof flipTool !== 'undefined' && flipTool === 'eraser'))
        && typeof window.setTool === 'function') window.setTool('pen');
    btn.addEventListener('click', function () {
      if (!run) return;
      run.state = (run.state + 1) % STATES.length;
      say();
      paint();
    });
    window.addEventListener('resize', run.onResize);
    // The canvas changes size as the Pad lays itself out (zoom, a phone
    // turned): the original follows it.
    if (window.ResizeObserver) {
      run.ro = new ResizeObserver(function () { paint(); paintPhoto(); place(); });
      run.ro.observe(cv);
      // ...and the folded button its corner, as the drawing's area changes.
      var fa = frameOf();
      if (fa) run.ro.observe(fa.area);
    }
    say();
    place();
    paint();
    aside();
    // Her pages are known now: Flip paints its strip again with them faint
    // under his, and the page it is on under the pen.
    if (host && host.ready) host.ready();
    return true;
  }

  /* THE HOST'S WORDS FOR IT (editor_compose.js, skribl:compose:say): what
     the pill says instead of "Drawing back on Ana’s", `lead` in bold, while
     it has its words (a letter written back: "Writing back to Ana · only
     the two of you see it"). It folds at the first stroke as ever. */
  function words(lead, rest) {
    if (!run) return false;
    var w = run.pill.querySelector('.db-where');
    if (!w) return false;
    w.textContent = '';
    if (lead) {
      var b = document.createElement('b');
      b.textContent = lead;
      w.appendChild(b);
    }
    if (rest) w.appendChild(document.createTextNode(rest));
    run.pill.setAttribute('aria-label', (lead || '') + (rest || ''));
    place();
    return true;
  }

  function keepNotesClear() {
    var keep = function () { if (window.SkriblDrawAlong && window.SkriblDrawAlong.keepNotesClear) window.SkriblDrawAlong.keepNotesClear(); };
    if (window.SkriblDrawAlong) keep();
    else if (typeof window.skriblLoadVendor === 'function') window.skriblLoadVendor('drawalong').then(keep, function () { /* no signal: the notes fall where they fell */ });
  }

  window.SkriblDrawBack = {
    take: take, words: words, stop: stop, paintUnder: paintUnder, page: page, inkPage: inkPage, refuse: refuse, hers: tapOnHers, under: under,
    state: function () {
      return run ? { theirs: STATES[run.state].key, strokes: strokesOf().length, size: run.size, photo: !!run.photo,
                     pages: run.pages.length, page: run.page } : null;
    }
  };
}());
