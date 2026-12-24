/* PULL TO REFRESH, IN THE HOME SCREEN APP: the Pad's and Flip's, from their top bar, and every page's of a site that asks for it.
 *
 * The owner, Dec 23: "You should be able to pull down to reload in case it
 * gets stuck", and, of its mock: "I guess build it.  Other sites just show
 * the reloading when you pull down far enough.  Here it is on Bluesky".
 *
 * WHAT IT IS. Pull down from the top: the page comes down with the finger and
 * a small ring draws itself in the gap. Far enough and let go, the ring turns
 * and the page reloads. Let go sooner and the page glides back, and nothing
 * happened. No words.
 *
 * ONLY THE HOME SCREEN APP. A browser's tab has a pull of its own, and a desk
 * a reload button, so nothing there asks for this file: the site's social.js
 * and the editors' lib/offline.js fetch it only from the Home Screen, at the
 * address the page's mark carries (data-pull-src). It asks again itself, of
 * the mark each page sets before its first paint (the site's html.is-app, the
 * editors' html[data-skribl-app]).
 *
 * THE PAGE SAYS WHAT COMES DOWN, on one element, [data-pull], which holds the
 * ring (svg.pull-ring > circle.pull-arc) and is hidden until a pull:
 *   data-pull="page"   the mark is in the page's own flow, above what comes
 *                      down, and its height is the pull. The site's pages:
 *                      the gap opens under the top bar, which stays.
 *   data-pull="app"    the mark is pinned to the top of the screen, and
 *                      data-pull-moves names what comes down, carried by
 *                      `translate`. The Pad and Flip: the whole page as one
 *                      piece, so the paper is carried and never resized.
 *   data-pull-from     where a pull may begin, a selector. The editors name
 *                      their top bar: a pull that starts on the paper is a
 *                      line, as it always was (lib/offline.js, 4, "a downward
 *                      stroke must never reload the page").
 * The looks are each page's stylesheet's (social.css and styles.css, THE PULL
 * TO REFRESH). This file says how far (the mark's height and --pull, 0 to 1)
 * and which moment it is: is-pulling, is-ready, is-busy, is-back, is-still;
 * and html.pull-on, from a pull's first move until the page is at rest. One
 * look is this file's: while the page reloads it turns the ring itself.
 *
 * WHAT NEVER STARTS ONE: a second finger; a finger that goes sideways or up
 * first; a page not at its top; a sheet, a menu or a drawer open; a drawing
 * full screen (the site's splash too, which covers the page: a finger on it
 * is the splash's); anything with a gesture of its own under the finger (a
 * drawing being scrubbed, a row that slides: its touch-action says so; a list
 * not at its own top); a field with the keyboard up; a page zoomed in; a line
 * being drawn; an editor over a page (it is in a frame, and its page has the
 * pull).
 *
 * KIND, NEVER JUMPY. The gap is half the finger's travel, to 96px, and 64 is
 * far enough. Let go short of that and it glides back: the stylesheet moves
 * it, this file only says is-back and waits for the glide to end. REDUCE
 * MOTION: nothing moves. The ring fades in where it sits, on a small round
 * ground of its own, as the finger goes, and fades away.
 *
 * NOTHING IS LOST BY IT. The reload is the browser's own: the editors write
 * their draft as the page goes (editor_draft.js) and the site keeps what was
 * being typed (social.js, SocialKept). A page may answer first: the mark gets
 * a `skribl:pull` event that can be cancelled, and then nothing reloads and
 * the page glides back (the site does, with no signal: a page that cannot
 * come back is not left for).
 *
 * NOT SEEN ON AN IPHONE: this box has no iPhone engine. What only a phone can
 * say is in docs/DEVICE-CHECKLIST.md.
 */
(function (global) {
  'use strict';
  var doc = global.document, root = doc.documentElement;
  var mark = doc.querySelector('[data-pull]');
  if (!mark || mark.__skriblPull) return;
  if (!root.classList.contains('is-app') && !root.hasAttribute('data-skribl-app')) return;
  try { if (global.top !== global) return; } catch (e) { return; }

  var kind = mark.getAttribute('data-pull') === 'app' ? 'app' : 'page';
  var ring = mark.querySelector('.pull-ring');
  var fromSel = mark.getAttribute('data-pull-from') || '';
  var moves = kind === 'app' ? doc.querySelector(mark.getAttribute('data-pull-moves') || '.app') : null;
  if (kind === 'app' && !moves) return;
  mark.__skriblPull = true;

  var READY = 64, MAX = 96, SLOP = 8, RATE = 0.5, GLIDE = 420;
  var sx = 0, sy = 0, tracking = false, pulling = false, still = false, gone = false, depth = 0, deepest = 0, endT = 0;

  function top() {
    if (kind === 'page' && global.SocialScroll) return global.SocialScroll.y();
    return Math.max(global.scrollY || 0, root.scrollTop || 0);
  }
  function reduced() {
    try { return global.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; }
  }
  function typing() {
    var a = doc.activeElement;
    if (!a || a === doc.body) return false;
    if (a.isContentEditable) return true;
    if (a.tagName === 'TEXTAREA' || a.tagName === 'SELECT') return true;
    return a.tagName === 'INPUT' && !/^(button|checkbox|radio|range|submit|reset|file|color|image)$/.test(a.type || '');
  }
  function mayStart(t) {
    if (gone || !t || !t.closest || (fromSel && !t.closest(fromSel))) return false;
    if (top() > 0) return false;
    var c = root.classList, b = doc.body.classList;
    if (c.contains('skribl-sheet') || c.contains('skribl-immersive') || c.contains('skribl-fullscreen')) return false;
    if (b.contains('facepad-open') || b.contains('stroking')) return false;
    if (doc.fullscreenElement || doc.webkitFullscreenElement) return false;
    if (global.visualViewport && global.visualViewport.scale > 1.01) return false;
    if (typing()) return false;
    for (var el = t; el && el !== doc.body && el !== root; el = el.parentElement) {
      var cs = global.getComputedStyle(el), ta = cs.touchAction || 'auto';
      if (ta === 'none' || (ta.indexOf('pan-x') >= 0 && ta.indexOf('pan-y') < 0)) return false;
      if ((cs.overflowY === 'auto' || cs.overflowY === 'scroll') && el.scrollHeight > el.clientHeight + 1 && el.scrollTop > 0) return false;
    }
    return true;
  }

  function show(d) {
    depth = d;
    if (d > deepest) deepest = d;
    mark.style.setProperty('--pull', Math.min(1, d / READY).toFixed(3));
    mark.classList.toggle('is-ready', d >= READY);
    if (still) return;
    // Where an engine still lets the page stretch past its top (the scroll goes
    // below nothing), that stretch is part of the pull, not on top of it.
    var h = kind === 'page' ? Math.max(0, d + Math.min(0, top())) : d;
    mark.style.height = h + 'px';
    if (moves) {
      moves.style.translate = h ? '0 ' + h + 'px' : '';
      // The page's glow is painted on what comes down; it stays where it was,
      // so the gap and the page under it are one ground with no line between.
      moves.style.backgroundPositionY = h ? (-h) + 'px' : '';
    }
  }
  function begin() {
    pulling = true; deepest = 0;
    clearTimeout(endT);
    still = reduced();
    mark.classList.remove('is-back', 'is-ready', 'is-busy');
    if (moves) moves.classList.remove('pull-back');
    mark.classList.toggle('is-still', still);
    if (still && kind === 'app') {
      var bar = fromSel ? doc.querySelector(fromSel) : null;
      mark.style.setProperty('--pull-at', Math.round((bar ? bar.getBoundingClientRect().bottom : 64) + 8) + 'px');
    }
    mark.hidden = false;
    mark.classList.add('is-pulling');
    // While it is pulled the page scrolls nowhere by itself (the stylesheet's
    // rule for html.pull-on): pushed back up, the gap closes and that is all.
    root.classList.add('pull-on');
  }
  function rest() {
    clearTimeout(endT);
    mark.hidden = true;
    if (ring && ring.getAnimations) ring.getAnimations().forEach(function (a) { a.cancel(); });
    mark.classList.remove('is-back', 'is-ready', 'is-busy', 'is-pulling', 'is-still');
    mark.style.height = '';
    mark.style.removeProperty('--pull');
    if (moves) { moves.classList.remove('pull-back'); moves.style.translate = ''; moves.style.backgroundPositionY = ''; }
    root.classList.remove('pull-on');
    depth = 0;
  }
  // A tap that ends a real pull presses nothing: the bar's own buttons are
  // under the finger on the Pad and Flip.
  function quiet() {
    if (deepest < 6) return;
    function eat(e) { e.preventDefault(); e.stopPropagation(); }
    global.addEventListener('click', eat, true);
    setTimeout(function () { global.removeEventListener('click', eat, true); }, 400);
  }
  function settle(go) {
    pulling = false; tracking = false;
    mark.classList.remove('is-pulling');
    quiet();
    if (go) {
      var ask;
      try { ask = new global.CustomEvent('skribl:pull', { bubbles: true, cancelable: true }); }
      catch (e) { ask = doc.createEvent('Event'); ask.initEvent('skribl:pull', true, true); }
      go = mark.dispatchEvent(ask);
    }
    mark.classList.add('is-back');
    if (moves) moves.classList.add('pull-back');
    if (go) {
      gone = true;
      mark.classList.add('is-busy');
      // THE RING TURNS, here and not in a stylesheet: the link page's sheet is
      // made from the editors' and would carry the keyframes for nothing.
      if (!still && ring && ring.animate) {
        ring.animate([{ transform: 'rotate(0deg)' }, { transform: 'rotate(360deg)' }], { duration: 800, iterations: Infinity });
      }
      show(READY);
      // A beat, so the ring is seen to catch; then the browser's own reload.
      setTimeout(function () { global.location.reload(); }, 160);
      return;
    }
    show(0);
    endT = setTimeout(rest, still ? 260 : GLIDE);
  }

  function onStart(e) {
    if (pulling) { if (e.touches.length !== 1) settle(false); return; }
    tracking = e.touches.length === 1 && mayStart(e.target);
    if (tracking) { sx = e.touches[0].clientX; sy = e.touches[0].clientY; }
  }
  function onMove(e) {
    if (!tracking) return;
    if (e.touches.length !== 1) { if (pulling) settle(false); tracking = false; return; }
    var dx = e.touches[0].clientX - sx, dy = e.touches[0].clientY - sy;
    if (!pulling) {
      if (Math.abs(dx) < SLOP && Math.abs(dy) < SLOP) return;
      if (dy < SLOP || Math.abs(dx) > dy) { tracking = false; return; }
      begin();
    }
    show(Math.max(0, Math.min(MAX, Math.round((dy - SLOP) * RATE))));
  }
  function onEnd(e) {
    if (!tracking) return;
    tracking = false;
    if (pulling) settle(e.type === 'touchend' && depth >= READY);
  }
  var quietly = { passive: true };
  global.addEventListener('touchstart', onStart, quietly);
  global.addEventListener('touchmove', onMove, quietly);
  global.addEventListener('touchend', onEnd, quietly);
  global.addEventListener('touchcancel', onEnd, quietly);
  // A page kept whole and shown again (Back) is at rest, never mid-reload.
  global.addEventListener('pageshow', function (e) { if (e.persisted) { gone = false; rest(); } });

  // AT ITS TOP, THE PAGE DOES NOT STRETCH BY ITSELF (page only): the pull is
  // the stretch there, and a browser's own pull never runs beside it. Away
  // from the top the page is as it was, so its foot still gives as a phone's
  // does. Said once the scroll has come to rest, never in the middle of one.
  if (kind === 'page') {
    var atTop = null, syncT = 0;
    var sync = function () {
      var now = top() <= 0;
      if (now !== atTop) { atTop = now; root.classList.toggle('pull-top', now); }
    };
    var later = function () { clearTimeout(syncT); syncT = setTimeout(sync, 160); };
    if (global.SocialScroll) global.SocialScroll.on(later);
    else global.addEventListener('scroll', later, quietly);
    sync();
  }
})(window);
