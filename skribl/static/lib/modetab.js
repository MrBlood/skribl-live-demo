/* The mode's word on a tab that sits on the paper (the Pad and Flip).
 *
 * THE OWNER'S IDEA AND PICK (Dec 23, from the mock "PAD and FLIP as a tab on
 * the paper": "I picked b -on the paper"). The word was in a purple box beside
 * the wordmark; it is on a small tab now, in the paper's own colour, standing
 * on the paper's own edge line. The markup is _skribl_mode_tab.html, the look
 * styles.css (THE MODE ON A TAB); this file says where the tab stands and what
 * colour it is, and when it steps aside. One file for both editors.
 *
 * IT ONLY WATCHES. Nothing calls into this file, and it calls into nothing: it
 * reads the frame, the header and the lines of words (toasts) off the page and
 * follows them. So a stroke asks nothing of it, and neither editor's fit knows
 * it is there. It is not in the drawing: not in a picture, a video or a post.
 *
 * WHERE IT STANDS
 *   Its foot is the frame's top edge (no air: "does it have to hover above
 *   canvas so far?"), on whole pixels, so its one-pixel line is one row of the
 *   screen's own pixels on every screen.
 *   On a phone it is PINNED: halfway between the wordmark and the header's
 *   action, read with the header at rest and kept from the first touch on.
 *   The header's own things come and go (the wordmark gives way to the timer
 *   as a line starts, Play arrives, a word is shed for room); a tab that
 *   followed them hopped 40px as the first line began. Until the first touch
 *   the header is still settling (its words take their width, its own fit
 *   runs, a host names its action), and the pin is read again each time it
 *   moves: read once at a fixed moment it was 0.8px off in one face. A new
 *   width of screen (the phone turned) reads it once more.
 *   On anything wider it is centred on the paper.
 *   Always on the frame's straight top edge, clear of its round corners.
 *
 * ITS COLOUR IS THE PAPER'S, read off the page as painted: the ground under a
 * photo or a grain, never a colour from the drawing. Its line is the frame's
 * own ring (its colour as the frame computes it). Its word is slate where
 * slate has 7 to 1 on the ground, else whichever of black and white has more:
 * never under 4.5 to 1.
 *
 * IT STEPS ASIDE (fades, never blinks) for a line of words that lies on its
 * place (the Pad's toast, Flip's chip) and for a pill that does (Draw back's
 * "Drawing back on ...", Draw along's: they stand on the paper's top edge
 * too), and while the paper is under the header (a drawer open on a phone,
 * lib/headerglass.js's over-canvas) or has no straight edge wide enough to
 * stand on. The player (body.player-mode) never shows it (styles.css).
 *
 * TWO TABS, WHERE A DRAWING HAS A BACK (.mode-pair, the Pad's own page; FUTURE.md
 * 6az, the owner's yes to it drawn, Dec 27): the pair stands in the paper's middle
 * on every screen, 28px tall, the two of them one width, so the paper's own tab
 * is the same at either word and can go from one to the other. Each is as wide as
 * its word needs in the face the phone draws: the word lays it out, and only then
 * is its shape cut to it (cut). It is never too wide to show: the way to the words
 * is there on the narrowest paper. A press asks for the other side
 * (window.skriblSide, _skribl_sides.html), and is all this file does about it:
 * the paper is turned over by lib/bloobside.js. And a line of words does not lie on
 * them: it is moved under them (under), where the one tab steps aside for it.
 */
(function (global) {
  'use strict';
  var doc = global.document;
  var tab = doc.getElementById('modeTab');
  if (!tab || !tab.parentNode) return;
  var host = tab.parentNode;
  var frame = host.querySelector('.canvas-wrap, .flip-wrap');
  var header = doc.querySelector('.header');
  if (!frame || !header) return;
  // Flip paints its ground on the page's own canvas; the Pad on its frame.
  var ground = (frame.classList.contains('flip-wrap') && doc.getElementById('pad')) || frame;
  var mark = header.querySelector('.brand, .flip-word');
  var action = doc.getElementById('postBtn');
  var pair = tab.classList.contains('mode-pair') ? [].slice.call(tab.querySelectorAll('.mode-side')) : null;
  var PAPER = [246, 242, 234], SLATE = pair ? [31, 27, 46] : [59, 66, 81];
  var pin = null, pinWidth = 0, shown = false, queued = false, settled = false, touched = false;

  function parts(text) {   // 'rgb(1, 2, 3)' / 'rgba(1 2 3 / .5)' -> [r, g, b, a]
    var m = /rgba?\(([^)]+)\)/.exec(text || '');
    if (!m) return null;
    var p = m[1].split(/[\s,\/]+/).filter(Boolean).map(Number);
    return p.length < 3 || p.some(isNaN) ? null : [p[0], p[1], p[2], p.length > 3 ? p[3] : 1];
  }
  function lin(c) { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }
  function lum(c) { return 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]); }
  function ratio(a, b) { return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05); }
  // The word's ink for a ground: the measure is WCAG's contrast, as painted.
  function inkFor(fill) {
    var L = lum(fill);
    if (ratio(L, lum(SLATE)) >= 7) return 'rgb(' + SLATE.join(', ') + ')';
    return ratio(L, 0) >= ratio(L, 1) ? 'rgb(0, 0, 0)' : 'rgb(255, 255, 255)';
  }
  // The frame's own edge: the inset shadow it wears, on itself (the Pad) or on
  // its ::after (Flip). Its colour, as computed.
  function ring() {
    var own = '';
    try { own = global.getComputedStyle(frame).boxShadow + ', ' + global.getComputedStyle(frame, '::after').boxShadow; } catch (e) { return null; }
    var one = own.split(/,(?![^(]*\))/).filter(function (s) { return /inset/.test(s); })[0];
    var c = one && /rgba?\([^)]+\)/.exec(one);
    return c ? c[0] : null;
  }
  function paint() {
    var fill = parts(global.getComputedStyle(ground).backgroundColor);
    if (!fill || fill[3] === 0) fill = PAPER.concat(1);
    tab.style.setProperty('--tab-fill', 'rgb(' + fill.slice(0, 3).join(', ') + ')');
    tab.style.setProperty('--tab-ink', inkFor(fill));
    var line = ring();
    if (line) tab.style.setProperty('--tab-line', line); else tab.style.removeProperty('--tab-line');
  }

  // A tab w by h: a foot that flares into the paper's edge, a side leaning a little, a round shoulder.
  function shape(w, h) {
    var f = h * .36, s = h * .1, r = h * .4, n = function (v) { return +v.toFixed(2); };
    return 'M0 ' + n(h) + 'C' + [f * .62, h, f, h - f * .3, f + s * .3, h - f].map(n).join(' ') + 'L' + n(f + s * .85) + ' ' + n(r) +
      'C' + [f + s + r * .12, r * .36, f + s + r * .45, 0, f + s + r, 0].map(n).join(' ') + 'H' + n(w - f - s - r) +
      'C' + [w - f - s - r * .45, 0, w - f - s - r * .12, r * .36, w - f - s * .85, r].map(n).join(' ') + 'L' + n(w - f - s * .3) + ' ' + n(h - f) +
      'C' + [w - f, h - f * .3, w - f * .62, h, w, h].map(n).join(' ');
  }
  // EACH LINE IS ONE ROW OF THE SCREEN'S OWN PIXELS, as the paper's edge is (Dec 27: laid on the shape's own top it lay half on one row and half on
  // the next, a soft line over a crisp one). So the shape goes down half a line: its top line is the tab's first row, and its foot lands in the
  // middle of the paper's edge line, which lies just inside the paper. The one you are on is laid over that line, so nothing stands
  // between it and its paper; the other ends above it.
  function cut() {
    pair.forEach(function (b) { b.style.width = ''; });
    var w = Math.ceil(Math.max.apply(null, pair.map(function (b) { return b.getBoundingClientRect().width; })));
    if (!w) return;
    pair.forEach(function (b) {
      b.style.width = w + 'px';
      var h = b.offsetHeight, v = b.querySelector('svg'), at = function (q) { return v.querySelector(q); };
      var e = parseFloat(global.getComputedStyle(at('.ms-line')).strokeWidth) || 1, d = shape(w, h), half = 'translate(0 ' + e / 2 + ')';
      v.setAttribute('viewBox', '0 0 ' + w + ' ' + h); v.setAttribute('width', w); v.setAttribute('height', h);
      at('.ms-body').setAttribute('d', d + 'Z');
      // (Over the paper's own edge and a little more: laid just on it, an iPhone's engine left a sixth of the line showing across the foot, now and then.)
      at('.ms-join').setAttribute('d', d + 'V' + (h + e) + 'H0Z'); at('.ms-join').setAttribute('transform', half);
      at('.ms-line').setAttribute('d', d); at('.ms-line').setAttribute('transform', half);
      at('.ms-light').setAttribute('d', 'M' + h * .75 + ' ' + (Math.round(1.1 / e) + .5) * e + 'H' + (w - h * .75));
      at('.ms-foot').setAttribute('d', 'M0 ' + (h - e / 2) + 'H' + w);
    });
  }

  function atRest() {
    if (!mark || !action || action.hidden || doc.body.classList.contains('recording')) return null;
    var m = mark.getBoundingClientRect(), a = action.getBoundingClientRect();
    return (m.width > 0 && a.width > 0 && a.left > m.right) ? (m.right + a.left) / 2 : null;
  }
  // A line of words lying on the tab's place (the Pad's toast, Flip's chip: there while they `show`), or a
  // pill (Draw back's, Draw along's: there while it is in the page), or THE NAME'S BAR (Dec 23, the tab's
  // first day: the menu's Save opens it under the header, its card ends 12px over the paper on a phone, and
  // the tab, 17 tall, stood 5px into it). OR WHAT HANGS FROM ONE OF THE BAR'S BUTTONS (Dec 27, the two tabs' first
  // day): a desk's watching speeds, whose last three lay under the tabs and could not be pressed; and a hint about a
  // button ("Tap Done when you're finished", at somebody's first line), whose place is that button's.
  function saidOver(left, top, w, h) {
    var says = doc.querySelectorAll('.toast, .da-pill, .name-shell.open, .header .rl-chips:not([hidden]), .skribl-hint--under.in');
    for (var i = 0; i < says.length; i++) {
      var t = says[i];
      if (t.hidden || (t.classList.contains('toast') && !t.classList.contains('show'))) continue;
      var b = t.getBoundingClientRect();
      if (b.width > 0 && b.left < left + w && b.right > left && b.top < top + h && b.bottom > top) return true;
    }
    return false;
  }
  /* THE PAPER LIES ON WHOLE PIXELS, where it can be turned over. In the middle of a phone it may come to lie on half of one (25.5 on an iPhone 17). At rest every
     engine draws it on the nearest; moving, the iPhone's draws it where it is, so the drawing hopped by a third of a pixel as it set out and as it landed
     (Dec 27). ONLY ONCE IT RESTS: before the tabs are first seen, and then when nothing has moved it for a moment, so a drawer that carries it is not
     followed frame by frame; and always the same way from where it would lie by itself, so it comes back to where it was. */
  var calm = 0;
  function rests() {      // (never on its way: a drawer opening beside it carries it, and half a pixel given then was a step back in the glide)
    clearTimeout(calm);
    calm = setTimeout(function () {
      if ([host, frame].some(function (e) { return e.getAnimations && e.getAnimations().length; })) rests(); else if (whole()) again();
    }, 160);
  }
  function whole() {      // (the early fit did it before the first frame: lib/chromefit.js whole)
    return !global.scrollY && global.getComputedStyle(host).transform === 'none' && global.SkriblChromeFit.whole(frame);
  }
  /* OVER THEIR HEAD A FINGER HAS WHAT THE BAR'S BUTTONS LEAVE: a whole finger's 44 where there is the room, and nothing that is a button's own. It was nine
     pixels whatever stood there, and with a tall flip on a phone the foot of Post was Bloob's: a press on it turned the paper over (Dec 27). */
  function reach(top, h) {
    var low = 0;
    [].forEach.call(header.querySelectorAll('button, a[href]'), function (b) {
      var r = b.getBoundingClientRect();
      if (r.width) low = Math.max(low, r.bottom, (r.top + r.bottom) / 2 + 22);
    });
    tab.style.setProperty('--over', Math.max(0, Math.min(44 - h, Math.floor(top - low))) + 'px');
  }
  /* WHAT IS SAID GOES UNDER THE TWO TABS, never on them: they are pressed. Done's own line lay on both for the three seconds it is up, and Bloob could
     not be pressed the moment a drawing was finished (Apple's own iPhone, Dec 27). Here and not where a toast is placed, which is the link page's
     to download too (app.js) and knows no tabs. A hint is said too (Flip's "New here?" lay over half of Bloob on a phone), but for one
     that hangs under its button (saidOver). */
  function under(left, top, w, h) {
    [].forEach.call(doc.querySelectorAll('.toast, .skribl-hint:not(.skribl-hint--under)'), function (t) {
      if (t.hidden) return;
      var cs = global.getComputedStyle(t), b = t.getBoundingClientRect(), y = b.top - new global.DOMMatrixReadOnly(cs.transform).m42;     // (where it stands once it has come in)
      if (b.width > 0 && b.left < left + w && b.right > left && y < top + h + 8 && y + b.height > top) t.style.top = parseFloat(cs.top) + top + h + 8 - y + 'px';
    });
  }
  function place() {
    queued = false;
    if (!settled) return;                                // the header's words have not taken their width yet
    if (tab.hidden) { tab.hidden = false; if (pair) cut(); }      // laid out from here on; unseen until it has its place
    if (pair && !shown) whole();
    else if (pair) rests();
    var f = frame.getBoundingClientRect(), hr = host.getBoundingClientRect();
    var w = tab.offsetWidth, h = tab.offsetHeight;
    var radius = parseFloat(global.getComputedStyle(frame).borderTopLeftRadius) || 0;
    var cx;
    if (!pair && global.matchMedia('(max-width: 640px)').matches) {
      if (!touched || pin === null || pinWidth !== global.innerWidth) {
        var rest = atRest();
        if (rest !== null) { pin = rest; pinWidth = global.innerWidth; }
      }
      // A width the header has not been at rest on yet (the phone turned mid-line): the same share of
      // the way across. Never at rest at all (no wordmark for want of room): by the paper's own corner.
      cx = pin === null ? f.left + radius + w / 2 + 8 : pin * global.innerWidth / pinWidth;
    } else {
      cx = (f.left + f.right) / 2;
    }
    var least = f.left + radius + w / 2, most = f.right - radius - w / 2;
    var left = Math.round((pair ? cx : Math.min(most, Math.max(least, cx))) - w / 2);
    // ITS FOOT IS THE PAPER'S TOP EDGE, WHEREVER THAT IS (Dec 23). It was the nearest whole pixel to it, which
    // is the same place while the paper sits on a whole pixel, as it does at rest. With Tune open on a phone
    // the paper sits on a part of one (its drawer's height is not whole): the tab's foot was rounded off the
    // paper's edge, and when the last of the drawer's fall moved the paper without resizing it, nothing
    // placed the tab again and it stood half a pixel into the paper. So it is laid by the paper's own place
    // in the room they share (below: both are in `host`), and goes where the paper goes.
    var top = f.top - h;
    if (pair) { under(left, top, w, h); reach(top, h); }
    var away = (!pair && most < least) || top < 0 || f.width === 0 || header.classList.contains('over-canvas') || saidOver(left, top, w, h);
    tab.style.left = (left - hr.left - host.clientLeft + host.scrollLeft) + 'px';
    tab.style.top = (top - hr.top - host.clientTop + host.scrollTop) + 'px';
    if (!shown) {
      // Its first place is taken unseen, and it fades in from there: never seen arriving from a corner.
      shown = true;
      tab.classList.add('away');
      if (!away) global.requestAnimationFrame(function () { global.requestAnimationFrame(function () { tab.classList.remove('away'); }); });
      return;
    }
    tab.classList.toggle('away', away);
  }
  function again() { if (!queued) { queued = true; global.requestAnimationFrame(place); } }
  function repaint() { paint(); again(); }

  paint();
  if (typeof global.ResizeObserver !== 'undefined') {
    var ro = new global.ResizeObserver(again);
    ro.observe(frame); ro.observe(host); ro.observe(header);
  }
  // From the first touch on, the pin is kept (the capture phase: before the stroke's own handlers change the bar).
  global.addEventListener('pointerdown', function () { touched = true; }, { capture: true, passive: true, once: true });
  global.addEventListener('resize', function () { if (pair && settled) cut(); again(); });
  global.addEventListener('orientationchange', again);
  // (Read while the paper is on its way, its place and its room's are two moments apart: read again once it rests.)
  doc.addEventListener('transitionend', function (e) { if (/^(transform|left)$/.test(e.propertyName) && e.target.contains(frame)) again(); });
  // (Pressed while somebody writes: the field keeps its focus until the press has been a press. It went first, the keyboard with it, and the tab slid
  // out from under the finger: the iPhone's engine, Dec 27.)
  if (pair) tab.addEventListener('mousedown', function (e) { e.preventDefault(); });
  if (pair) tab.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.mode-side');
    if (b && global.skriblSide) global.skriblSide(b.getAttribute('data-side'));
  });
  if (typeof global.MutationObserver !== 'undefined') {
    // The ground is the frame's style (the Pad) or the canvas's (Flip); the ring follows the frame's class.
    var look = new global.MutationObserver(repaint);
    look.observe(frame, { attributes: true, attributeFilter: ['style', 'class'] });
    if (ground !== frame) look.observe(ground, { attributes: true, attributeFilter: ['style', 'class'] });
    // The theme changes the ring's ink on a dark ground.
    look.observe(doc.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    // (The hints' bubble is one node, made the first time there is something to say: lib/hints.js.)
    var hint = null;
    var moves = new global.MutationObserver(function (seen) {
      if (!hint && (hint = doc.querySelector('.skribl-hint'))) moves.observe(hint, { attributes: true, attributeFilter: ['class', 'hidden'] });
      // WHAT IS SAID IS UNDER THE TWO BEFORE IT IS EVER SEEN. Put there a frame later it stood on them first, and on a busy phone it hopped out from under them, its
      // Undo with it: a press on Undo fell where it had been, which was Bloob, and turned the paper over (Dec 27, a late frame on GitHub's own machine).
      if (pair && shown && seen.some(function (m) { return m.target !== header && m.target !== doc.body; })) { place(); moves.takeRecords(); }      // (what this moved is its own doing)
      again();
    });
    moves.observe(header, { attributes: true, attributeFilter: ['class'] });
    // ...and what opens from the bar and shuts (the watching speeds), wherever in it that is.
    new global.MutationObserver(again).observe(header, { attributes: true, attributeFilter: ['hidden'], subtree: true });
    var says = doc.querySelectorAll('.toast');
    for (var i = 0; i < says.length; i++) moves.observe(says[i], { attributes: true, attributeFilter: ['class', 'hidden'].concat(pair ? 'style' : []) });      // (one said over another is placed anew)
    // A pill is put into the page as it goes up, and taken out as it comes down (its body's own children).
    moves.observe(doc.body, { childList: true });
  }
  // The header's words take their real width once the page's font is in, and its own fit has then had its
  // frame: the pin is read after both, and the tab is not shown before.
  function settle() { global.requestAnimationFrame(function () { global.requestAnimationFrame(function () { settled = true; again(); }); }); }
  var ready = doc.fonts && doc.fonts.ready && typeof doc.fonts.ready.then === 'function' ? doc.fonts.ready : null;
  if (ready) ready.then(settle, settle); else settle();

})(window);
