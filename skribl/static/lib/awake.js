/* THE SCREEN STAYS ON WHILE A DRAWING PLAYS (the owner, Jan 1: "Is there a way to make sure the phone doesn't dim while it's drawing?"; FUTURE.md 6br).
 *
 * A phone nobody touches goes dim in half a minute, and a drawing is often longer. So whatever plays one has the screen asked for: from its Play until
 * it ends, is paused, is scrolled out of sight or its page is left, and not a moment after. Nothing here is ever seen.
 *
 *   SkriblAwake(me)   `me` is being played. `me.state()` is asked how it goes, as a post's player answers ({ state: 'playing', elapsedMs: 900 }):
 *                     said at every Play (inlineplayer.js), and forgotten as soon as it no longer plays. 'held' is paused, and likely to go on.
 *
 * A PAGE WITH A PLAY BUTTON OF ITS OWN IS READ, NOT WIRED. A link's page, the Pad and Flip each say what their Play does next, to somebody who can't see it
 * ("Pause", "Stop"), and how far along they are. That is what is asked here, so none of the three carries a line for it.
 *
 * IN THE TAP ITSELF. An iPhone gives a page its screen only for a tap, and only just after it: asked for 1.7 seconds after one, iOS 26.5 said no (Apple's own
 * simulator, Jan 1; WebKit's newest code says five, WakeLock.cpp, and was believed first). So this file is there before Play, it asks as Play is pressed, and
 * it keeps what it was given while a slow drawing is still on its way. (Given once, it is given again with no tap: one scrolled back into sight has it.) WHERE
 * ONE PLAYS BY ITSELF, a post's own page or BloobToob, an iPhone says no until that page is touched: the tap that opened it was another page's, and is not
 * carried over (LocalDOMWindow.cpp).
 *
 * NEVER FOR NOBODY. A drawing that goes round has no end, and a phone left on a table with one would stay lit until it was flat. Ten minutes after the last
 * touch, whatever has come round lets the screen go. What is still on its first way through is not finished, however long it is, and keeps it.
 *
 * A PHONE MAY SAY NO, or take it back (its battery is low): nobody is told, and it is asked again at the next touch, never over and over. A page out of
 * sight has lost it too, and that is no such no: looked at again, its drawing still playing, it has it again.
 */
(function (global) {
  'use strict';
  var doc = global.document, phone = global.navigator.wakeLock, all = [], touched = Date.now(), held, asking, no, tick;
  if (!phone || global.SkriblAwake) return;

  function ask() {
    if (held || asking || no || doc.hidden) return;
    asking = true;
    phone.request('screen').then(function (lock) {
      asking = false;
      held = lock;
      // (Let go of by the phone: ours has been put down before it hears of it.)
      lock.onrelease = function () { if (held === lock) { held = null; no = !doc.hidden; } };
      look();
    }, function () { asking = false; no = !doc.hidden; });
  }

  /* Four times a second, for as long as anything plays: is it still? */
  function look() {
    var on, alone = Date.now() - touched > 6e5, lock = held;
    all = all.filter(function (w) {
      var s = w.me.state(), at = s.elapsedMs || 0;
      if (s.state !== 'playing' && (s.failed || s.loaded !== false)) return s.state === 'held';      // (pressed, and still on its way: kept)
      if (w.at >= 0 && at !== w.at && w.way >= 0) w.way = at > w.at ? 1 : -1;      // (on its way, or come round)
      w.at = at;
      on = on || !alone || w.way > 0;
      return true;
    });
    if (on) ask(); else if (lock) { held = null; lock.release(); }
    global.clearTimeout(tick);
    if (all.length) tick = global.setTimeout(look, 250);
  }

  // (Not as a finger comes down: an iPhone counts a tap as it lifts, and would only say no.)
  ['pointerup', 'touchend', 'click', 'keydown'].forEach(function (e) {
    global.addEventListener(e, function () {
      touched = Date.now();
      no = false;
      all.forEach(function (w) { w.at = -1; w.way = 0; });
      global.setTimeout(look);      // (after whatever the touch is for)
    }, true);
  });

  global.SkriblAwake = function (me) {
    all = all.filter(function (w) { return w.me !== me; });
    all.push({ me: me, at: -1, way: 0 });
    ask();
    global.clearTimeout(tick);
    tick = global.setTimeout(look);      // (said as it is pressed, a moment before it plays)
  };

  // Whatever plays already, on a page where this came after the press.
  if (global.SkriblInline) global.SkriblInline.players().forEach(function (p) { if (!p.ambient && p.state().state === 'playing') global.SkriblAwake(p); });

  /* ---- A page's own Play, and its time line: the link's, the Pad's, Flip's (the editors' pages have the link's too, out of sight) ---- */
  [['playerPlayBtn', 'playerProgress'], ['playBtn', 'playScrub'], ['play', 'flipProgress']].forEach(function (n) {
    var play = doc.getElementById(n[0]), bar = doc.getElementById(n[1]);
    if (!play || !bar) return;
    var page = { state: function () {
      return { state: !/Pause|Stop/.test(play.getAttribute('aria-label')) ? '' : doc.body.classList.contains('playback-paused') ? 'held' : 'playing',
               elapsedMs: +bar.getAttribute('aria-valuenow') };
    } };
    function pressed() { if (page.state().state) global.SkriblAwake(page); }
    new MutationObserver(pressed).observe(play, { attributes: true, attributeFilter: ['aria-label'] });
    pressed();
  });
})(window);
