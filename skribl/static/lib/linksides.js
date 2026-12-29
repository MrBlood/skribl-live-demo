/* THE LINK PAGE'S PAPER, TURNED OVER TO ITS WORDS (FUTURE.md 6az, step 4): /s/<id>, for a drawing with words on its back that whoever opened it
 * may read. Loaded for such a drawing alone (skribl_player.html), before app.js, which knows nothing of it.
 *
 * The tabs, the glide and the words are a post's own (lib/twosides.js, papertabs.css). What is here is this page's: THE CONTROLS UNDER THE PAPER ARE
 * ITS OWN, AND THEY ARE THE SIDE'S THAT IS UP. The drawing's bar, its times and its line go into one box, which gives way to the words' own bar,
 * times and line; and Restart, Play and Loop, pressed with the words up, are pressed for them, before app.js hears of it. The drawing is held and
 * let go by its own Play, as a finger would, so there is one way it plays.
 *
 * In full screen this page's drawing is the whole screen, its ground run out to the edge, and so are its words: the side that was up, with no tabs to
 * stand anywhere. They are there again as it is left.
 */
(function () {
  'use strict';
  var doc = document, at = function (q) { return doc.querySelector(q); }, id = function (n) { return doc.getElementById('player' + n); };
  var tabs = at('[data-skribl-two]'), wrap = at('.canvas-wrap'), bar = id('Bar'), S = window.SkriblTwoSides;
  var play = id('PlayBtn'), again = id('RestartBtn'), loop = id('LoopBtn'), mute = id('MuteBtn'), leave = id('FullExit');
  if (!tabs || !wrap || !bar || !S || !play) return;

  // The drawing's own, in one box; the three are where they were (it has no box of its own: papertabs.css).
  var line = doc.createElement('div'), own = [id('Progress'), at('.player-time'), id('Line')];
  line.className = 'two-line';
  bar.insertBefore(line, own[0]);
  own.forEach(function (e) { line.appendChild(e); });

  function plays() { return play.getAttribute('aria-label') === 'Pause'; }
  function press() { play.click(); }
  var me = {
    state: function () { return { state: plays() ? 'playing' : 'paused', elapsedMs: 1, totalMs: 1 }; },
    /* What is to be seen of the drawing now, for its lines to be lifted off it (lib/twosides.js, a maker's name): this page draws its ink alone, over a
       photo and a paper of the page's, so its picture is put together here; and which of its lines have come yet is asked of that picture. */
    now: function () {
      if (typeof getCanvasLogicalSize === 'undefined') return { picture: null, size: null, strokes: [], upto: 0 };      // (before app.js, which this is loaded ahead of)
      var cv = doc.getElementById('canvas'), ph = doc.getElementById('photoBgImg'), z = getCanvasLogicalSize(), k = Math.min(2, cv.width / z.width || 1), e = doc.createElement('canvas'), c;
      e.width = Math.round(z.width * k); e.height = Math.round(z.height * k); c = e.getContext('2d');
      c.fillStyle = window.getComputedStyle(wrap).backgroundColor; c.fillRect(0, 0, e.width, e.height);
      if (ph && ph.naturalWidth && ph.style.display !== 'none') { c.globalAlpha = +window.getComputedStyle(ph).opacity; var f = Math.max(e.width / ph.naturalWidth, e.height / ph.naturalHeight); c.drawImage(ph, (e.width - ph.naturalWidth * f) / 2, (e.height - ph.naturalHeight * f) / 2, ph.naturalWidth * f, ph.naturalHeight * f); c.globalAlpha = 1; }
      [].forEach.call(wrap.querySelectorAll('canvas'), function (v) { if (v.width > 1 && !v.closest('.is-words, .skribl-lift') && v.getClientRects().length && (v === cv || /water/i.test(v.id + v.className))) c.drawImage(v, 0, 0, e.width, e.height); });
      return { picture: { of: e, x: 0, y: 0, w: e.width, h: e.height }, size: [z.width, z.height], strokes: typeof strokes === 'undefined' ? [] : strokes, upto: Infinity };
    },
    pause: function () { if (plays()) press(); },
    play: function () { if (!plays()) press(); },
    open: function () {}
  };

  /* ---- The files a post's own words are played with, once they are wanted ---- */
  var had = null;
  function need() {
    return had || (had = Promise.all(tabs.getAttribute('data-files').split(' ').map(function (u) {
      return new Promise(function (ok, no) { var s = doc.createElement('script'); s.src = u; s.onload = ok; s.onerror = function () { s.remove(); no(); }; doc.head.appendChild(s); });
    })).catch(function () { had = null; throw 0; }));
  }

  /* ---- The page's controls, as the words ---- */
  var up = false, drawn = null, held = doc.createElement('template');
  function words() { var w = tabs._two && tabs._two.words(); return w && w.player; }
  held.innerHTML = tabs.getAttribute('data-hold') || '';
  function text(e, t) { if (e && e.textContent !== t) e.textContent = t; }
  function sync() {
    var P = up && words(), on = !!P && P.state().state === 'playing', C = window.SkriblReplayLine, t, c;
    if (!up) return;
    if (play._on !== on) { play._on = on; play.replaceChildren(on ? held.content.firstElementChild.cloneNode(true) : drawn.play.cloneNode(true)); play.setAttribute('aria-label', on ? 'Pause' : 'Play'); }
    [play, again, loop].forEach(function (b) { if (b) b.disabled = !P; });
    if (loop) { loop.classList.toggle('active', !!P && P.looping()); loop.setAttribute('aria-pressed', String(!!P && P.looping())); }
    if (P && C) { t = tabs._two.words().row.querySelectorAll('.player-time > span'); c = P.clock(); text(t[0], C.clock(c.at)); text(t[1], C.clock(c.dur)); }
    requestAnimationFrame(sync);
  }
  // `line` gives way as the paper sets out, and comes back as it does: that is when the controls change hands.
  new MutationObserver(function () {
    if (line.hidden === up) return;
    up = line.hidden;
    if (up) {
      drawn = { play: play.firstElementChild.cloneNode(true), loop: loop && loop.classList.contains('active'), mute: mute && mute.hidden };
      play._on = null;
      if (mute) mute.hidden = true;      // (words have no sound)
      sync();
    } else {
      play.replaceChildren(drawn.play); play.setAttribute('aria-label', 'Play');
      [play, again, loop].forEach(function (b) { if (b) b.disabled = false; });
      if (loop) { loop.classList.toggle('active', drawn.loop); loop.setAttribute('aria-pressed', String(drawn.loop)); }
      if (mute) mute.hidden = drawn.mute;
    }
  }).observe(line, { attributes: true, attributeFilter: ['hidden'] });
  bar.addEventListener('click', function (e) {
    var b = up && e.target.closest && e.target.closest('button'), P = words();
    if (!b || !P) return;
    if (b === play) P.toggle();
    else if (b === again) { P.seek(0); P.play(); }
    else if (b === loop) P.setLoop(!P.looping());
    else return;
    e.stopImmediatePropagation(); e.preventDefault();
  }, true);

  // Whether the drawing is being watched, as a post's box says it of itself; and one wrapped in paper has its tabs once it is opened.
  if (tabs.hasAttribute('data-wrapped')) wrap.classList.add('is-wrapped');
  new MutationObserver(function () {
    wrap.classList.toggle('is-playing', plays());
    if (plays()) wrap.classList.remove('is-wrapped');
  }).observe(play, { attributes: true, attributeFilter: ['aria-label'] });

  S.card(wrap, me, tabs, line, { need: need, stays: leave ? [leave] : [], inside: true });
})();
