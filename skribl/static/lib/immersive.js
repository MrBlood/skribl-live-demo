/* Full size on the devices that have a Fullscreen API, and on the one that does not.
 *
 * THE BUG THIS EXISTS FOR. Owner, twice, from an iPhone: "i am not seeing full
 * screen on gallery or library on iphone". Both surfaces were correct and both
 * were useless there. iOS Safari implements the Fullscreen API for `<video>`
 * and for nothing else, so `document.fullscreenEnabled` is false on the phone,
 * and both pages do the right thing with that answer -- they hide the control,
 * on the standing rule that a button which cannot work should not be on screen.
 * The result is that the one device where a drawing is smallest is the one
 * device with no way to make it bigger.
 *
 * THE FALLBACK IS A CSS STATE, NOT A POLYFILL. `.is-immersive-page` pins the
 * element over the viewport and locks the page behind it. That is not the same
 * thing as full screen -- the browser chrome stays, and it cannot be, because
 * no API can take it away -- but it is the whole of what the person wanted: the
 * drawing, as big as this screen goes.
 *
 * WHY NOT ALWAYS THE CSS STATE. Real full screen is better where it exists: no
 * URL bar, no notification shade, and the OS knows the app is presenting. The
 * API is tried first and the class is what happens when it is absent or the
 * request is refused (a rejected promise, which Safari also does when the
 * gesture is not trusted).
 *
 * WHAT IT DOES NOT DO. It does not touch the thing inside the element. Callers
 * get one `onChange(on)` and decide for themselves what going big means for
 * their own content -- the gallery plays the drawing and swaps the component
 * into `is-immersive`, the profile's stage does something else. Page says WHEN,
 * component says WHAT: the division verify_inline's gate exists to keep.
 */
(function (global) {
  'use strict';

  var doc = global.document;
  var LOCK = 'skribl-immersive';
  var ON = 'is-immersive-page';

  function fsEl() {
    return doc.fullscreenElement || doc.webkitFullscreenElement || null;
  }

  /* Whether the REAL thing is available for this element. Both halves matter:
   * a browser can expose requestFullscreen on the element and still answer
   * false to fullscreenEnabled (an iframe without allow="fullscreen" is the
   * usual case), and taking either as sufficient calls a method that throws. */
  function apiFor(el) {
    var req = el.requestFullscreen || el.webkitRequestFullscreen;
    return (doc.fullscreenEnabled || doc.webkitFullscreenEnabled) && req ? req : null;
  }

  /* The scroll lock goes on <html> AND <body>. iOS Safari honours it on one or
   * the other depending on which is the scrolling element, and a page that
   * still scrolls behind a fixed overlay is how you end up looking at a
   * drawing with somebody else's post sliding past underneath it. */
  function lock(on) { doc.documentElement.classList.toggle(LOCK, on); }

  function attach(el, opts) {
    opts = opts || {};
    var onChange = opts.onChange || function () {};
    var usingClass = false, said = false;

    function on() { return fsEl() === el || usingClass; }

    /* Only a change is news. Every full screen on the page fires the same
     * fullscreenchange, so the editors' watch heard the page itself go full
     * screen (lib/drawfull.js) as its own leaving, and handed focus to its
     * button. It is also why a fullscreenchange while the stand-in is on says
     * nothing: on() is already true, and was said. One handler for both
     * spellings and both mechanisms, so a caller never has to know which one
     * got used. */
    function report() {
      /* ANYTHING FULL SCREEN, said on <html> as `skribl-fullscreen`: styles.css
       * drops the scrollbar gutter then. It was `html:has(:fullscreen)`, and a
       * :has() at the top of the page is checked again on every style pass
       * (lib/opensurfaces.js has the cost). Said here rather than by a listener
       * of its own because every full screen on these pages comes through an
       * attach(), and the player's JavaScript has a byte ratchet
       * (verify_player_isolation). The event comes before the frame that shows
       * the change is drawn, so the class is never a frame late. */
      doc.documentElement.classList.toggle('skribl-fullscreen', !!fsEl());
      var now = on();
      if (now === said) return;
      said = now;
      try { onChange(now); } catch (e) {}
    }

    function openClass() {
      usingClass = true;
      el.classList.add(ON);
      lock(true);
      doc.addEventListener('keydown', esc, true);
      report();
    }

    function closeClass() {
      usingClass = false;
      el.classList.remove(ON);
      lock(false);
      doc.removeEventListener('keydown', esc, true);
      report();
    }

    /* Escape leaves, because the browser is not going to do it for us here.
     * With the real API this handler is not installed at all -- the browser
     * owns the key then, and two handlers would fight over one press. */
    function esc(e) {
      if (e.key === 'Escape' || e.keyCode === 27) { e.preventDefault(); closeClass(); }
    }

    function open() {
      var req = apiFor(el);
      if (!req) { openClass(); return; }
      var p;
      try { p = req.call(el); } catch (e) { openClass(); return; }
      /* A REFUSAL IS NOT AN ERROR TO SWALLOW, it is the fallback's cue. Safari
       * rejects when the gesture is not trusted; a rejected promise left alone
       * is a button that does nothing at all. */
      if (p && p.catch) p.catch(function () { openClass(); });
    }

    function close() {
      if (usingClass) { closeClass(); return; }
      if (fsEl()) {
        var ex = doc.exitFullscreen || doc.webkitExitFullscreen;
        if (ex) { try { ex.call(doc); } catch (e) {} }
      }
    }

    doc.addEventListener('fullscreenchange', report);
    doc.addEventListener('webkitfullscreenchange', report);

    return {
      toggle: function () { if (on()) close(); else open(); },
      close: close,
      isOn: on,
      /* True when going big means the REAL thing here. The pages use it for
       * wording, not for whether to show their control -- there is always a
       * way to go big now, which is the entire point of this module. The one
       * exception is lib/drawfull.js, whose element is the page itself: the
       * stand-in pins an element over the page, which means nothing there. */
      isNative: function () { return !!apiFor(el); }
    };
  }

  /* WHAT STANDS ROUND A DRAWING THAT HAS THE WHOLE SCREEN (the quiet player, lib/ownink.js and ownink.css;
   * the owner, Jan 1: "I like the quiet player."). Its files are named on this script's own tag (data-wears,
   * data-wears-css) and come once a page is whole and idle (below), so no page's first open carries them.
   * Until they are here the band is held back, for a second at most; and where they are not to be had it
   * is there as it was before there was a quiet one, and does all it did.
   *   dress(wrap, bar, { exit, who, canvas, photo }) -> { start, read, stop }      (stop says whether the focus was in it)
   *   warm()   ask for the files now: somebody is about to */
  var ME = doc.currentScript, NAMED = ME && ME.dataset || {}, coming = null;
  function one(tag, src) {
    return new Promise(function (ok, no) {
      var e = doc.createElement(tag);
      if (tag === 'link') { e.rel = 'stylesheet'; e.href = src; } else e.src = src;
      e.onload = ok; e.onerror = no;
      doc.head.appendChild(e);
    });
  }
  function warm() {
    if (!NAMED.wears) return Promise.reject();
    return coming || (coming = Promise.all(NAMED.wearsCss.split(' ').map(function (s) { return one('link', s); }).concat(NAMED.wears.split(' ').map(function (s) { return one('script', s); })))
      .catch(function (e) { coming = null; throw e; }));
  }
  function dress(wrap, bar, o) {
    var on = false, worn = null;
    function back(h) { [bar, o.exit, o.who].forEach(function (e) { if (e) { e.style.opacity = h; e.style.transition = h && 'none'; } }); }      // (away at once, and it may glide back)
    return {
      start: function () {
        on = true;
        back('0');
        var late = setTimeout(function () { late = 0; back(''); }, 1000);
        function shown() { if (late) { clearTimeout(late); back(''); } }
        warm().then(function () { if (on && late) worn = global.SkriblOwnInk.wear(wrap, bar, o); shown(); }).catch(shown);
      },
      read: function () { if (worn) worn.read(); },
      stop: function () { var w = worn; on = false; worn = null; back(''); return !!(w && w.off()); }
    };
  }

  /* A POST'S LINE, QUIET (lib/quietline.js, named with the others; the owner, Jan 2: "Player looks better calmer I think"), where a page asks for it:
   * skribl_full_assets(quiet=true). Each line is worn as it first opens (the player asks `dress`, and is asked to open it once it is here), or at once where
   * it is open from the start, its room kept for it till then (postfull.css). Where it is not to be had the line is there as it was, and so it is where it has
   * not come in four seconds: the drawing plays meanwhile, and nothing else of it is missing. */
  function line(me) {
    var l = me && (me.el._line || me.el.nextElementSibling), late, asked;
    if (!l || me.line || !l.classList.contains('skribl-inline-line')) return;
    me.line = l;
    // (This came so late itself that the line is there as it was, by postfull.css: it stays so, and nothing is changed under somebody's hand.)
    if (kept && l.hasAttribute('data-open') && getComputedStyle(l).visibility === 'visible') { l.classList.add('is-plain'); return; }
    function get(now) {
      if (!asked) warm().then(function () { if (late) { global.SkriblQuietLine.wear(me); opens(); } }).catch(plain);
      late = late || setTimeout(plain, 4000);
      asked = 1;
      function opens() { clearTimeout(late); late = 0; me.dress = 0; me.open(!now); }
      function plain() { if (late) { l.classList.add('is-plain'); opens(); } }
      return 1;
    }
    if (l.classList.contains('is-waiting')) { me.dress = get; return; }
    // (As it comes near, and so never before the page has been seen: an iPhone shows nothing of it while a sheet is on its way.)
    var io = new IntersectionObserver(function (e) { if (e[e.length - 1].isIntersecting) { io.disconnect(); get(); } }, { rootMargin: '100%' });
    io.observe(l);
  }
  var SI = global.SkriblInline, H = doc.documentElement.classList, kept = H.contains('skribl-quiet');      // (`kept`: the page has had the room for it from its first paint)
  if ('quiet' in NAMED && SI) {
    SI.players().forEach(line);
    H.add('skribl-quiet', 'skribl-dresses');
    ['mount', 'attach'].forEach(function (k) { var f = SI[k]; SI[k] = function () { var r = f.apply(SI, arguments); [].concat(r || []).forEach(line); return r; }; });      // (and those to come)
  }

  function soon() { warm().catch(function () { /* asked for again as it opens */ }); }
  /* THERE BEFORE THEY ARE WANTED. They are 14 KB, once, and a slow line would bring them after the second a full screen waits for them, so
   * that somebody's first look at it would be the band that stands in. So they are asked for in an idle moment once the page is whole (and not
   * where the browser says it is saving data); in the editors, where the hand comes first, as a drawing plays (lib/watchfull.js). */
  function early() {
    if (NAMED.wears && !global.SkriblWatchFull && !(global.navigator.connection || {}).saveData)
      setTimeout(function () { (global.requestIdleCallback || setTimeout)(soon); }, 1500);
  }
  if (doc.readyState === 'complete') early(); else global.addEventListener('load', early);

  global.SkriblImmersive = { attach: attach, dress: dress, warm: soon };
})(window);
