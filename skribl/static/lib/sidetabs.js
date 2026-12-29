/* TABS DOWN A COMPUTER'S SIDE -- the Pad's and Flip's (FUTURE.md 6bl; the owner's own idea, Dec 28: "tabs on the side to open the drawers so you can click
 * pen or media or text, etc with ease", and their yes to the mock). Text was behind Shape, two presses in the Pad and three in Flip; Photo and Music shared a
 * button and a switch. A press each now, on tabs that never move.
 *
 * ONE PLACE FOR EACH JOB. A tab opens the very drawer its button in the row did, through the editor's own machine (lib/drawers.js), and Text the way its own
 * picker starts it. Photo and music's button leaves the row where they stand, on the words' side Style, Size and Ink do, and in a window with no room for them
 * all of it is where it was (lib/chromefit.js tabs says where there is room; sidetabs.css does the rest).
 *
 * A DRAWER STAYS OPEN WHILE YOU DRAW (the owner, Dec 17), so what puts one away is its own tab, pressed again.
 *
 * ONE PIECE WITH THE DRAWER (sidetabs.css): how tall it is now is told here as it changes, since a drawer's tiles open and shut: past the tabs' foot its
 * corner is its own, and short of it theirs is.
 *
 * A MOUSE THROWN AT THE EDGE LANDS: between them and the window's side the page keeps a strip for a scrollbar, and a press there is on the tab beside it.
 *
 *   SkriblSideTabs.attach({ ctl })    the editor's machine, once it has said side() */
(function (global) {
  'use strict';
  var doc = global.document, el = doc.getElementById('sideTabs');
  if (!el) return;
  var root = doc.documentElement, tabs = [].slice.call(el.querySelectorAll('.sd-tab')), ctl = null, box = null, seen = null;

  function shown() { return root.classList.contains('side-tabs-on'); }
  function named(name) { return tabs.filter(function (t) { return t.getAttribute('data-drawer') === name; })[0] || null; }

  // The drawer beside, its height against theirs.
  function measure() {
    if (!box) return;
    var h = box.offsetHeight, own = el.offsetHeight;
    el.style.setProperty('--sd-join', Math.min(h, own) + 'px');
    root.style.setProperty('--sd-foot', h > own ? '16px' : '0px');
    el.classList.toggle('is-short', h >= own);
  }
  function told(s) {
    var t = s.name && named(s.name), was = el.classList.contains('has-open');
    tabs.forEach(function (x) { x.setAttribute('aria-expanded', String(x === t)); });
    // (From one drawer to another the tile glides; from none, it is where it is wanted.)
    el.classList.toggle('sd-glide', !!(t && was));
    if (t) el.style.setProperty('--sd-at', String([].indexOf.call(t.parentNode.children, t)));
    el.classList.toggle('has-open', !!t);
    if (s.box !== box) {
      if (seen && box) seen.unobserve(box);
      box = s.tabs ? s.box : null;
      if (seen && box) seen.observe(box);
    }
    el.classList.toggle('is-out', !!box);
    measure();
  }

  function press(t) {
    var name = t.getAttribute('data-drawer');
    if (ctl.isOpen(name)) { ctl.open(null); return; }
    // Text is begun as its own picker begins it: the tool in the hand, its words' place on the paper, and its drawer.
    var text = doc.querySelector('#shapeSeg [data-shape="text"]');
    if (name === 'text' && text) { text.click(); return; }
    // AND PEN PUTS THE PEN IN THE HAND, as its button in the row does, where what is there does not draw with the pen's own ink: with Text there, or the
    // eraser, the next press on the paper wrote or rubbed out. A shape's line and Fill are the pen's color, so whoever only wants another goes on with them.
    if (name === 'draw') {
      var on = doc.querySelector('#toolGroup > .tool-btn.active'), kind = on && on.getAttribute('data-tool'), pen = doc.getElementById('penToolBtn');
      if (pen && kind && kind !== 'pen' && kind !== 'fill' && !(kind === 'shape' && !(text && text.classList.contains('active')))) pen.click();
    }
    ctl.open(name);
  }
  // The tab level with a press in the strip by the window's side, or null. (The strip is the page's own ground: the root where a scrollbar's room is kept,
  // and whatever row of the page reaches there where none is, as on a tablet.)
  function level(e) {
    if (e.clientX < global.innerWidth - 16 || !shown() || (e.target !== root && e.target.closest && e.target.closest('button, a, input, canvas, .side-tabs, [role="dialog"], [role="region"]'))) return null;
    var r = el.getBoundingClientRect();
    if (e.clientX < r.right || e.clientY < r.top || e.clientY > r.bottom) return null;
    return tabs.filter(function (t) { var b = t.getBoundingClientRect(); return getComputedStyle(t.parentNode).visibility !== 'hidden' && e.clientY >= b.top - 1 && e.clientY <= b.bottom + 1; })[0] || null;
  }

  // Their dots are the ones Photo's and Music's own tabs have: a file there, or one that wants picking again.
  function mirror(out) {
    var src = doc.getElementById(out.getAttribute('data-mirrors'));
    if (!src) return;
    var go = function () { out.hidden = src.hidden; out.classList.toggle('pending', src.classList.contains('pending')); };
    new MutationObserver(go).observe(src, { attributes: true, attributeFilter: ['hidden', 'class'] });
    go();
  }
  // The words' side comes after the page: its icons are its row's own.
  function icons() {
    [['blstyle', 'blStyleBtn'], ['blsize', 'blSizeBtn'], ['blink', 'blInkBtn']].forEach(function (p) {
      var t = named(p[0]), b = doc.getElementById(p[1]), svg = b && b.querySelector('svg');
      if (t && svg && !t.querySelector('svg')) t.insertBefore(svg.cloneNode(true), t.firstChild);
    });
  }

  function attach(o) {
    if (ctl || !o || !o.ctl || !o.ctl.watch) return;
    ctl = o.ctl;
    if (global.ResizeObserver) { seen = new ResizeObserver(measure); seen.observe(el); }      // (themselves too: three tabs are shorter than four, and come to it by a glide)
    ctl.watch(told);
    el.addEventListener('click', function (e) { var t = e.target.closest('.sd-tab'); if (t) press(t); });
    // (A press on the words' side leaves the caret in the words, as one on their own tools does: Style, picked in the middle of a line, and typed on.)
    el.addEventListener('mousedown', function (e) { var a = doc.activeElement; if (a && a.tagName === 'TEXTAREA' && doc.body.classList.contains('on-bloob')) e.preventDefault(); });
    // (As the tab's own click, so what holds a tab back hears it: a draw-back's Photo and Music, lib/drawback.js.)
    doc.addEventListener('click', function (e) { var t = level(e); if (t) t.click(); });
    // (And the hand says so there, as it does on the tab.)
    root.addEventListener('pointermove', function (e) { var on = !!level(e); if (on !== (root.style.cursor === 'pointer')) root.style.cursor = on ? 'pointer' : ''; }, { passive: true });
    [].forEach.call(el.querySelectorAll('[data-mirrors]'), mirror);
    new MutationObserver(function () { if (doc.body.classList.contains('on-bloob')) icons(); }).observe(doc.body, { attributes: true, attributeFilter: ['class'] });
    // (A press from before this file came, once the rest of the page's have: Text's is one of them.)
    if (el.sdEarly) { var go = function () { var t = el.sdEarly; el.sdEarly = null; if (t) press(t); }; if (doc.readyState === 'loading' || doc.readyState === 'interactive') doc.addEventListener('DOMContentLoaded', go, { once: true }); else go(); }
  }
  global.SkriblSideTabs = { attach: attach };
})(window);
