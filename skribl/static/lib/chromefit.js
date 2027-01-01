/* The editors' fit when the chrome around the canvas changes size and the
 * window says nothing -- Pad's and Flip's, one watch -- the canvas's row
 * reaching past the column on a wide window (span()), and the shape the canvas
 * starts in (a new drawing's, startShape; a draft's own, noted beside it).
 *
 * WHY. The chrome around the stage changes size without the window changing:
 * on Flip the header's play control widens once there are two pages (2px
 * taller on a phone) and the strip's rows come and go, and each of those left
 * the dock that much past the bottom until the next resize. Flip watched its
 * chrome for that since #289. The Pad re-fit only on the window's resize event,
 * and the owner found what that costs (L3 at 150%, the v327 re-test): "When I
 * switch back to 100% I get 3rd screen shot" -- the drawing stayed the size it
 * had at 150% after Safari's Page Zoom went back to 100%, in a band of empty
 * page. A zoom changed in Settings while Safari sat in the background reached
 * the page with no resize event. Held back here, that event left the Pad at
 * 244px wide at 150% and still 244 at 100%; Flip, watching its chrome, went
 * to 378. Now both watch.
 *
 * WHAT. Only the chrome is observed (the header, the dock, Flip's strip),
 * never the stage, so re-fitting cannot feed back into itself. When any of it
 * changes size, the editor's fit runs on the next frame. A change that moved
 * or resized the canvas is, to everything that tracks the canvas, a resize:
 * the cached rect behind the brush rings and the eyedropper's lens both
 * listen for one. Without it an armed lens stayed where the canvas USED to be
 * (main's CI, after #289). Compared with the last box seen here, not with the
 * box before the fit: the header's growth has already moved the canvas by the
 * time this runs.
 *
 *   SkriblChromeFit.watch({ chrome: [elements], target: canvasEl, fit: fn })
 *
 * Checked in verify_layout: the Pad and Flip each re-fit when the page widens
 * with its resize event held back, and Flip's armed lens follows a header
 * grown by hand.
 */
(function (global) {
  'use strict';

  function watch(opts) {
    if (typeof global.ResizeObserver !== 'function' || !opts || !opts.target) return null;
    var target = opts.target, fit = opts.fit;
    var queued = false, lastBox = null;
    var ro = new global.ResizeObserver(function () {
      if (queued) return;
      queued = true;
      global.requestAnimationFrame(function () {
        queued = false;
        fit();
        var r = target.getBoundingClientRect();
        var box = r.left + ',' + r.top + ',' + r.width + ',' + r.height;
        if (lastBox !== null && box !== lastBox) global.dispatchEvent(new Event('resize'));
        lastBox = box;
      });
    });
    // border-box: padding and borders are height the stage has to give up too.
    (opts.chrome || []).forEach(function (el) { if (el) ro.observe(el, { box: 'border-box' }); });
    return ro;
  }

  /* THE CANVAS'S ROW SPANS THE PAGE (the owner's B, "All yes"). Both editors
   * live in a 720px column; on a wider window the row the canvas sits in (the
   * Pad's .canvas-area, Flip's .flip-stage) reaches out of it to the page's
   * own edges, so the drawing can show as big as the window allows, while the
   * header, the dock and the drawers stay in the column. The reach is
   * measured, half the difference between the page and the column on each
   * side, and the page is the body's box: inside the scrollbar gutters the
   * root keeps, so the row never runs under a scrollbar or past the window.
   * While it reaches, the page wears one surface (styles.css,
   * body.canvas-wide), because the column's edges would cut across the row.
   * Each editor's fit calls this before it measures the room it has.
   *
   *   SkriblChromeFit.span(rowEl)  ->  the px it reaches out on each side
   */
  // The column's own width inside its padding: what the row is without the
  // reach. Which shape a new drawing starts in is picked against this, so it
  // is what it was before the row could reach (the owner's B changes how big
  // a drawing shows, never the drawing).
  function columnWidth(row) {
    var col = row && row.parentElement;
    if (!col) return 0;
    var cs = global.getComputedStyle(col);
    return col.clientWidth - (parseFloat(cs.paddingLeft) || 0) - (parseFloat(cs.paddingRight) || 0);
  }
  // How far the row reaches out on each side, read without moving it: the
  // Pad picks a new drawing's shape against the row it will be before the
  // row reaches (roomOf), because a row reaching while it is still empty
  // grows taller than it will be (on a desk, 949px where it lays out at 700).
  function reach(row) {
    var col = row && row.parentElement, body = global.document.body;
    if (!col || !body) return 0;
    var r = Math.max(0, (body.clientWidth - columnWidth(row)) / 2);
    return r < 0.5 ? 0 : r;
  }
  // The room inside a row's padding: in its column, in the whole row as it
  // will reach, and its height. The Pad's, before its first drawing.
  function roomOf(row) {
    var r = row.getBoundingClientRect(), cs = global.getComputedStyle(row);
    var px = (parseFloat(cs.paddingLeft) || 0) + (parseFloat(cs.paddingRight) || 0), col = columnWidth(row);
    return { col: Math.min(r.width, col) - px, row: col + 2 * reach(row) - px,
             h: r.height - (parseFloat(cs.paddingTop) || 0) - (parseFloat(cs.paddingBottom) || 0) };
  }
  // A NEW DRAWING'S SHAPE, one rule for both editors, each measuring its own
  // room: the preset that shows largest in the column (lib/canvassizes.js
  // bestFor), unless a touch screen is held upright and the square fits at
  // its own size in the whole row; then the square. The owner's A after the
  // tablet mock ("All yes"), then "do Flip on the 12.9 too": an upright
  // iPad's column is just short of the square (696 of its 707), so the Pad
  // started tall on an Air and an 11-inch, and Flip, whose stage is taller
  // there, on a 12.9-inch Pro. A phone (the square never fits), a desk (no
  // finger) and a tablet on its side start as they did. Here and not in
  // app.js, which the link player loads and never needs this from.
  //
  // WHAT THE TWO TABS STOOD IN MAKES A DRAWING BIGGER, NEVER ANOTHER SHAPE
  // (Dec 28; the pill in the bar, sidepill.css). The row kept 34px at its head
  // for them and keeps 8 (a phone's Flip 13), and picked with that in it a new
  // Pad on a 1440 by 789 window started square, 621px across, where it starts
  // 4:3 and shows 828, and a new Flip on a big phone tall, 308 where it is 406:
  // the pick is against the column, and the paper reaches past it. So it is
  // picked as it was, under the 34, and the drawing alone is the bigger for it.
  // A paper with one side had 22 for the small tab that stood on it, and has the
  // same 8 (and 13) since Jan 1: picked under its 22.
  function asItWas(h) {
    var el = global.document.querySelector('.canvas-area, .flip-stage');
    return el ? h - Math.max(0, (el.classList.contains('has-sides') ? 34 : 22) - (parseFloat(global.getComputedStyle(el).paddingTop) || 0)) : h;
  }
  function startShape(col, row, h) {
    var t = global.SkriblCanvasSizes, mm = global.matchMedia;
    h = asItWas(h);
    if (!t || !t.bestFor || !(col > 50 && h > 50)) return null;
    var sq = t.byId && t.byId('square');
    if (sq && row >= sq.w && h >= sq.h && mm && mm('(pointer: coarse) and (orientation: portrait)').matches) return sq;
    return t.bestFor(col, h);
  }
  // THE SHAPE THE PAD STARTS IN (app.js resizeCanvas): a draft's own, noted
  // beside it (below), else a new drawing's for the room its row has. FRESH:
  // a new drawing's, whatever is noted (editor_draft.js, for a draft an older
  // page saved, which holds no size, and whose note may be another drawing's).
  // Here, with the rest of the rule, where the link player never loads it.
  function padShape(row, fresh) {
    /* A shape the page asked for (SKRIBL_SHAPE: a face starts square, the
       Pad's ?compose=1&face=1; or one of its own, { w, h }, a paper for words), before the room's own. */
    var t = global.SkriblCanvasSizes, a = global.SKRIBL_SHAPE, asked = a && a.w ? !fresh && a : a && t && t.byId ? t.byId(a) : null;
    if (asked) return asked;
    var room = roomOf(row);
    return (!fresh && noted('pad')) || startShape(room.col, room.row, room.h);
  }
  function span(row) {
    var body = global.document.body;
    if (!row || !row.parentElement || !body) return 0;
    var r = reach(row);
    var m = r ? -r + 'px' : '';
    if (row.style.marginLeft !== m) { row.style.marginLeft = m; row.style.marginRight = m; }
    body.classList.toggle('canvas-wide', r > 0);
    return r;
  }

  /* THE TABS DOWN A COMPUTER'S SIDE (_skribl_side_tabs.html, lib/sidetabs.js; the owner's own idea, Dec 28): whether there is room for them in this window
   * beside the drawing as it stands, `paper` in its `row` (`off`: how far the two are slid left now), said on <html> with where they go, for sidetabs.css.
   * Here, for the early fit to ask it before anything paints; the drawers ask it again as things change (lib/drawers.js askTabs).
   *   ROOM IS: a computer's window (900 by 520 at least: a phone on its side is not one); the drawing clear of them as it stands; and a drawer beside it with
   * them, the drawing no smaller for it than LEAST of itself. ELSEWHERE EVERYTHING IS AS IT WAS, Photo and music in the row and a drawer with its own tab,
   * beside the drawing where that fits and below it where it does not. So nobody loses a drawer to them, in any window.
   *   ASKED OF WHERE THE TWO ARE LAID OUT, never of where a glide has the paper this moment: asked mid-glide, of a paper still small, a narrow window's
   * drawer closed and the tabs came. And one answer for one window: a pixel's rounding does not take them away as a drawer opens.
   *   WHERE: 10px from the window's own side, which is what the page keeps there for a scrollbar where it keeps it (and a px short of that strip, which cuts
   * off what is painted past it: their own line); and level with the top the paper has in its row when nothing is open over it, so they stand still when Tune
   * opens there, or a name is being changed, and the drawing goes down.
   *   ON WHOLE DOTS OF THE SCREEN, at the scales a Windows screen has (125, 150 and 175%): their right side is put on one, and 64 and a drawer's 392 are whole
   * there, so the sides of both and what joins them are as crisp as at 1x and 2x. (62 wide, as first drawn, the lines went soft at 125%, and one showed between.) */
  var SIDE = { drawer: 392, tabs: 64, air: 10, gap: 16, least: 0.72 }, asked = null;
  function tabs(paper, row, off) {
    var root = global.document.documentElement, W = root.getBoundingClientRect().right, on = false;
    if (global.document.getElementById('sideTabs') && paper && row && paper.offsetWidth) {
      var r = row.getBoundingClientRect(), left = r.left + (off || 0), w = paper.offsetWidth, x = 0;
      for (var e = paper; e && e !== row && row.contains(e); e = e.offsetParent) x += e.offsetLeft;
      var air = Math.max(1, SIDE.air - (global.innerWidth - W)), dots = global.devicePixelRatio || 1, over = (W - air) * dots;
      air += (over - Math.floor(over + 0.01)) / dots;
      var edge = W - air - SIDE.tabs, right = left + x + w;
      on = global.innerWidth >= 900 && global.innerHeight >= 520 && right + SIDE.gap <= edge && edge - SIDE.drawer - 2 * SIDE.gap >= SIDE.least * w;
      var win = global.innerWidth + 'x' + global.innerHeight;
      if (asked && asked.win === win && Math.abs(asked.w - w) <= 2 && Math.abs(asked.right - right) <= 2) on = asked.on;
      asked = { win: win, w: w, right: right, on: on };
      if (on) {
        var top = r.top + (global.pageYOffset || 0) + (parseFloat(global.getComputedStyle(row).paddingTop) || 0);
        for (var s = row.previousElementSibling; s && !s.matches('.header'); s = s.previousElementSibling) if (/^(static|relative)$/.test(global.getComputedStyle(s).position)) top -= s.getBoundingClientRect().height;
        root.style.setProperty('--tabs-r', +air.toFixed(4) + 'px');
        root.style.setProperty('--tabs-top', Math.round(top) + 'px');
      }
    }
    root.classList.toggle('side-tabs-on', on);
    return on;
  }

  /* THE PAPER ON WHOLE PIXELS, where it can be turned over (lib/sidepill.js, THE PAPER LIES ON WHOLE PIXELS, says why): nudged
   * from where it would lie by itself, always the same way, so it comes back to where it was. Here, for the early fit to do it
   * before anything paints: done as the tabs came, a second later on a slow phone, the paper was seen to move half a pixel. */
  function whole(frame) {
    var d = global.devicePixelRatio || 1, u = d % 1 ? d : 1, moved = false;
    ['left', 'top'].forEach(function (s) {
      var had = parseFloat(frame.style[s]) || 0, own = frame.getBoundingClientRect()[s] - had;      // (where it would lie by itself)
      var to = Math.round((Math.ceil(own * u - 0.5) / u - own) * 64) / 64;                         // (a page's own smallest step)
      if (Math.abs(to) < .02) to = 0;
      if (Math.abs(to - had) >= .01) { frame.style[s] = to ? to + 'px' : ''; moved = true; }
    });
    return moved;
  }

  /* A DRAFT'S SHAPE, NOTED BESIDE IT (the calm open, part 2). Each editor
   * notes its drawing's shape beside its draft as it saves it, and drops the
   * note with the draft: the size, Flip's page count, and whether there is
   * ink. It is small enough to read before anything paints, so
   * _skribl_fit_early.html lays a draft you come back to out in its own
   * shape, and the Pad starts in it (app.js resizeCanvas) rather than in a
   * new drawing's shape that the draft replaced a moment later: on a slower
   * phone a frame was drawn between the two (verify_identity). A site's post
   * box and the letter sheet keep no draft, so they start as a new drawing.
   *
   *   SkriblChromeFit.note('pad' | 'flip', { w, h, pages, ink } | null)
   *   SkriblChromeFit.noted('pad' | 'flip')  ->  that shape, or null
   */
  var NOTE = 'skribl.shape.v1.';
  function note(kind, shape) {
    try {
      if (shape) global.localStorage.setItem(NOTE + kind, JSON.stringify(shape));
      else global.localStorage.removeItem(NOTE + kind);
    } catch (e) {}
  }
  /* OVER A HOST'S PAGE the shape of a drawing on its way in (one the host holds,
     or one kept as it was drawn: lib/composehost.js) is said on the frame this
     page is in: data-skribl-coming="707x707x1", its width, height and pages.
     NOT IN THE ADDRESS: one that differs only after its # is not loaded again
     (the editor already there would stay, and never say it is ready), and one
     that differs before it is a step of its own for Back. Another origin's
     frame cannot be read, and the editor starts as a new drawing there. */
  function coming() {
    var f = null, m;
    try { f = global.frameElement; } catch (e) { /* another origin's */ }
    m = f && /^(\d+)x(\d+)x(\d+)$/.exec(f.getAttribute('data-skribl-coming') || '');
    return m && +m[1] && +m[2] && +m[1] <= 4096 && +m[2] <= 4096 ? { w: +m[1], h: +m[2], pages: +m[3], ink: true } : null;
  }
  /* ...and an empty canvas's words are held back until it is in: html.skribl-coming, asked for before anything paints
     (_skribl_fit_early.html) and let go by editor_compose.js when the drawing arrives, or after five seconds. */
  function hold() {
    var c = coming();
    if (c) { global.document.documentElement.classList.add('skribl-coming'); setTimeout(arrived, 5000); }
    return c;
  }
  function arrived() { global.document.documentElement.classList.remove('skribl-coming'); }
  function noted(kind) {
    if (global.SKRIBL_COMPOSE) return coming();
    if (global.SKRIBL_LETTERS) return null;
    var n = null;
    try { n = JSON.parse(global.localStorage.getItem(NOTE + kind) || 'null'); } catch (e) { return null; }
    var px = function (v) { return v === Math.round(v) && v > 0 && v <= 4096; };
    return n && px(n.w) && px(n.h) ? n : null;
  }

  global.SkriblChromeFit = { watch: watch, span: span, SIDE: SIDE, tabs: tabs, whole: whole, columnWidth: columnWidth, reach: reach, roomOf: roomOf, startShape: startShape,
                             padShape: padShape, note: note, noted: noted, coming: coming, hold: hold, arrived: arrived };
})(window);
