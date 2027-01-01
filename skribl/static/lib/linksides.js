/* THE LINK PAGE'S PAPER, TURNED OVER TO ITS WORDS (FUTURE.md 6az, step 4): /s/<id>, for a drawing with words on its back that whoever opened it
 * may read. Loaded for such a drawing alone (skribl_player.html), before app.js, which knows nothing of it.
 *
 * The tabs, the glide and the words are a post's own (lib/twosides.js, papertabs.css). What is here is this page's: THE CONTROLS UNDER THE PAPER ARE
 * ITS OWN, AND THEY ARE THE SIDE'S THAT IS UP. The drawing's bar, its times and its line go into one box, which gives way to the words' own bar,
 * times and line; and Restart, Play and Loop, pressed with the words up, are pressed for them, before app.js hears of it. The drawing is held and
 * let go by its own Play, as a finger would, so there is one way it plays.
 *
 * ITS WORDS IN FRONT (skribl/bloobs.py front): this page rests on what it is about, so they are laid as soon as they have come, and until then their picture is on the
 * paper (playerFront), never the drawing behind them. Play writes them out, and a name goes to the drawing.
 *
 * In full screen this page's drawing is the whole screen, its ground run out to the edge, and so are its words: the side that was up, with no tabs to
 * stand anywhere. They are there again as it is left.
 *
 * Where a host gives its maker's name (skribl_player.html `signed`), that stands on the paper in the tabs' place (lib/signedname.js), and asks what there
 * is to be seen of the drawing. This page draws its ink alone, over a photo and a paper that are the page's, so the picture is put together here.
 */
(function () {
  'use strict';
  var doc = document, at = function (q) { return doc.querySelector(q); }, id = function (n) { return doc.getElementById('player' + n); };
  var tabs = at('[data-skribl-two], [data-skribl-name], [data-skribl-words]'), wrap = at('.canvas-wrap'), bar = id('Bar'), S = window.SkriblTwoSides;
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
    // (Its bar's own thumb says how far it has come: a drawing watched to its end is signed as one that has ended.)
    state: function () { var b = id('Progress'), t = +b.getAttribute('aria-valuemax') || 1, e = +b.getAttribute('aria-valuenow'); return { state: plays() ? 'playing' : 'paused', kind: tabs.hasAttribute('data-flip') ? 'flip' : 'replay', elapsedMs: e, totalMs: t }; },
    now: function () {
      var ink = doc.getElementById('canvas'), photo = doc.getElementById('photoBgImg'), size = typeof getCanvasLogicalSize === 'function' && getCanvasLogicalSize(), e, c, k;
      if (!size || !(size.width > 0)) return { size: null, picture: null, strokes: [], upto: 0 };      // (app.js comes after this, and the drawing after that)
      k = Math.max(1, Math.min(2, ink.width / size.width));
      e = doc.createElement('canvas'); e.width = Math.round(size.width * k); e.height = Math.round(size.height * k); c = e.getContext('2d');
      c.fillStyle = window.getComputedStyle(wrap).backgroundColor; c.fillRect(0, 0, e.width, e.height);
      if (photo && photo.naturalWidth && photo.style.display !== 'none') {
        k = Math.max(e.width / photo.naturalWidth, e.height / photo.naturalHeight); c.globalAlpha = +window.getComputedStyle(photo).opacity;
        c.drawImage(photo, (e.width - photo.naturalWidth * k) / 2, (e.height - photo.naturalHeight * k) / 2, photo.naturalWidth * k, photo.naturalHeight * k); c.globalAlpha = 1;
      }
      [ink.__water, ink].forEach(function (v) { if (v && v.width > 1 && v.style.display !== 'none') c.drawImage(v, 0, 0, e.width, e.height); });      // (its watercolor's paint is a layer of its own, under the ink)
      return { size: [size.width, size.height], picture: { of: e, x: 0, y: 0, w: e.width, h: e.height }, strokes: typeof strokes === 'undefined' ? [] : strokes, upto: 1 / 0 };
    },
    pause: function () { if (plays()) press(); },
    play: function () { if (!plays()) press(); },
    open: function () {},
    // (For words in front: the drawing is in once its controls can be seen, app.js's own word for it, which comes after this.)
    load: function () { return new Promise(function (ok) { (function look() { if (typeof strokes === 'undefined' || !play.getClientRects().length || window.getComputedStyle(play).visibility === 'hidden' || doc.body.classList.contains('player-pending')) setTimeout(look, 60); else ok(true); })(); }); },
    bare: function () { var p = doc.getElementById('playerFront'); if (p) p.remove(); },
    lost: function () {},
    marks: function () { return []; }
  };
  me.ours = { play: me.play, toggle: press };
  // (The page's photo is a picture of its own: the name on it is told as it comes, as a post's player tells one.)
  var photo = doc.getElementById('photoBgImg');
  if (photo) photo.addEventListener('load', function () { if (me.onphoto) me.onphoto(); });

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
    var b = e.target.closest && e.target.closest('button'), P = words(), T = tabs._two;
    // (Words in front that are still on their way: the press is theirs, kept until they are here, and the drawing under their picture does not stir.)
    if (b && !P && T && T.begin && T.side() === 'bloob' && (b === play || b === again)) T.begin().then(function (q) { if (q) q.play(); });
    else if (!up || !b || !P) return;
    else if (b === play) P.toggle();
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
  (function front(n) {
    if (!tabs._two || !tabs._two.begin) return;
    tabs._two.begin().then(function (p) { if (!p && n < 5) setTimeout(front, 1500 * n, n + 1); });      // (not to be had just now: their picture stands, and they are asked for again)
  })(1);
})();
