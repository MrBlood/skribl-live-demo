/* Tap to pause, and scratch to watch: a tap on a drawing while it plays -- an
 * editor's preview, or the shared player -- pauses it where it is, and another
 * tap carries on from there.
 * The shared player joined at the owner's replay picks. The owner: "tapping the
 * screen while a flip/pad playing on creation canvas will pause. With ability
 * to resume with a tap.. but show icons right". Shared by the Pad (app.js) and
 * Flip (flip.js). Each editor owns its own clock, so this owns only what the
 * two must agree on: what counts as a tap, and the mark a pause leaves.
 *
 * A TAP, NOT A PRESS. One pointer, lifted within TAP_MS and TAP_SLOP px of
 * where it went down. A drag, a second finger (a pinch) or a cancelled touch
 * is not one, so nothing a gesture means elsewhere turns into a pause. The
 * canvas stays a playback surface: the editors still refuse it as a drawing
 * surface while their preview runs, paused or not.
 *
 * THE ICON IS WHAT A TAP DOES NEXT. Paused, the in-post player's paused Play
 * (inlineplayer.css .skribl-inline-play, the same round glass with a white
 * play arrow) stands in the middle of the canvas for as long as it is paused;
 * it is shown by body.playback-paused, which each editor sets and clears with
 * its own pause, resume and stop, so a stop can never leave it behind. It
 * takes no pointer events: the tap that lands on it is the canvas's.
 *
 * SCRATCH TO WATCH (the owner's "All yes", Dec 16, to the mock's A: "like a
 * record"). scratch(surface, o) makes the drawing itself a record under the
 * finger, wherever one plays: the Pad's preview and the link page and the
 * post's player (lib/replayline.js drag()), and Flip, whose pages turn at the
 * finger's speed like a flipbook's edge. A SIDEWAYS DRAG (more than TAP_SLOP,
 * more sideways than down: up and down stay the page's scroll) moves the
 * drawing about a second for every MS_PER_PX * 100 px, forward or back (back
 * un-draws), and stops when the finger stops; let go, and it carries on at
 * the viewer's own speed, which a scratch never changes. HELD STILL past
 * TAP_MS (so a tap and a hold never meet), it runs on fast, 4x, then 8x, then
 * 16x, until the finger lifts. The click a scratch or a hold ends with is not
 * a tap. A second finger is neither (a pinch). Screen readers keep the bar,
 * whose keys step it: this is an extra for fingers and a mouse, never the only
 * way. Reduce Motion takes nothing away here: the finger is the motion.
 */
(function (global) {
  'use strict';

  var TAP_MS = 500;    // a press held longer is not a tap
  var TAP_SLOP = 10;   // nor one that moved further, in CSS px
  var MS_PER_PX = 10;  // a scratch: 100 px of finger, about a second of the drawing
  // Held still: from TAP_MS 4x, a second later 8x, a second after that 16x.
  var FAST = [[2000, 16], [1000, 8], [0, 4]];

  var PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M8 5v14l11-7z"/></svg>';

  /* attach({ surface, host, playing, paused, pause, resume })
   *   surface  the canvas a tap lands on
   *   host     the element the glyph is centred in (the canvas's frame)
   *   playing  () => true while the preview runs, paused or not
   *   paused   () => true while it is paused
   *   pause / resume   the editor's own; each sets body.playback-paused */
  function attach(o) {
    if (!o || !o.surface || !o.host) return null;
    var glyph = document.createElement('div');
    glyph.className = 'tap-paused';
    glyph.setAttribute('aria-hidden', 'true');
    glyph.innerHTML = '<span class="tap-paused-disc">' + PLAY + '</span>';
    o.host.appendChild(glyph);

    var down = null;   // the one pointer that might become a tap
    o.surface.addEventListener('pointerdown', function (e) {
      // A second pointer while one is down is a pinch: neither is a tap.
      if (down || !o.playing() || !e.isPrimary || (e.button != null && e.button > 0)) { down = null; return; }
      down = { id: e.pointerId, x: e.clientX, y: e.clientY, t: e.timeStamp };
    });
    o.surface.addEventListener('pointermove', function (e) {
      if (down && e.pointerId === down.id &&
          (Math.abs(e.clientX - down.x) > TAP_SLOP || Math.abs(e.clientY - down.y) > TAP_SLOP)) down = null;
    });
    o.surface.addEventListener('pointerup', function (e) {
      var d = down;
      down = null;
      if (!d || e.pointerId !== d.id || !o.playing()) return;
      if (e.timeStamp - d.t > TAP_MS) return;
      if (Math.abs(e.clientX - d.x) > TAP_SLOP || Math.abs(e.clientY - d.y) > TAP_SLOP) return;
      if (o.paused()) o.resume(); else o.pause();
    });
    o.surface.addEventListener('pointercancel', function () { down = null; });
    return { glyph: glyph };
  }

  /* scratch(surface, o): o = {
   *   on()      the drawing plays here (a preview running; a player: always)
   *   total()   the replay's length at 1x, in ms
   *   frac()    where it is, 0..1
   *   start()   a scratch or a hold began: hold the replay where it is
   *   seek(f, rate, e)  show it at f (rate: the hold's, while held; else
   *             none; e: the finger's last event, to ride the words over it)
   *   end()     it ended: the replay carries on as it was
   * } A press on a button, a link or a field in the surface is theirs. */
  function scratch(surface, o) {
    var down = null, on = null, quiet = 0;
    function len() { return Math.max(1, o.total() || 0); }
    function hold() {
      var d = down;
      down = null;
      if (!d) return;
      on = { id: d.id, at: performance.now(), f: o.frac(), e: d.e };
      on.last = on.at;
      o.start();
      (function run(now) {
        if (!on || on.x != null) return;
        var held = now - on.at, r = 4;
        FAST.some(function (p) { return held >= p[0] && (r = p[1]); });
        on.f = Math.min(1, on.f + Math.min(100, Math.max(0, now - on.last)) * r / len());
        on.last = now;
        o.seek(on.f, r, on.e);
        if (on.f < 1) on.raf = requestAnimationFrame(run);
      })(on.at);
    }
    surface.addEventListener('pointerdown', function (e) {
      if (down) { clearTimeout(down.t); down = null; return; }   // a second finger: a pinch
      if (on || e.button > 0 || !o.on() || (e.target.closest && e.target.closest('button, a, input, select'))) return;
      down = { id: e.pointerId, x: e.clientX, y: e.clientY, e: e, t: setTimeout(hold, TAP_MS) };
    });
    function slide(e) {
      on.f = Math.max(0, Math.min(1, on.f + (e.clientX - on.x) * MS_PER_PX / len()));
      on.x = e.clientX;
      o.seek(on.f, 0, e);
    }
    surface.addEventListener('pointermove', function (e) {
      if (on && on.x != null && e.pointerId === on.id) return slide(e);
      if (!down || e.pointerId !== down.id) return;
      var dx = Math.abs(e.clientX - down.x), dy = Math.abs(e.clientY - down.y);
      if (dx <= TAP_SLOP && dy <= TAP_SLOP) return;
      clearTimeout(down.t);
      var d = down;
      down = null;
      if (dx <= TAP_SLOP || dx < dy) return;
      try { surface.setPointerCapture(e.pointerId); } catch (_) {}
      on = { id: d.id, x: d.x, f: o.frac() };
      o.start();
      slide(e);
    });
    function lift(e) {
      if (down && e.pointerId === down.id) { clearTimeout(down.t); down = null; }
      if (!on || e.pointerId !== on.id) return;
      cancelAnimationFrame(on.raf);
      on = null;
      quiet = Date.now() + 400;
      o.end();
    }
    surface.addEventListener('pointerup', lift);
    surface.addEventListener('pointercancel', lift);
    surface.addEventListener('click', function (e) {
      if (Date.now() < quiet) { e.stopImmediatePropagation(); e.preventDefault(); }
    }, true);
    // A long press is a hold, never the browser's menu.
    surface.addEventListener('contextmenu', function (e) { if (on || down) e.preventDefault(); });
  }

  global.SkriblTapPause = { attach: attach, scratch: scratch, TAP_MS: TAP_MS, TAP_SLOP: TAP_SLOP, MS_PER_PX: MS_PER_PX };
})(window);
