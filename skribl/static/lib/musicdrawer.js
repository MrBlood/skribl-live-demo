/* THE MUSIC DRAWER'S CONTROLS, one copy for the Pad and for Flip.
 *
 * The owner, with Flip's Fine-tune on screen: "it needs to be the same music
 * editor on both pad and flip." The drawer's markup was already one file
 * (_skribl_music_drawer.html) and its arithmetic was already shared
 * (lib/looptrim.js, audioloop.js, dragtrack.js, and since step 2 the
 * timeline and the Restart view, lib/musictimeline.js and musicrestart.js). Its
 * WIRING was not: every control below was written out twice, in
 * editor_music.js, editor_photo.js and app.js for the Pad and in flip.js for
 * Flip, and the copies had drifted:
 *
 *   - Crossfade carried a playing preview over to the new seam on Flip; on
 *     the Pad the preview kept the old seam until it was stopped.
 *   - Test Seam played the seam on the Pad (the loop's last 1.25 s, the join,
 *     its first 1.25 s) and the loop from its top, twice, on Flip. With a
 *     crossfade set, the Pad played the whole clip three times instead.
 *   - Preview Loop had a middle step on the Pad, the baked clip looping on an
 *     <audio> element, that Flip lacked: Flip fell straight back to the raw
 *     track, wrapped by a timer, where no crossfade is heard.
 *   - Flip saved the trim on every drag. The Pad saved on a mouseup or a
 *     touchend ON the strip, so a drag let go past its end was never saved.
 *   - Match Drawing Time counted Flip's pages at one frame each: no holds, no
 *     drawing pages, no loops.
 *   - The music switch, off, silenced Flip's Play. On the Pad it paused the
 *     <audio> element only, while the gapless loop and any preview played on;
 *     on again, mid-Play, Flip's music came back and the Pad's did not.
 *
 * Each now does what the better side did, once.
 *
 * THE VIEW AND ITS FOUR DOORS (the owner, of the mock: "I like D", then
 * "All yes" to the whole drawer). The view is the timeline, the one line
 * under it and the pair that plays; under them Length, Beat, Restart and
 * Exact times, the draw drawer's four tiles, each saying what it is set to
 * and opening its group in place, one at a time: Length, Skribl's pick, Fit
 * my drawing and Whole song with the beats and Lock the length; Beat, Tap
 * the beat and Snap to the beat; Restart, the restart (with the Restart
 * view) and Cut on silence; Exact times, the loop's two times. The doors
 * only show and hide. They were More (the owner: "The music drawer is so
 * complicated... we'll need to streamline it"), one card over all four, and
 * before it three levels, Simple, Adjust and Fine-tune, and before them Trim
 * and Fine-tune. Today's names, kept as ids: Match Drawing Time is Fit my
 * drawing, Test Seam is Hear the restart, Preview Loop is Hear the loop,
 * Crossfade is Smooth restart's length.
 *
 * SKRIBL'S PICK is what a new song starts as. Skribl listens first
 * (lib/musicears.js; step 3 of the music plan, "the part that loops best, on
 * the beat"; the mock and the owner: "all yes"). With a steady beat the loop
 * starts on a bar, in played music, where it comes round smoothly (of joins
 * as good, the first: usually where the beat comes in), and is whole bars,
 * 4, 8, 16 or 32 beats (3, 6, 12 or 24 for a song in three): where the
 * editor asks for the drawing's length
 * (`fitsByDefault`, the Pad), the count nearest the drawing (the owner's
 * pick; As long as my drawing makes it exact), else the most that fit the
 * 20s. The
 * beat heard is the song's beat at once, marked heard, so the beat count,
 * Snap to the beat and "a bar" use it and the beat line says "heard by
 * Skribl"; a tap makes it the taps'. Until it has listened (it reads a few
 * milliseconds at a time, and the beat line says "Listening for the beat…"),
 * and for a song with no steady beat, the pick is what it was before ears:
 * the first 20 seconds (the whole song, when it is shorter), or on the Pad
 * a drawing already there sets the length, with a smooth restart. Heard, the
 * loop glides to the new pick, the beat's marks fading in, only if nothing
 * was changed meanwhile: a loop moved or a beat tapped is left as it is.
 * A song a draft brings back keeps its loop and is not listened to. Not on
 * Flip for the drawing's length: an animation goes round in a second or two,
 * and a loop that short is a stutter -- Fit my animation is one tap. In the
 * Length door Skribl's pick is lit while the loop is it, and once the loop
 * is changed, a tap on it is the way back (to the heard one, with its beat),
 * and the loop's Undo (UNDO AND REDO, below) brings back the loop and the
 * beat that were there. Its tile says which it is.
 *
 * THE ONE LINE says how long the loop is, in beats once there is a tempo,
 * and against the drawing. It was three: the pick line, Adjust's length
 * line, and Fine-tune's sync line; until the doors, Skribl's pick or the
 * way back to it sat at its end.
 *
 * A SMOOTH RESTART MAKES THE LOOP SHORTER. The crossfade folds the loop's end
 * over its start (lib/audioloop.js), so what is heard comes round sooner than
 * the stretch selected, by the crossfade's length. "Fits your drawing", the
 * lengths the lines say and As long as my drawing all count what is heard.
 * Match Drawing Time did not, so with a crossfade set it fell short of the drawing.
 *
 * THE PAIR THAT PLAYS (owner: "How do I test the loop without having it show
 * me drawing?"): Play with my drawing presses the editor's Play, and Hear the
 * loop (it was Preview Loop, then Hear the whole loop) plays the music alone,
 * round and round. Both sit under the timeline, a door open or not. An end moved
 * while the loop plays is heard from its next time round: the gapless engine
 * starts the new loop where the old one comes round.
 *
 * TAP THE BEAT (owner: "to know how many beats are in the loop, so I'm not at
 * 7 or 9 when I want 8"). Tapped along with Hear the loop, which the first tap
 * starts, so every tap is timed against the loop as posted at its own speed.
 * The tempo is the middle of the gaps between taps, to the nearest whole beat
 * a minute (most music is), and where a beat falls is the taps' own, read off
 * the song's clock less the time the sound takes to reach the ear, so the
 * marks sit on what was heard. Then every count is of
 * what is HEARD, smooth restart and all: the one line says the beats, and,
 * with Snap to the beat on, a start let go on the timeline lands on a beat
 * (let go in the quiet before the music or just into it, where the music
 * begins; zoomed in, it stays, and the beat moves to it when it is near one)
 * and the loop on whole bars,
 * 4, 8, 16 or 32 beats (the owner: "we only ever want 4,8,16,... beats"), or
 * 3, 6, 12 or 24 in three, the end where the loop comes round, so with a
 * smooth restart the handle sits that much past the beat. Zoomed in, an end let go near whole bars stays,
 * and the beat changes to make them exact (THE END SETS THE TEMPO, at snap
 * below), with a note and its Undo. The Beat door's tile says where the
 * beat came from: heard, tapped, or by hand from the end. The loop slid along the
 * song starts on a beat, and - and + move a bar unless another step is
 * picked. Off, nothing settles. The tempo is the editor's, saved with the
 * song in its drafts, and the switch with it.
 *
 * SONGS IN THREE (step 8 of the whole-drawer mock; the owner: "All yes"). A
 * bar is the tempo's own: four beats, or three for a waltz, as Skribl hears
 * it (lib/musicears.js) or as Beats in a bar in the Beat door sets it, for
 * when the ears hear it wrong; its words say which, "heard by Skribl" or
 * "set by you". Everything that counts bars counts in it: Beats (3 · 6 · 12
 * · 24 in three), Skribl's pick, Snap to the beat, the end setting the
 * tempo, "a bar" in Each press, the bigger dot on each bar, the click's
 * higher tick, and Flip's Beat speed. Setting it moves nothing: the loop
 * stays where it is, counted again in the new bar.
 *
 * TEST SEAM IS AN <audio> ELEMENT, played inside the tap. On a phone set to
 * silent that is the one that is heard (verify_audiosession's first note),
 * and it is why Test Seam worked on the owner's iPhone before Preview Loop
 * did. It plays the baked clip, the posted loop itself, so the join heard is
 * the join posted, crossfade and all; until the track has decoded it plays the
 * track, wrapped at the loop's end by hand.
 *
 * WHAT STAYS IN EACH EDITOR: its state and its media. The trim, zoom and
 * crossfade numbers are the editors' own variables (the Pad's player reads them
 * through app.js, where a binding declared here would not exist); this reads
 * and writes them only through the hooks below. The file row's add and remove
 * stay too, tied to each editor's media, and so does how each editor's Play
 * plays music: the Pad's follows the replay's speed, Flip's keeps its own pace
 * and loops (the owner's F1 pick).
 *
 * wire(h), with the editor's own hooks:
 *   trim()              { start, end, duration } in seconds
 *   setTrim(start, end)
 *   crossfade()         in ms; setCrossfade(ms)
 *   cut()               Cut on silence is on; setCut(b), kept in the drafts
 *   hasTrack()          a track is loaded and its length is known
 *   refresh()           repaint the drawer (the editor's updateTrimUI)
 *   lane()              the drawing's lane on the timeline, and laneKey(),
 *                       which moves when the drawing does (lib/musictimeline.js)
 *   pageArt(n)          optional (Flip): page n's little picture for the lane,
 *                       and laneHeight(box, base), the lane's height for it
 *   changed()           the editor's autosave
 *   drawingSeconds()    the drawing's length, for As long as my drawing
 *   fitsByDefault       Skribl's pick is as long as the drawing (the Pad)
 *   fitted()            optional: Skribl has listened and the loop is as
 *                       long as the drawing (the Pad's toast says so)
 *   playButton()        the editor's Play, which Play with my drawing presses
 *   audio()             the track's <audio> element, or null
 *   buffer()            the decoded AudioBuffer, or null
 *   loop                the gapless engine: start(onFail, offset), stop(),
 *                       playing(), elapsed(), duration(), latency()
 *   clip()              the baked loop { dataUrl, duration }, or null
 *   playing()           the drawing is playing (Play)
 *   setPreviewing(b)    the editor's own flag, which its Play and stop read
 *   enabled()           the music switch; setEnabled(b)
 *   musicOn()           Play's music, joining the drawing where it is
 *   musicOff()          Play's music, stopped
 *   syncRow()           redraw the file row and its switch
 *   tempo()             the song's tempo { bpm, phase }, with snap: false
 *                       when Snap to the beat is off, heard: true when
 *                       Skribl heard it and by: 'end' when the loop's end
 *                       set it, or null; setTempo(t), kept with the song in
 *                       the drafts
 *   say(words, action)  optional: a note, with action { label, onClick } a
 *                       button in it (the Pad's toast, Flip's chip)
 *   dock()              the bar right above the drawer, which a door's
 *                       nudge leaves under the pinned header while the
 *                       door's first control still shows
 *                       (lib/drawerdetent.js)
 *
 * Returns { sync, syncCrossfade, resetView, matchDrawing, applyPick,
 * stopPreview, playhead, previewing, door, tempo, binned }: binned(song), from
 * each editor's bin, with put() and drop() for its song (THE BIN, below). SkriblMusicDrawer.tempoFrom(raw)
 * reads a saved tempo back, or null. Editor-only: the player has no drawer and
 * never loads this. */
(function (global) {
  'use strict';

  var SEAM = 1.25;                         // seconds either side of the join
  var PICK_FADE_MS = 250;                  // Skribl's pick's smooth restart
  var STEPS = 100;                         // the loop's Undo keeps this many
  var EPS = 0.0005;                        // two times are one at the thousandth
  var TAP_IDLE_MS = 2000;                  // Tap the beat settles after this long without a tap
  var SNAP_PX = 8;                         // in the loop detail, an end let go this near a beat settles on it
  var BARS = [1, 2, 4, 8];                 // the bars a loop settles on: 4, 8, 16 or 32 beats, or 3, 6, 12 or 24 in three
  var GLIDE_MS = 200;                      // a settle glides there

  function fill(el) {
    var mn = +el.min, mx = +el.max;
    el.style.setProperty('--slider-fill', (mx > mn ? (+el.value - mn) / (mx - mn) * 100 : 0) + '%');
  }
  function near(a, b) { return Math.abs(a - b) < EPS; }
  // What is heard each time round: the stretch selected, less the crossfade,
  // which lib/audioloop.js caps at half of it.
  function heard(t, ms) {
    var len = t.end - t.start;
    return len - Math.min(Math.max(0, ms) / 1000, len / 2);
  }
  // "8", "8.4", "1:12": a length the way a person says it. Rounded from the
  // hundredths the lines show, as a person rounds what they read: 4.448 was
  // "4.4 seconds" over a line saying 4.45s, which reads as two lengths.
  function says(s) {
    s = Math.round(s * 100) / 100;
    if (s >= 59.95) {
      var m = Math.floor(Math.round(s) / 60), r = Math.round(s) % 60;
      return m + ':' + (r < 10 ? '0' : '') + r;
    }
    var t = Math.round(s * 10 + 1e-9) / 10;
    return Math.abs(t - Math.round(t)) < 0.05 ? String(Math.round(t)) : t.toFixed(1);
  }
  // A tempo as saved: { bpm, phase } -- beats a minute, and where a beat falls
  // in the song, in seconds -- with snap: false once Snap to the beat is
  // turned off for it, heard: true when Skribl heard it (lib/musicears.js)
  // rather than taps, by: 'end' when the loop's end set it (snap, zoomed
  // in), bar: 3 for a song in three (a bar is four beats without it, so a
  // song in four saves what it always did), and barBy: 'you' when Beats in a
  // bar set it rather than Skribl. Anything else is no tempo.
  function tempoFrom(t) {
    var bpm = t ? +t.bpm : NaN, ph = t ? +t.phase : NaN;
    if (!(bpm >= 30 && bpm <= 300 && isFinite(ph))) return null;
    var out = { bpm: bpm, phase: ph };
    if (t.snap === false) out.snap = false;
    if (t.heard === true) out.heard = true;
    if (t.by === 'end') out.by = 'end';
    if (t.bar === 3) out.bar = 3;
    if (t.barBy === 'you') out.barBy = 'you';
    return out;
  }
  // The beats in a tempo's bar: three for a song in three, else four.
  function inBar(tp) { return tp && tp.bar === 3 ? 3 : 4; }
  // A copy of a tempo, every field kept, for a change to one of them.
  function copyOf(tp) { var o = {}; for (var key in tp) o[key] = tp[key]; return o; }
  // Beats a minute as said: whole, as heard or tapped; to the tenth when the
  // end set it, which is rarely whole ("83.4").
  function bpmSays(tp) { return tp.by === 'end' ? (Math.round(tp.bpm * 10) / 10).toFixed(1) : String(Math.round(tp.bpm)); }
  // Where the beat came from, as the Beat door's tile says it.
  function bpmFrom(tp) { return tp.by === 'end' ? 'by hand' : tp.heard ? 'heard' : 'tapped'; }
  // "8 beats", "8.8 beats", "1 beat": whole when it is within a twentieth.
  // ...with what it is in: "8s", "1:39" (a clock needs no s).
  function lasts(s) { var w = says(s); return w.indexOf(':') < 0 ? w + 's' : w; }
  function clock(s) { s = Math.round(s); return Math.floor(s / 60) + ':' + (s % 60 < 10 ? '0' : '') + s % 60; }
  // A WHOLE SONG (lib/looptrim.js long()): the stretch longer than a loop, and
  // the stretch all of one. A short sound taken whole is a loop still.
  function isSong(t) { return global.SkriblLoopTrim.long(t.end - t.start); }
  function isWhole(t) { return global.SkriblLoopTrim.long(t.duration) && t.start < 0.005 && t.end > t.duration - 0.005; }
  function songOf(t) { return t.duration > 0 ? isWhole(t) ? 'whole' : isSong(t) ? 'piece' : null : null; }
  function beatWords(n) {
    var w = Math.abs(n - Math.round(n)) < 0.05 ? String(Math.round(n)) : n.toFixed(1);
    return w + (w === '1' ? ' beat' : ' beats');
  }
  function median(xs) {
    if (!xs.length) return 0;
    var v = xs.slice().sort(function (a, b) { return a - b; }), m = v.length >> 1;
    return v.length % 2 ? v[m] : (v[m - 1] + v[m]) / 2;
  }
  // A verb over what it plays: the pair's two lines (spans .tp-k and .tp-v).
  function twoLines(el, k, v) {
    if (!el) return;
    var a = el.querySelector('.tp-k'), b = el.querySelector('.tp-v');
    if (a && a.textContent !== k) a.textContent = k;
    if (b && b.textContent !== v) b.textContent = v;
  }
  // A typed time: 12.345, 12,345, 12.3s or 1:02.5. Anything else is null.
  function parseTime(v) {
    var s = String(v == null ? '' : v).trim().replace(/s$/i, '').replace(',', '.');
    var m = /^(\d+):(\d+(?:\.\d*)?)$/.exec(s);
    var n = m ? (+m[1]) * 60 + parseFloat(m[2]) : (/^\d*\.?\d+$|^\d+\.$/.test(s) ? parseFloat(s) : NaN);
    return isFinite(n) ? n : null;
  }
  function setOn(el, on, attr) {
    if (!el) return;
    el.classList.toggle('on', on);
    el.setAttribute(attr || 'aria-checked', String(on));
  }

  function wire(h) {
    var $ = function (id) { return document.getElementById(id); };
    var T = global.SkriblLoopTrim, nudgers = global.addSliderNudgers;
    var detail = $('musicDetail');
    var panel = $('musicPanel'), work = (panel && panel.dataset.work) || 'drawing';
    /* A GIFT'S TUNE (the Pad's ?tune=1, the template's data-once): it plays
     * once, as the paper comes off, so Hear the tune plays it once, start to
     * end, as the gift will, and the timeline has no drawing's lane (the
     * drawing is under the layer, not in it). */
    var once = !!(panel && panel.hasAttribute('data-once'));

    /* ---- THE FOUR DOORS: Length, Beat, Restart and Exact times, in place. --
     * One open at a time. A door unfolds joined to its tile and folds away
     * again as the draw drawer's tiles do (lib/drawtiles.js), at once under
     * Reduce Motion; one door for another, the new one unfolds where the old
     * one was. The drawer gets shorter only gently: scrolled near its end,
     * the page would clamp and leap under the finger (lib/drawerdetent.js
     * shrinkGently), so a door folds away before it leaves, and one swapped
     * for a shorter one swaps inside the same hold.
     * THE DOORS START CLOSED, EVERY TIME: on a load, and whenever the music
     * panel is put away, so the drawer opens on its one view, short enough
     * for a phone (as More did: the owner, finding it open from an old
     * Fine-tune, "More starts open"; then the pick, always closed). Nothing
     * remembers them. #musicDetail's data-door says which is open, set
     * before a door shows or hides, so lib/drawerdetent.js does not follow it
     * as a song landing. `hidden` takes what a closed door holds out of the
     * Tab order as well as off the screen. */
    var doorsRoot = $('musicDoors');
    var tiles = doorsRoot ? [].slice.call(doorsRoot.querySelectorAll('.dp-tile[data-dp]')) : [];
    var door = {};
    tiles.forEach(function (t) { door[t.dataset.dp] = { tile: t, panel: $(t.getAttribute('aria-controls')) }; });
    var open = null, folding = null, foldT = null;
    function still() { return !!(global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches); }
    // What shows once there is a beat (Snap to the beat, and a bar in Each
    // press) opens out from nothing, across ('x') or down, rather than
    // pushing what is around it aside in one frame; at once under Reduce
    // Motion, and when it is not on the screen to see.
    function glideIn(el, axis) {
      if (!el || still() || !el.animate || !el.offsetParent) return;
      var cs = global.getComputedStyle(el), from = { opacity: 0 }, to = { opacity: 1 };
      (axis === 'x' ? ['width', 'minWidth', 'paddingLeft', 'paddingRight'] : ['height', 'paddingTop', 'paddingBottom'])
        .forEach(function (k) { from[k] = '0px'; to[k] = cs[k]; });
      el.style.overflow = 'hidden';
      var an = el.animate([from, to], { duration: 240, easing: 'cubic-bezier(.2, .8, .2, 1)' });
      an.onfinish = an.oncancel = function () { el.style.overflow = ''; };
    }
    function showDoors() {
      if (detail) detail.dataset.door = open || 'none';
      tiles.forEach(function (t) {
        var k = t.dataset.dp, p = door[k].panel;
        t.setAttribute('aria-expanded', String(k === open));
        t.classList.toggle('dp-open', k === open || k === folding);
        if (p && k !== folding) p.hidden = k !== open;
      });
      var at = open || folding;
      if (doorsRoot) {
        if (at) doorsRoot.setAttribute('data-col', String(tiles.indexOf(door[at].tile)));
        else doorsRoot.removeAttribute('data-col');
      }
      doorWords();
    }
    function stopFold(p) {
      clearTimeout(foldT);
      if (!p) return;
      p.classList.remove('dp-folding');
      if (p.getAnimations) p.getAnimations().forEach(function (a) { a.cancel(); });
    }
    function finishFold() {
      if (!folding) return;
      stopFold(door[folding].panel);
      var drop = function () { folding = null; showDoors(); sync(); };
      var det = global.SkriblDrawerDetent;
      if (det && det.shrinkGently && detail) det.shrinkGently(detail, drop); else drop();
    }
    function setDoor(k) {
      if (k === open) return;
      if (folding) finishFold();
      var was = open, det = global.SkriblDrawerDetent;
      open = k;
      if (!k) {
        // Closing: it folds away joined to its tile, then leaves.
        folding = was;
        showDoors();
        var old = door[was].panel;
        if (!old || still() || !old.animate) { finishFold(); return; }
        old.classList.add('dp-folding');
        old.animate([{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'scaleY(.94)' }],
                    { duration: 180, easing: 'ease-in', fill: 'forwards' });
        foldT = setTimeout(finishFold, 200);
        return;
      }
      if (was && det && det.shrinkGently && detail) det.shrinkGently(detail, showDoors); else showDoors();
      sync();
      var body = door[k].panel, tile = door[k].tile;
      if (body && !still() && body.animate) {
        body.animate([{ opacity: 0, transform: 'scaleY(.92)' }, { opacity: 1, transform: 'none' }],
                     { duration: 220, easing: 'cubic-bezier(.2, .8, .2, 1)' });
      }
      // The Restart view's canvas was laid out at zero size while hidden.
      // Then bring ALL of what opened into view, the tile tapped kept on the
      // screen (the owner's pick A, after #814: "show all of Restart"). With
      // a song in, the drawer's top -- the tabs, the song, the timeline -- sits
      // above the doors, and Restart is taller than the room it leaves, so
      // kept below the header the bar above the drawer stopped the page with
      // up to 264px of Restart below a phone's screen. Now the bar and the song
      // go up under the header, whose ground covers them, as when a person
      // scrolls there; the tile stays below it, and below the timeline's copy
      // (THE TIMELINE FOLLOWS YOU, below), which shows under the header once
      // the timeline has gone up past it and covers what passes under it. Its
      // end is read as laid out: it unfolds from its top as a scale, so the
      // box it is drawn in on the first frame stops short.
      requestAnimationFrame(function () {
        h.refresh();
        if (rv) rv.draw();
        if (!body || !tile || open !== k) return;
        // BESIDE THE DRAWING (lib/drawers.js, a desk): the drawer is its own
        // column and the page stays; the same sum inside the column, the tile
        // tapped kept in it.
        var box = det && det.sideBox ? det.sideBox(body) : null;
        if (box) {
          var bx = box.getBoundingClientRect();
          var inside = Math.min(body.getBoundingClientRect().top + body.offsetHeight - bx.bottom + 12,
                                tile.getBoundingClientRect().top - bx.top - 8);
          if (inside > 0) box.scrollBy({ top: inside, behavior: still() ? 'auto' : 'smooth' });
          return;
        }
        var vh = global.visualViewport ? global.visualViewport.height : global.innerHeight;
        var top = det && det.stuckBottom ? det.stuckBottom() : 0;
        var need = body.getBoundingClientRect().top + body.offsetHeight - vh + 12;
        var room = tile.getBoundingClientRect().top - top - 8;
        if (need > 0 && follow && tlRoot && tlRoot.offsetParent !== null && h.hasTrack()
            && tlRoot.getBoundingClientRect().bottom - Math.min(need, room) < top + 4) room -= follow.offsetHeight;
        var over = Math.min(need, room);
        if (over > 0) global.scrollBy({ top: over, behavior: still() ? 'auto' : 'smooth' });
      });
    }
    tiles.forEach(function (t) {
      t.addEventListener('click', function () { setDoor(open === t.dataset.dp ? null : t.dataset.dp); });
    });
    // Put away (the drawer closed, or Photo picked), the door closes with
    // it, at once: nothing of it is on the screen to fold.
    if (panel && global.MutationObserver) new global.MutationObserver(function () {
      if (!panel.hidden || !(open || folding)) return;
      stopFold(door[folding || open].panel);
      open = folding = null;
      showDoors();
    }).observe(panel, { attributes: true, attributeFilter: ['hidden'] });

    /* What each door says it is set to, on its tile, and its name for a
     * screen reader, which has Skribl's mark in words: "Length, Skribl's
     * pick, 8 beats". Length, the loop's length, as the one line counts it
     * (as its card says while the loop is Skribl's pick, whose mark is on the
     * tile's picture then); Beat, the tempo and where it came from ("120 ·
     * heard", tapped, or by hand from the loop's end), where a phone's tile
     * has room for both, else the tempo alone as it was ("120 bpm"; the
     * door's own line always says where it came from), or that Skribl is
     * listening for one; Restart, Smooth or Clean cut; Exact, the loop's two
     * times, as precisely as the tile has room for: to the hundredth, the
     * tenth or the second, so on a phone a time past ten seconds loses its
     * hundredths rather than its end. Each word fits a 390px phone's tile. */
    var NAMES = { length: 'Length', beat: 'Beat', restart: 'Restart', exact: 'Exact times' };
    var lengthSpark = $('musicLengthSpark'), tileRoom = {}, fitsMemo = {};
    function room(tile) {
      var w = tile.clientWidth, cs = global.getComputedStyle(tile);
      return w - (parseFloat(cs.paddingLeft) || 0) - (parseFloat(cs.paddingRight) || 0);
    }
    // ...measured once, and only while the drawer is open: shut, a tile has no
    // width, and the less than nothing it came to was kept, so every word
    // "fitted" from then on ("31.21-4..." cut off on a phone, for any song
    // whose beat was heard, or that a draft brought back, with the drawer shut).
    // It opens on a sync, which picks the words again (the observer below).
    function roomOfTile(tile) {
      var k = tile.dataset.dp;
      if (!(tileRoom[k] > 0)) tileRoom[k] = room(tile);
      return tileRoom[k];
    }
    // Whether `s` fits `v`'s room: measured once for each shape of words
    // (every digit is as wide as any other) and each width of tile.
    function fitsIn(v, s, r) {
      var key = s.replace(/\d/g, '0') + '@' + Math.round(r);
      if (!(key in fitsMemo)) {
        var was = v.textContent;
        v.textContent = s;
        fitsMemo[key] = v.scrollWidth <= r + 0.5;
        v.textContent = was;
      }
      return fitsMemo[key];
    }
    function timesFor(v, tile, a, b) {
      var r = roomOfTile(tile), s = '';
      if (isSong({ start: a, end: b })) {   // "0:00–1:39", as the row says a song; from its top on a narrow phone, "0–1:39"
        s = clock(a) + '\u2013' + clock(b);
        return !(r > 0) || a >= 0.5 || fitsIn(v, s, r) ? s : '0\u2013' + clock(b);
      }
      for (var d = 2; d >= 0; d--) {
        s = a.toFixed(d) + '\u2013' + b.toFixed(d);
        if (!(r > 0) || fitsIn(v, s, r)) break;
      }
      return s;
    }
    function tempoFor(v, tile, tp) {
      var r = roomOfTile(tile), n = bpmSays(tp);
      var all = [n + ' \u00b7 ' + bpmFrom(tp), n + ' bpm'];
      for (var i = 0; i < all.length; i++) if (!(r > 0) || fitsIn(v, all[i], r)) return all[i];
      return n;
    }
    global.addEventListener('resize', function () { tileRoom = {}; fitsMemo = {}; });
    // LISTENING's motion (the owner's C, after v330: "Yes and yes"): while
    // Skribl listens to a new song, a soft light sweeps the song on the
    // timeline, where the beats are about to land; the Beat tile's own four
    // dots dance, stretching into bars and back like a music meter; and the
    // magnet, grey until there is a beat, breathes in the accent's ink. (An
    // ear came first; at 24px it could not be made out.) The browser's own
    // animation (Element.animate), on one clock (startTime), and nothing in
    // the stylesheet ships to the player (its CSS has a byte budget;
    // keyframes and Reduce Motion rules always ship). The light and the bars
    // show only while #musicPanel is .listen-moving, so under Reduce Motion
    // nothing that would have moved is shown: the dots stay dots, and the
    // words say it.
    var listening = false, breath = null, listenT0 = null, listenAnims = [], listenEnd = null;
    // Each bar keeps its own pace, so they never march together; they set
    // off one after another from the dots they were (fill: the dot until
    // then).
    var METER = [1150, 980, 1270, 1060];
    function onClock(a) { if (listenT0 != null) a.startTime = listenT0; return a; }
    function listenStill() {
      listenAnims.forEach(function (a) { try { a.cancel(); } catch (e) {} });
      listenAnims = [];
      clearTimeout(listenEnd); listenEnd = null;
    }
    function listenMotion(on) {
      if (on === listening || !panel) return;
      listening = on;
      if (on) {
        listenStill();
        if (still()) return;
        var tl = global.document.timeline;
        listenT0 = tl && tl.currentTime != null ? tl.currentTime : null;
        [].forEach.call(panel.querySelectorAll('.mt-beat-meter line'), function (el, i) {
          if (!el.animate) return;
          listenAnims.push(onClock(el.animate([{ transform: 'scaleY(1)' }, { transform: 'scaleY(18)', offset: 0.3 },
            { transform: 'scaleY(5)', offset: 0.55 }, { transform: 'scaleY(13)', offset: 0.78 }, { transform: 'scaleY(1)' }],
            { duration: METER[i % 4], delay: 140 * i, iterations: Infinity, easing: 'ease-in-out', fill: 'backwards' })));
        });
        var band = panel.querySelector('.mt-tl-listen i');
        if (band && band.animate) listenAnims.push(onClock(band.animate([{ transform: 'translateX(-100%)' }, { transform: 'translateX(240%)' }],
          { duration: 1600, iterations: Infinity, easing: 'ease-in-out' })));
        if (snapSw && snapSw.animate) {
          var ink = global.getComputedStyle(snapSw).getPropertyValue('--accent-ink').trim() || 'currentColor';
          breath = onClock(snapSw.animate([{ opacity: 0.35, easing: 'ease-in-out' }, { opacity: 0.85, color: ink, easing: 'ease-in-out' },
            { opacity: 0.35 }], { duration: 2800, iterations: Infinity }));
        }
        panel.classList.add('listen-moving');
      } else {
        // Heard (or the song gone): the light and the bars fade out still
        // moving (styles.css), then stop; the magnet glides from where its
        // breath was to how it looks now, never a jump.
        panel.classList.remove('listen-moving');
        listenEnd = setTimeout(listenStill, 300);
        if (breath) {
          var cs = global.getComputedStyle(snapSw), from = { offset: 0, opacity: cs.opacity, color: cs.color };
          breath.cancel(); breath = null;
          try { snapSw.animate([from], { duration: 250, easing: 'ease-out' }); } catch (e) {}
        }
        listenT0 = null;
      }
    }
    function doorWords() {
      if (!tiles.length) return;
      var ok = h.hasTrack(), t = h.trim(), tp = tempo(), lit = lengthLit(), spark = ok && lit === 'pick';
      if (lengthSpark && lengthSpark.hidden !== !spark) lengthSpark.hidden = !spark;
      tiles.forEach(function (tile) {
        var k = tile.dataset.dp, v = tile.querySelector('.dp-v'), w = '';
        if (!v) return;
        if (ok && k === 'length') w = spark && pickSub ? pickSub.textContent : lengthOf(loopNow(), h.crossfade(), tp);
        else if (ok && k === 'beat') w = tp ? tempoFor(v, tile, tp) : ears ? 'Listening…' : 'Tap it';
        // LISTENING (the owner's yes, after v330): while Skribl listens, the
        // tile says so in the accent's ink, its dots dance, the song shimmers
        // and the magnet breathes (listenMotion).
        if (k === 'beat') { tile.classList.toggle('listening', ok && !tp && !!ears); listenMotion(ok && !tp && !!ears); }
        else if (ok && k === 'restart') w = h.crossfade() > 0 ? 'Smooth' : 'Clean cut';
        else if (ok && k === 'exact') w = timesFor(v, tile, t.start, t.end);
        if (v.textContent !== w) v.textContent = w;
        // Read aloud, the beat in words rather than its dot: "120 beats a minute, heard".
        var said = ok && k === 'beat' && tp ? bpmSays(tp) + ' beats a minute, ' + bpmFrom(tp) : w;
        var name = NAMES[k] + (k === 'length' && spark ? ', ' + ((window.SKRIBL_WORDS || {}).app || 'Skribl') + "'s pick" : '') + (said ? ', ' + said : '') + (open === k ? '. Tap to close' : '');
        if (tile.getAttribute('aria-label') !== name) tile.setAttribute('aria-label', name);
      });
    }

    // A new song: the timeline starts where it belongs, and the last song's
    // Undo and taps are not this one's.
    function resetView() {
      if (tl) tl.reset();
      forgetSteps();
      stepPick = null;
      taps = [];
      clearTimeout(tapT);
      tapT = null;
      tapNote = '';
    }

    /* ---- The loop's edges. ------------------------------------------------
     * On the timeline a dragged end stops at the 20 s cap ('constrain'); in
     * the Restart view, by nudge and when typed, it pushes the other end along
     * ('slide'). Declared, not accidental: lib/looptrim.js has the reasons.
     * With Lock the length on, any end moves the whole loop instead. Every
     * change is saved when it lands, wherever the finger is let go. */
    var locked = false, glideRaf = 0, aim = null;
    // A change still gliding there when it stops (it landed, or another
    // change began) has landed where it was going: the loop's Undo keeps it
    // as a step, and what comes next starts from there (UNDO AND REDO).
    function stopGlide() {
      if (glideRaf) { global.cancelAnimationFrame(glideRaf); glideRaf = 0; }
      if (aim && pending && pending === gliding) {
        var landed = loopStep();
        gliding = null;
        keep(pending, landed);
        pending = quiet ? null : landed;
      }
      aim = null;
    }
    // The loop as it is, or where it lands while a settle glides there: what
    // Skribl's pick and Beats go by, so neither changes its mind on the way.
    function loopNow() { var t = h.trim(); return aim ? { start: aim[0], end: aim[1], duration: t.duration } : t; }
    // A change made while a settle glides starts from where it was going.
    function setEdge(which, time, mode) {
      var t = loopNow(), n;
      stopGlide();
      if (tl && tl.focus) tl.focus(which);
      if (locked) {
        var len = t.end - t.start, s = Math.max(0, Math.min(t.duration - len, t.start + time - (which === 'start' ? t.start : t.end)));
        n = { start: s, end: s + len };
      } else n = T.setHandle({ start: t.start, end: t.end, duration: t.duration }, which, time, mode);
      setTrim(n.start, n.end);
      touched();
      h.refresh();
    }
    // The loop slid along the song, its length kept.
    function slideTo(start) {
      var t = loopNow(), len = t.end - t.start, s = Math.max(0, Math.min(t.duration - len, start));
      stopGlide();
      setTrim(s, s + len);
      touched();
      h.refresh();
    }
    // A settle glides there, both ends together, frame by frame so the
    // timeline, its handles and the one line move as one; at once under
    // Reduce Motion. Saved when it lands, and with the change that started
    // it one step; Skribl's own (`auto`) is not a step.
    function glideTo(s1, e1, then, auto) {
      stopGlide();
      if (auto) pending = null;
      else { before(); gliding = pending; }
      var t = h.trim(), s0 = t.start, e0 = t.end, t0 = global.performance.now();
      aim = [s1, e1];
      function step(now) {
        var k = still() ? 1 : Math.min(1, Math.max(0, now - t0) / GLIDE_MS), q = 1 - Math.pow(1 - k, 3);
        h.setTrim(s0 + (s1 - s0) * q, e0 + (e1 - e0) * q);
        h.refresh();
        if (k < 1) { glideRaf = global.requestAnimationFrame(step); return; }
        glideRaf = 0;
        touched();
        changed();
        if (then) then();
      }
      step(t0);
    }
    /* SNAP TO THE BEAT (the owner, a song with a quiet start: "it ends up
     * putting the beat in the middle rather than in the right spot. Can I no
     * longer freely adjust start and end?"; then the picks, "if they let me
     * set the starting point. I need a free set so it's not all automatic").
     * With a tempo and the magnet by the zoom on, an end let go on the
     * timeline settles:
     *   the start on the nearest beat, and the end follows so the loop is
     *     whole beats: the count nearest what the finger left that the song
     *     and the 20s cap have room for. NEAREST BEAT, NOT WHOLE BARS (the
     *     owner: "I was trying to change the first and last beat, but the
     *     toggle was on and it kept snapping"; of the mock, "all yes"): of 4,
     *     8, 16 and 32 beats, an end let go at 23 went back to 16, and one
     *     at 13 on to 16; now each stays, and none moves more than half a
     *     beat. Whole bars are a tap in Beats, and Skribl's pick is whole
     *     bars;
     *   where the music begins after a silence instead (soundAt), the beat
     *     kept, when the start is let go in that silence and the music is
     *     nearer than the beat, or the beat is in a silence, or the start is
     *     let go up to half a beat into the music: a song's first sound is
     *     often a lead-in, between beats, and the nearest beat was in the
     *     dead air before it (the owner: "how do I move the start to the
     *     start of sound? It snaps back to empty space"; of the mock, "All
     *     yes"). A sound that begins within an eighth of a beat of one lands
     *     on that beat, so music on the beat settles as it did, and between
     *     two sounds on beats the nearer one is kept. Whole bars from a
     *     lead-in come round to the same place in the beat, so the loop
     *     still keeps it;
     *   magnified, the start where it is let go, and when that is within an
     *     eighth of a beat of one, a beat falls there (the owner, zoomed in on
     *     where the music begins: "how do I tell it where the beginning is?
     *     When I take it to the beginning it just snaps to a different spot";
     *     of the mock, "All yes"). A tapped beat is rarely on the music to the
     *     hundredth (on the mock's song, 45ms off), and zoomed in the note can
     *     be seen. Further off, a lead-in, the beat stays where it was, or
     *     every mark would leave its drum. The tempo keeps its beats a minute,
     *     and where they came from (heard, tapped or the end's): every beat,
     *     bar and snap after counts from that start, and the end follows as
     *     above. Tapped again, the beat is the taps' own;
     *   the end on whole beats the same way, counted from the start
     *     wherever it is: dragging the end never moves a start you have set;
     *   magnified, THE END SETS THE TEMPO (from the Wizard's "click the end
     *     of the first bar"; of the mock, "All yes"): an end let go within an
     *     eighth of a beat of 4, 8, 16 or 32 beats stays, and the beat
     *     becomes the one that makes the loop exactly that many, counted
     *     from its start and heard to where it comes round (a smooth
     *     restart's length before the handle). A live band or an old record
     *     between whole tempos can be matched: tapped, a tempo is whole beats
     *     a minute. It is by: 'end', to the thousandth, no longer the one
     *     heard; a note says so, and its Undo puts the beat back. Further
     *     off, it settles on the nearest beat as above.
     * In the Restart view, a close-up (`pxPerSec`, its scale), an end let go
     * within SNAP_PX of a beat settles on it instead: the loop detail's rule,
     * which the Restart view took over. The loop slid along the song, or sent
     * by a tap on the whole song, starts on a beat (beatFor). Either way the
     * end is where the loop comes round, a smooth restart's length before the
     * handle. The switch off, nothing settles. Typed and stepped ends never
     * do, nor a locked loop's. */
    function snapOn() { var tp = tempo(); return !!tp && tp.snap !== false; }
    // Where a start let go at `t` lands instead of the nearest beat `on`, or
    // null: where the music begins after a silence, when `t` is in the
    // silence and the music is nearer than `on`, or when `on` is in it, or
    // when `t` is up to half a beat into the music. A sound that begins
    // within an eighth of a beat of one lands on that beat, so music on the
    // beat snaps as it did. A silence is a hundredth of the song's loudest
    // (-40dB) or less on every channel for HUSH or more, or from the song's
    // own start, read off the samples: a level's blocks reach past a silence's
    // edge, and a beat where the music stops would read as sound.
    var QUIET = 0.01, HUSH = 0.15, STEP = 0.01;
    function soundAt(t, on, tp) {
      var MT = global.SkriblMusicTimeline, buf = h.buffer && h.buffer();
      if (!MT || !buf) return null;
      var P = (tl && tl.peaks && tl.peaks()) || null;
      if (!P || P.buffer !== buf) P = MT.peaksOf(buf);
      var sr = buf.sampleRate, n = buf.length, dur = buf.duration, p = 60 / tp.bpm, low = QUIET * P.top, ch = [], o = null, b, j;
      for (j = 0; j < buf.numberOfChannels; j++) ch.push(buf.getChannelData(j));
      var hit = function (i) { for (var c = 0; c < ch.length; c++) if (ch[c][i] >= low || ch[c][i] <= -low) return true; return false; };
      var loud = function (x) {
        for (var i = Math.max(0, Math.floor(x * sr)), e = Math.min(n, Math.ceil((x + STEP) * sr)); i < e; i++) if (hit(i)) return true;
        return false;
      };
      // The silence holding x, from where it began to where the sound comes, or null.
      var hush = function (x) {
        x = Math.max(0, x);
        if (loud(x)) return null;
        var a = x, e = x;
        while (e < dur && !loud(e)) e += STEP;
        while (a > 0 && !loud(a - STEP)) a -= STEP;
        return e < dur && (a <= 0 || e - a >= HUSH) ? e : null;
      };
      var mine = hush(t);
      if (mine != null && Math.abs(mine - t) < Math.abs(on - t)) o = mine;
      else if (loud(t)) {
        for (b = t; b > 0 && t - b <= p / 2 && loud(b - STEP); b -= STEP);
        if (t - b <= p / 2 && (b <= 0 || hush(b - STEP) != null)) o = b;
      }
      if (o == null) o = hush(on);
      if (o == null) return null;
      // To the sample: the first that sounds from where the walk stopped.
      for (j = Math.max(0, Math.floor(o * sr)); j < n && !hit(j); j++);
      o = j / sr;
      var q = tp.phase + Math.round((o - tp.phase) / p) * p;
      return Math.abs(o - q) <= p / 8 && q >= 0 ? q : o;
    }
    // The whole beats nearest `len` heard that `room` seconds and the cap
    // hold, the loop no shorter than its least, or 0.
    function beatsFor(len, room) {
      var top = Math.min(T.MAX_LOOP_SECONDS, room) + EPS, k = Math.max(1, Math.round(len / beatSecs()));
      while (k > 1 && lenFor(k) > top) k--;
      while (lenFor(k) < T.MIN_LOOP_SECONDS - EPS) k++;
      return lenFor(k) <= top ? k : 0;
    }
    function snap(which, pxPerSec, zoomed) {
      if (!snapOn() || locked || !h.hasTrack()) return;
      var tp = tempo(), p = beatSecs(), t = h.trim(), n, k;
      var state = { start: t.start, end: t.end, duration: t.duration };
      if (!pxPerSec && which === 'start') {
        var on = tp.phase + Math.round((t.start - tp.phase) / p) * p, first = zoomed ? null : soundAt(t.start, on, tp);
        var s = zoomed ? t.start : first != null ? first : on;
        if (s < -EPS) s += p;
        s = Math.max(0, s);
        if (zoomed && h.setTempo && Math.abs(t.start - on) <= p / 8) {
          var ns = copyOf(tp);
          ns.phase = Math.round(s * 10000) / 10000;
          setTempo(ns);
        }
        k = beatsFor(heard({ start: s, end: t.end }, h.crossfade()), t.duration - s);
        // No whole beats fit from that beat: the start settles alone.
        n = k ? { start: s, end: s + lenFor(k) } : T.setHandle(state, 'start', s, 'constrain');
      } else if (!pxPerSec) {
        // The loop stays as it is, so the room it needs is already there.
        var hz = heard(t, h.crossfade()), kz = 0;
        if (zoomed && h.setTempo) counts().forEach(function (c) { if (Math.abs(hz - c * p) <= p / 8) kz = c; });
        var bpm = kz ? Math.round(60 * kz / hz * 1000) / 1000 : 0;
        if (kz && Math.abs(hz - kz * p) > EPS && bpm >= 30 && bpm <= 300) {
          var nt = copyOf(tp);
          nt.bpm = bpm; nt.phase = t.start; nt.by = 'end'; delete nt.heard;
          setTempo(nt);
          h.refresh();
          endSaid(tp, nt, kz);
          return;
        }
        k = beatsFor(hz, t.duration - t.start);
        if (!k) return;
        n = T.setHandle(state, 'end', t.start + lenFor(k), 'constrain');
      } else {
        var fold = Math.min(h.crossfade() / 1000, (t.end - t.start) / 2);
        var at = which === 'start' ? t.start : t.end - fold;
        var beat = tp.phase + Math.round((at - tp.phase) / p) * p;
        if (!(Math.abs(beat - at) * pxPerSec <= SNAP_PX)) return;
        n = T.setHandle(state, which, which === 'start' ? beat : beat + fold, 'slide');
      }
      if (near(n.start, t.start) && near(n.end, t.end)) return;
      glideTo(n.start, n.end);
    }
    // What the end's tempo says, and the way back: Undo puts the beat back as
    // it was (heard, tapped or an end's), the end staying where it was let
    // go, unless the beat has changed again since.
    function endSaid(was, now, k) {
      if (!h.say) return;
      h.say('The beat fits your loop now: ' + bpmSays(now) + ' a minute, ' + k + ' beats.', {
        label: 'Undo',
        onClick: function () {
          var cur = tempo();
          if (!cur || cur.bpm !== now.bpm || cur.phase !== now.phase) return;
          setTempo(was);
          h.refresh();
          changed();
        }
      });
    }
    // Where a loop of `len` starting near `start` starts on a beat: the
    // nearest beat, or at either end of the song the one on the side there is
    // room. `start` itself with the switch off or no tempo, or with no room
    // either side.
    function beatFor(start, len) {
      var tp = tempo(), p = beatSecs(), d = h.trim().duration;
      if (!snapOn()) return start;
      var beat = tp.phase + Math.round((start - tp.phase) / p) * p;
      if (beat + len > d + EPS) beat -= p;
      if (beat < -EPS) beat += p;
      return beat < -EPS || beat + len > d + EPS ? start : Math.max(0, beat);
    }
    // A slid loop, let go: with a tempo its start settles on the nearest beat.
    function onBeat() {
      if (!h.hasTrack()) return;
      var t = h.trim(), len = t.end - t.start, beat = beatFor(t.start, len);
      if (Math.abs(beat - t.start) < EPS) return;
      glideTo(beat, beat + len);
    }

    /* ---- The timeline (lib/musictimeline.js): the drawing stays put and the
     * song slides under it. Its ends are the loop's; let go, they settle as
     * above. ---------------------------------------------------------------- */
    // "3s", "8.4s", and over a minute "1:05" (it read "1:05s").
    function laneName(secs) { return 'Your ' + work + ' \u00b7 ' + (secs > 0 ? lasts(secs) : 'nothing drawn yet'); }
    var tl = global.SkriblMusicTimeline ? global.SkriblMusicTimeline.create($('musicTimeline'), {
      trim: h.trim, buffer: h.buffer, hasTrack: h.hasTrack, crossfade: h.crossfade, tempo: tempo,
      lane: h.lane, laneKey: h.laneKey, pageArt: h.pageArt, laneHeight: h.laneHeight,
      name: once ? function () { return ''; } : laneName, still: still,
      edge: function (which, t) { setEdge(which, t, 'constrain'); },
      slide: slideTo,
      // A tap on the whole song: the loop glides there, starting on a beat.
      jump: function (start) {
        var t = h.trim(), len = t.end - t.start, s0 = beatFor(Math.max(0, Math.min(t.duration - len, start)), len);
        glideTo(s0, s0 + len);
      },
      letGo: function (kind, which, zoomed) { if (kind === 'end') snap(which, 0, zoomed); else onBeat(); changed(); },
      // A line held in the lane, while the drawing follows its music: where it
      // is let go is where it goes (null: tapped where it was put, let go).
      line: h.follow ? { on: function () { return !!following(); }, art: h.lineArt, says: moment, perTurn: perTurn, marks: marksNow, put: markLine, places: placesNow,
        pick: function (n) { takeLine(n); if (tl) tl.showLine(n); }, picked: function () { return inHand; },
        done: function () { changed(); sync(); } } : null,
      // The taller box keeps Hear the loop where the thumb is, and the
      // timeline's top under the header.
      anchor: function () { return $('previewLoopBtn'); },
      ceiling: function () { return headerFoot(); }
    }) : null;

    /* ---- The Restart view (lib/musicrestart.js), in the Restart door: the
     * end beside the start. Its sides move the ends as the loop detail's
     * handles did, and its dot is the smooth restart's length. ------------ */
    var rv = global.SkriblMusicRestart ? global.SkriblMusicRestart.create($('musicRestart'), {
      trim: h.trim, buffer: h.buffer, hasTrack: h.hasTrack, crossfade: h.crossfade, tempo: tempo,
      cut: cutNow,
      edge: function (which, t) { setEdge(which, t, 'slide'); },
      blend: function (ms) { setFade(ms); touched(); h.refresh(); },
      letGo: function (what) {
        if (what === 'blend') { changed(); rejoin(); return; }
        snap(what, rv.half() / rv.window);
        changed();
      }
    }) : null;

    /* ---- THE TIMELINE FOLLOWS YOU (the owner, of Exact times: "what it edits
     * is out of view on phone, right?"; of the mock, B; of its first strips,
     * "the loop is too small", twice; then "Yeah"). While the timeline is
     * scrolled up under the header, a copy of it stays there, the drawer's
     * width: the loop and a little of the song either side (a seventh of its
     * length or a beat, whichever is more), the beat marked as the timeline
     * marks it, the two ends, and the one line's length and beats. A press
     * moves an end at once; then the copy eases to frame the new loop, as the
     * timeline eases to its framing when an end is let go. It glides in and
     * away, at once under Reduce Motion, and a tap on it takes the page back
     * up to the timeline. It is fixed to the screen, so it moves to the
     * page's end: a fixed box inside a drawer that transforms rides with it. */
    var follow = $('musicFollow'), fwWords = $('musicFollowWords'), fwCv = $('musicFollowCanvas'), tlRoot = $('musicTimeline');
    var fwOn = false, fwView = null, fwRaf = 0, fwLast = 0, fwPeaks = null;
    if (follow && follow.parentNode !== document.body) document.body.appendChild(follow);
    function headerFoot() { var D = global.SkriblDrawerDetent; return D && D.stuckBottom ? D.stuckBottom() : 0; }
    function fwFrame(t, p) {
      var m = Math.max((t.end - t.start) / 7, p || 0.5), v0 = Math.max(0, t.start - m), v1 = Math.min(t.duration, t.end + m);
      return [v0, Math.max(0.01, v1 - v0)];
    }
    // One frame of the copy; true while it is still easing to its framing.
    function fwDraw(dt) {
      var t = h.trim(), tp = tempo(), p = tp ? 60 / tp.bpm : 0, len = heard(t, h.crossfade());
      var html = '<b>' + (isSong(t) ? lasts(len) : len.toFixed(2) + 's') + '</b>' + (isWhole(t) ? ' · the whole song' : p > 0 ? ' · ' + beatWords(len / p) : '');
      if (fwWords && fwWords._html !== html) { fwWords.innerHTML = html; fwWords._html = html; }
      var w = fwCv ? fwCv.clientWidth : 0, hh = fwCv ? fwCv.clientHeight : 0, dpr = global.devicePixelRatio || 1;
      if (!(w > 0) || !(hh > 0)) return false;
      if (fwCv.width !== Math.round(w * dpr) || fwCv.height !== Math.round(hh * dpr)) { fwCv.width = Math.round(w * dpr); fwCv.height = Math.round(hh * dpr); }
      var want = fwFrame(t, p);
      if (!fwView || still()) fwView = want.slice();
      else { var e = 1 - Math.exp(-(dt || 16) / 110); fwView[0] += (want[0] - fwView[0]) * e; fwView[1] += (want[1] - fwView[1]) * e; }
      var easing = Math.abs(want[0] - fwView[0]) > 1e-4 || Math.abs(want[1] - fwView[1]) > 1e-4;
      if (!easing) fwView = want.slice();
      var v0 = fwView[0], span = fwView[1], X = function (s) { return (s - v0) / span * w; };
      var st = global.getComputedStyle(follow), tok = function (n) { return st.getPropertyValue(n).trim(); };
      var acc = tok('--accent'), ink = tok('--accent-ink'), line = tok('--menu-card-line'), paper = tok('--menu-paper');
      var x = fwCv.getContext('2d');
      function rr(a, b, c, d, r) { x.beginPath(); if (x.roundRect) x.roundRect(a, b, c, d, r); else x.rect(a, b, c, d); }
      x.setTransform(dpr, 0, 0, dpr, 0, 0);
      x.clearRect(0, 0, w, hh);
      rr(0.5, 0.5, w - 1, hh - 1, 10); x.fillStyle = paper; x.fill(); x.strokeStyle = line; x.lineWidth = 1; x.stroke();
      x.save(); rr(0, 0, w, hh, 10); x.clip();
      x.fillStyle = acc; x.globalAlpha = 0.16; x.fillRect(X(t.start), 0, X(t.end) - X(t.start), hh); x.globalAlpha = 1;
      // The song as the timeline draws it, from its own peaks.
      var MT = global.SkriblMusicTimeline, buf = h.buffer && h.buffer(), P = (tl && tl.peaks && tl.peaks()) || fwPeaks;
      if (MT && buf && (!P || P.buffer !== buf)) P = fwPeaks = MT.peaksOf(buf);
      if (P) {
        for (var px = 0; px < w; px += 2) {
          var u0 = v0 + px / w * span, u1 = v0 + (px + 2) / w * span;
          if (u1 < 0 || u0 > t.duration) continue;
          var v = MT.peakOf(P, Math.max(0, u0), Math.min(t.duration, u1)), hg = Math.max(1, v * (hh / 2 - 12));
          x.globalAlpha = u1 > t.start && u0 < t.end ? 1 : 0.3;
          x.fillRect(px, hh / 2 + 2 - hg, 1.5, hg * 2);
        }
      }
      // The beat, as the timeline marks it: bigger on each bar from the loop's start.
      if (p > 0) {
        var k0 = Math.round((t.start - tp.phase) / p), nb = inBar(tp);
        x.fillStyle = ink;
        var ppb = p / span * w;   // too close to tell apart, bars; then every fourth (as the timeline)
        for (var kb = Math.ceil((v0 - tp.phase) / p); tp.phase + kb * p <= v0 + span; kb++) {
          var bar = ((kb - k0) % nb + nb) % nb === 0;
          if (ppb < 6 && !bar || ppb * nb < 6 && (kb - k0) % (4 * nb)) continue;
          x.globalAlpha = bar ? 0.9 : 0.6;
          x.beginPath(); x.arc(X(tp.phase + kb * p), 8, bar ? 2.6 : 1.8, 0, 7); x.fill();
        }
      }
      // The two ends, each with its tab at the foot, as the timeline's: the
      // line as sharp as its (SkriblMusicTimeline.edge), on the canvas's pixels.
      x.globalAlpha = 1; x.fillStyle = acc;
      var edges = [t.start, t.end].map(function (s) {
        var ln = MT && MT.edge ? MT.edge(X(s), dpr, 0) : [Math.round(X(s)) - 1, 2], mid = ln[0] + ln[1] / 2;
        x.fillRect(ln[0], 0, ln[1], hh);
        rr(mid - 7, hh - 10, 14, 10, 4); x.fill();
        return ln;
      });
      x.restore();
      // What is painted, for whoever asks (the harness): the framing, the ends, the words.
      follow._painted = { view: [v0, span], start: X(t.start), end: X(t.end), edges: edges, width: w, words: fwWords ? fwWords.textContent : '' };
      return easing;
    }
    function fwStep(now) {
      fwRaf = 0;
      if (!fwOn) return;
      var dt = fwLast ? Math.min(64, now - fwLast) : 16;
      fwLast = now;
      if (fwDraw(dt)) fwRaf = global.requestAnimationFrame(fwStep);
    }
    // Shown while the timeline is laid out (the drawer open on a song) and
    // above the header's foot; placed under the header, the card's width.
    // A fixed box's left counts from where the page's scrollbar gutter ends
    // (styles.css, scrollbar-gutter: 10px in on this box's desk, more on
    // Windows), not from the screen's edge: that offset is measured, so the
    // copy sits on the card wherever the gutter is.
    function fwPlace() {
      if (!follow || !tlRoot) return;
      // (With no song, or its drawer shut, there is nothing to follow, so nothing is asked of the page: it is asked on every scroll.)
      var may = !!h.hasTrack() && !tlRoot.closest('[hidden]'), foot = may ? headerFoot() : 0, r = may && tlRoot.getBoundingClientRect();
      var want = may && tlRoot.offsetParent !== null && r.height > 0 && r.bottom < foot + 4;
      if (want) {
        var card = tlRoot.closest('.media-card') || tlRoot.parentElement, c = card.getBoundingClientRect();
        var gutter = follow.getBoundingClientRect().left - (parseFloat(global.getComputedStyle(follow).left) || 0);
        follow.style.left = (c.left - gutter) + 'px'; follow.style.width = c.width + 'px'; follow.style.top = foot + 'px';
      }
      if (want !== fwOn) {
        fwOn = want;
        if (want) fwView = null;
        follow.classList.toggle('on', want);   // hidden, it is out of reach and unread (visibility)
      }
      if (fwOn && !fwRaf) { fwLast = 0; fwRaf = global.requestAnimationFrame(fwStep); }
    }
    // Placed again on any scroll (the page's, or a drawer's own), a new
    // screen size, and the timeline or the card changing size: a drawer
    // closing takes the timeline out of the layout without a scroll.
    if (follow && tlRoot) {
      follow.addEventListener('click', function () { tlRoot.scrollIntoView({ block: 'center', behavior: still() ? 'auto' : 'smooth' }); });
      document.addEventListener('scroll', fwPlace, { passive: true, capture: true });
      global.addEventListener('resize', fwPlace);
      if (global.visualViewport) global.visualViewport.addEventListener('resize', fwPlace);
      if (global.ResizeObserver) {
        var fwRo = new global.ResizeObserver(fwPlace);
        fwRo.observe(tlRoot);
        if (tlRoot.closest('.media-card')) fwRo.observe(tlRoot.closest('.media-card'));
      }
    }

    /* ---- - and +: how far each press moves. --------------------------------
     * One pill under the times, Each press: 0.01s, 0.1s, and a bar once there
     * is a tempo, opening out beside them (the owner, asking how to change the
     * step after it went automatic; it had been Each tap, with five steps).
     * Faded until then, as a dimmed button is, it read 2.5:1 (verify_onepill).
     * Untouched it is a bar while Snap to the beat is on, and today's step,
     * 0.1s, otherwise; a new song starts untouched. Each button's name says
     * the step too. Only the edges' buttons carry data-which. */
    var nudges = [].slice.call(document.querySelectorAll('.nudge-btn[data-which]'));
    var stepSeg = $('musicStepSeg'), stepBtns = stepSeg ? [].slice.call(stepSeg.querySelectorAll('button[data-step]')) : [];
    var stepPick = null;   // null untouched, else '0.01', '0.1' or 'bar'
    function stepKey() {
      if (stepPick === '0.01' || stepPick === '0.1') return stepPick;
      if (stepPick === 'bar') return beatSecs() > 0 ? 'bar' : '0.1';
      return snapOn() ? 'bar' : '0.1';
    }
    function stepNow() { var k = stepKey(); return k === 'bar' ? inBar(tempo()) * beatSecs() : parseFloat(k); }
    function syncSteps() {
      var p = beatSecs(), k = stepKey();
      nudges.forEach(function (b) {
        var w = (b.dataset.which === 'start' ? 'Start' : 'End') + ' of loop, ' + (k === 'bar' ? 'a bar' : k + 's') + ' '
          + (parseFloat(b.dataset.amount) > 0 ? 'later' : 'earlier');
        if (b.getAttribute('aria-label') !== w) b.setAttribute('aria-label', w);
      });
      stepBtns.forEach(function (b) {
        var on = b.dataset.step === k, gone = b.dataset.step === 'bar' && !(p > 0);
        if (b.classList.contains('on') !== on) b.classList.toggle('on', on);
        if (b.hidden !== gone) { b.hidden = b.disabled = gone; if (!gone) glideIn(b, 'x'); }
        var t = b.dataset.step === 'bar' && !gone ? 'A bar, ' + (inBar(tempo()) * p).toFixed(2) + 's' : '';
        if ((b.getAttribute('title') || '') !== t) { if (t) b.setAttribute('title', t); else b.removeAttribute('title'); }
      });
    }
    stepBtns.forEach(function (b) {
      b.addEventListener('click', function () {
        if (b.disabled) return;
        stepPick = b.dataset.step;
        syncSteps();
      });
    });
    nudges.forEach(function (b) {
      b.addEventListener('click', function () {
        var which = b.dataset.which, dir = parseFloat(b.dataset.amount);
        // A NaN step would corrupt the edge and make the clamp reset the loop.
        if (!h.hasTrack() || (which !== 'start' && which !== 'end') || !isFinite(dir)) return;
        var t = loopNow();
        setEdge(which, (which === 'start' ? t.start : t.end) + dir * stepNow(), 'slide');
        changed();
      });
    });

    // Typed times, to the thousandth. A time that is not one puts the loop's
    // own time back.
    var times = [].slice.call(document.querySelectorAll('#musicDetail .mt-time'));
    function syncTimes(force) {
      var t = h.trim(), ok = h.hasTrack();
      times.forEach(function (inp) {
        if (!force && document.activeElement === inp) return;
        inp.value = ok ? (inp.dataset.edge === 'start' ? t.start : t.end).toFixed(3) : '';
      });
    }
    times.forEach(function (inp) {
      inp.addEventListener('change', function () {
        var v = parseTime(inp.value);
        if (h.hasTrack() && v != null) { setEdge(inp.dataset.edge, v, 'slide'); changed(); }
        syncTimes(true);
      });
      inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); inp.blur(); } });
    });

    var lock = $('musicLock'), lockSub = $('musicLockSub');
    function syncLock() {
      setOn(lock, locked);
      if (lockSub) lockSub.textContent = locked
        ? 'On: moving one end moves the other, so the loop stays ' + (h.trim().end - h.trim().start).toFixed(3) + 's.'
        : 'When on, moving one end moves the other.';
    }
    if (lock) lock.addEventListener('click', function () { locked = !locked; syncLock(); });

    /* ---- Skribl's pick, and the way back to it. ---------------------------- */
    function fadeFor(len) { return Math.max(0, Math.min(PICK_FADE_MS, Math.floor(len * 1000 / 4 / 5) * 5)); }
    // EARS (lib/musicears.js): what Skribl heard in a new song, once. `earsHeard`
    // is null until it has listened, and false when there is no steady beat.
    // `pickedNew` is the pick a new song started on, while the loop is still it,
    // and `beatsPick` the one Beats made (below).
    // THEY COME ONCE THE PAGE IS UP (_skribl_vendor.html), so a first open does
    // not wait for them; a song added sooner asks for them then, and is heard
    // as they arrive. Where they cannot come (no network, a host's policy) the
    // pick stands as it was set, as it did where there were none.
    var ears = null, earsFor = null, earsHeard = null, earsKey = '', earsPick = null, pickedNew = null, beatsPick = null;
    function earsCome() {
      if (global.SkriblEars || !global.skriblLoadVendor || !(global.SKRIBL_VENDOR || {}).ears) return Promise.resolve();
      return global.skriblLoadVendor('ears').catch(function () {});
    }
    function listenTo(buf) {
      if (!buf || buf === earsFor) return;
      if (ears) ears.cancel();
      earsFor = buf; earsHeard = null; earsKey = ''; beatsPick = null;
      function listen() {
        ears = global.SkriblEars.listen(buf, function (H) {
          ears = null;
          if (earsFor !== buf) return;
          earsHeard = global.SkriblEars.steady(H) ? H : false;
          heardIt();
        });
      }
      if (global.SkriblEars) listen();
      else {
        var off = false, p = pickedNew;
        ears = { cancel: function () { off = true; } };
        earsCome().then(function () {
          if (off || earsFor !== buf) return;
          if (global.SkriblEars) { listen(); return; }
          ears = null;
          if (p && p === pickedNew && p.fits && isPick(p) && h.fitted) h.fitted();
          sync();
        });
      }
      syncTap();
    }
    (function () {
      function idle() { if (global.requestIdleCallback) global.requestIdleCallback(earsCome, { timeout: 4000 }); else setTimeout(earsCome, 1200); }
      if (document.readyState === 'complete') idle(); else global.addEventListener('load', idle, { once: true });
    }());
    function forgetEars() {
      if (ears) ears.cancel();
      ears = null; earsFor = null; earsHeard = null; earsKey = ''; earsPick = null; pickedNew = null; beatsPick = null;
    }
    // Skribl's pick with ears, for the drawing's length as it is: whole bars
    // nearest it on the Pad (the owner's pick), the longest that fits otherwise.
    // In the tempo's bar once there is a tempo (the one heard, or set in the
    // Beat door), in the bar heard before.
    function earsPickFor(secs, d) {
      if (!earsHeard) return null;
      var tp = tempo(), bar = tp ? inBar(tp) : earsHeard.bar, key = secs.toFixed(3) + '|' + d.toFixed(3) + '|' + bar;
      if (key !== earsKey) {
        earsKey = key;
        earsPick = global.SkriblEars.pick(earsHeard, { duration: d, target: secs > 0 ? secs : T.LOOP_SECONDS,
          maxLoop: T.LOOP_SECONDS, minLoop: T.MIN_LOOP_SECONDS, fadeMs: PICK_FADE_MS, bar: bar });
      }
      return earsPick;
    }
    // The beat as heard, for a loop that is not Skribl's pick: its pace, where
    // a beat falls, and three to a bar when it was heard so.
    function heardTempo(H) {
      var tp = { bpm: Math.round(H.bpm * 1000) / 1000, phase: Math.round(H.phase * 10000) / 10000, heard: true };
      if (H.bar === 3) tp.bar = 3;
      return tp;
    }
    function fromEars(P, secs) {
      var tp = { bpm: Math.round(P.bpm * 1000) / 1000, phase: Math.round(P.phase * 10000) / 10000, heard: true }, was = tempo();
      if (P.bar === 3) tp.bar = 3;
      // a bar set by you, which the pick counted in, stays yours
      if (was && was.barBy === 'you' && inBar(was) === (P.bar || 4)) tp.barBy = 'you';
      return { start: P.start, end: P.end, ms: PICK_FADE_MS, fits: secs > 0 && near(P.heard, secs), tempo: tp };
    }
    // `drawing`: the drawing's length when the caller has it (sync, below).
    function pickNow(drawing) {
      var d = h.trim().duration;
      if (!(d > 0)) return null;
      var secs = !h.fitsByDefault ? 0 : drawing != null ? drawing : h.drawingSeconds(), ms, end;
      var P = earsPickFor(secs, d);
      if (P) return fromEars(P, secs);
      if (secs > 0) { ms = fadeFor(secs); end = Math.min(T.LOOP_SECONDS, T.loopLength(secs + ms / 1000, d)); }
      else { end = Math.min(d, T.LOOP_SECONDS); ms = fadeFor(end); }
      return { start: 0, end: end, ms: ms, fits: secs > 0 && near(heard({ start: 0, end: end }, ms), secs) };
    }
    // The loop's length in whole bars of the beat, 4, 8, 16 or 32 (3, 6, 12
    // or 24 in three), or 0.
    function countOf() {
      var p = beatSecs();
      if (!(p > 0) || !h.hasTrack()) return 0;
      var n = heard(loopNow(), h.crossfade()) / p, c = Math.round(n);
      return counts().indexOf(c) >= 0 && Math.abs(n - c) < 0.01 ? c : 0;
    }
    function isPick(p) {
      var t = loopNow();
      return !!p && near(t.start, p.start) && near(t.end, p.end) && h.crossfade() === p.ms;
    }
    // A pick, set: the loop, its smooth restart, and with ears the beat heard.
    function setPick(p) {
      var was = h.crossfade();
      stopGlide();
      setTrim(p.start, p.end);
      setFade(p.ms);
      if (p.tempo && h.setTempo) setTempo(p.tempo);
      h.refresh();
      changed();
      if (was !== p.ms) rejoin();
    }
    // On a new song, from each editor's add (never a restore): today's pick at
    // once, and Skribl listens. Until it has, nothing says the loop fits
    // (the Pad's toast): with a beat it becomes whole bars.
    function applyPick() {
      forgetEars();
      var p = pickNow();
      if (!p || !h.hasTrack()) return null;
      // where a new song starts: not a step
      quietly(function () { setPick(p); });
      pickedNew = p;
      if (h.buffer && h.buffer()) listenTo(h.buffer());
      return { start: p.start, end: p.end, ms: p.ms, fits: false };
    }
    // Heard: the loop glides to the pick with ears, and the beat is the one
    // heard, if nothing changed meanwhile. A loop moved or a beat tapped, and
    // the pick is left as it is (the way back goes to the heard one).
    // HEARD IS KEPT (the owner's yes, after v330: "It finds a beat, just not
    // in flip"): a beat Skribl heard is the song's, not the loop's. A loop
    // moved before Skribl had listened (a two-minute song takes a few seconds
    // on a phone), no pick that fits, or a song a draft brought back with no
    // beat: the loop stays where it is and the beat heard is set, so the
    // magnet, the click and Beats have it. It was dropped, the magnet stayed
    // grey, and the line said to tap one. A tapped beat stays the person's.
    function heardIt() {
      var tp = tempo(), p = pickedNew && isPick(pickedNew) && !(tp && !tp.heard) ? pickNow() : null;
      if (p && p.tempo) {
        pickedNew = p;
        // Skribl's own: where the song starts, not a step
        quietly(function () {
          if (h.setTempo) setTempo(p.tempo);
          setFade(p.ms);
        });
        glideTo(p.start, p.end, null, true);
      } else if (!tp && earsHeard && h.hasTrack()) {
        quietly(function () { if (h.setTempo) setTempo(heardTempo(earsHeard)); });
        if (h.refresh) h.refresh();
        if (h.changed) h.changed();
      }
      // what applyPick held back: the loop is as long as the drawing
      if (p && p.fits && h.fitted) h.fitted();
      sync();
    }
    // Any change made here to the loop: a settle still gliding would undo it.
    function touched() { stopGlide(); retime(); }
    /* ---- The one line: "4.00s · 8 beats · fits your drawing", or "1:39 · the
     * whole song · your drawing lasts as long". What is heard each time round,
     * to the hundredth (a song, as a clock); the beats once there is a tempo;
     * against the drawing once there is one. A loop that was the pick and is
     * not now, because the drawing changed, says only that: shorter or longer
     * than the drawing, and the Length door has the way back. Nobody is told
     * they did something. `secs`: the drawing's length. A gift's tune never
     * goes round, so with nothing else to say the line says it plays once,
     * where a loop's says loop: words follow what it does. */
    var pickLine = $('musicPickLine'), pickText = $('musicPickText');
    function against(len, secs) {
      if (!(secs > 0)) return '';
      if (following()) { var n = timesNow(len, secs); return 'your ' + work + (n > 1 ? ' lasts ' + n + ' times round' : ' lasts as long'); }
      if (isSong(h.trim()) && len > secs && !near(len, secs)) return h.follow ? 'plays on after your ' + work : 'your ' + work + ' goes round under it';
      if (near(len, secs)) return 'fits your ' + work;
      return (len < secs ? 'shorter' : 'longer') + ' than your ' + work;
    }
    function syncLine(secs) {
      if (!pickLine) return;
      pickLine.hidden = !h.hasTrack();
      if (pickLine.hidden) return;
      var len = heard(h.trim(), h.crossfade()), p = beatSecs(), song = isSong(h.trim()), beats = p > 0 ? beatWords(len / p) : '', vs = against(len, secs);
      // LISTENING, louder (the owner: "if it is significant then accentuate
      // it"; a two-minute song takes a few seconds on a mid-range phone):
      // where the beats will be, "listening for the beat" in the accent's
      // ink; under 350px "listening…", so it keeps to its row
      // (styles.css).
      var listen = !beats && !tempo() && !!ears ? '<span class="mt-pick-listen">listening'
        + '<span class="mt-pick-long"> for the beat</span><span class="mt-pick-short">\u2026</span></span>' : '';
      if (!listen && isWhole(h.trim())) beats = 'the whole song';
      // what it is against the drawing in a span of its own: on a narrow
      // phone it takes its own row, whatever it says (styles.css)
      var html = '<b>' + (song ? lasts(len) : len.toFixed(2) + 's') + '</b>' + (beats ? ' · ' + beats : listen ? ' · ' + listen : '')
        + (vs ? '<span class="mt-pick-vs"><span class="mt-pick-sep"> · </span>' + vs + '</span>' : beats || listen || song ? '' : once ? ' · plays once' : ' loop');
      if (pickText && pickText._html !== html) { pickText.innerHTML = html; pickText._html = html; }
    }

    /* ---- LENGTH: Skribl's pick, As long as my drawing and Whole song. -----
     * The draw drawer's three choices in the Length door, the one the loop is
     * lit, as the door's tile says. Where two are the same loop (the Pad's
     * pick without ears is as long as the drawing, a short song's is the
     * whole song) the one pressed last is lit, so a press always answers;
     * otherwise Skribl's pick before Fit before Whole song. One is lit at a
     * time, and the one line says the rest. Each says what it makes:
     * the pick its length, in beats when the beat is Skribl's, and lit, the
     * loop's own (a count tapped on Beats is Skribl's pick for that many
     * beats); Fit the drawing's; Whole song the song's, or its first ten
     * minutes. (It was Longest loop, the first 20s of most songs, until the
     * owner's "All yes", Dec 22, to the whole-song mock.)
     * While a song a draft brought back is heard again, the pick waits,
     * listening: until then it is the one without ears.
     * As long as my drawing: what is heard as long as the drawing, its start
     * kept unless that would run it past the song's end (it was Match Drawing
     * Time, then Fit my drawing until Dec 22, when Follow the music came to
     * fit the drawing). Whole song: the song from its top to its end, played
     * through once, so with no smooth restart; and a drawing follows it, for as
     * long as it lasts, unless Follow the music was turned off by hand. */
    var pickCard = $('musicPickCard'), pickSub = $('musicPickSub');
    var fit = $('matchDrawingBtn'), fitSub = $('musicFitSub');
    var whole = $('musicWholeBtn'), wholeName = $('musicWholeName'), wholeSub = $('musicWholeSub');
    // `chosen`: the card pressed last, lit while it is still the loop, for
    // the song it was pressed on.
    var litNow = null, chosen = null, chosenFor = null;
    function lengthLit() { return litNow; }
    function choose(k) { chosen = k; chosenFor = h.buffer ? h.buffer() : null; }
    // A loop's length heard, in beats of `tp`, or in seconds.
    function lengthOf(t, ms, tp) {
      var len = heard(t, ms);
      return tp && tp.bpm > 0 && !isSong(t) ? beatWords(len * tp.bpm / 60) : lasts(len);
    }
    function lit(el, on) {
      if (!el) return;
      if (el.classList.contains('active') !== on) el.classList.toggle('active', on);
      el.setAttribute('aria-pressed', String(on));
    }
    var rowSays = null;
    function syncLength(secs) {
      var t = h.trim(), ok = h.hasTrack(), d = t.duration, ms = h.crossfade(), row = ok ? songOf(t) : null;
      if (row !== rowSays) { rowSays = row; if (ok) h.syncRow(); }
      if (secs == null) secs = ok ? h.drawingSeconds() : 0;
      syncLine(secs);
      var longest = Math.min(d, T.MAX_LOOP_SECONDS), P = ok ? pickNow(secs) : null, hold = !!ears && !pickedNew;
      var is = { pick: !hold && (isPick(P) || isPick(beatsPick)), fit: secs > 0 && near(heard(t, ms), secs),
                 whole: near(t.start, 0) && near(t.end, longest) };
      var c = chosen && chosenFor === (h.buffer ? h.buffer() : null) ? chosen : null;
      litNow = !ok ? null : c && is[c] ? c
        : is.pick ? 'pick' : is.fit ? 'fit' : is.whole ? 'whole' : null;
      if (pickCard) {
        pickCard.disabled = !ok || hold || !P;
        lit(pickCard, litNow === 'pick');
        var tp = tempo(), w = !ok ? '' : hold ? 'Listening\u2026'
          : litNow === 'pick' ? lengthOf(loopNow(), ms, tp && tp.heard ? tp : null)
          : P ? lengthOf(P, P.ms, P.tempo || null) : '';
        if (pickSub && pickSub.textContent !== w) pickSub.textContent = w;
      }
      if (fit) {
        fit.disabled = !ok || !(secs > 0);
        lit(fit, litNow === 'fit');
        if (fitSub) fitSub.textContent = secs > 0 ? lasts(secs) : "once you've drawn";
      }
      if (whole) {
        whole.disabled = !ok;
        lit(whole, litNow === 'whole');
        var all = ok && d <= T.MAX_LOOP_SECONDS + EPS;
        if (wholeName) wholeName.textContent = all || !ok ? 'Whole song' : 'Longest piece';
        if (wholeSub) wholeSub.textContent = !ok ? '' : all ? lasts(d) : 'the first ' + lasts(longest);
      }
    }
    // The way back: Skribl's pick, tapped while the loop is not it. The card
    // stays where it is, and the loop's Undo takes the way back back.
    if (pickCard) pickCard.addEventListener('click', function () {
      if (pickCard.disabled || litNow === 'pick') return;
      var p = h.hasTrack() ? pickNow() : null;
      if (!p) return;
      choose('pick');
      // the loop is the pick already (pressed after Whole song on a short
      // song): it lights, and nothing changes
      if (isPick(p) || isPick(beatsPick)) { sync(); return; }
      setPick(p);
      sync();
    });

    /* ---- UNDO AND REDO, the loop's own (the owner, of the timeline:
     * "sometimes when I go to drag something I move the whole waveform.
     * shouldn't there be an undo button on the editor (just to go back to
     * what it was before) and maybe a redo button too?"; of the Undo, reach
     * and Repeat page, "All yes"). At the end of the one line, in a box like
     * the zoom's. Every change to the loop is a step: what the loop was when
     * the change began, kept once it has landed. An end let go and settled
     * on the beat, the song slid, a tap on the whole song, a Length card,
     * Beats, the beat tapped or its bar, a smooth restart or a clean cut, Cut
     * on silence, a nudge, a typed time. However far a drag goes, and however
     * often a held finger moves the slider, it is one step, and a settle's
     * glide is the change that started it. Undo puts the loop back as it was:
     * its ends, its restart, its cut and its beat; Redo takes it again; a
     * change after an Undo starts afresh, and what Redo held goes. Not steps:
     * how it is looked at (the zoom, the taller box), Snap to the beat and
     * Lock the length, which say how the next change is made and stay as they
     * are when a step comes back, and what Skribl does on its own (a new
     * song's pick, and the one it glides to once it has listened: where the
     * song starts). A new song starts a new history; a song the bin takes
     * away takes its history with it, and brings it back (THE BIN, below). It
     * took over from the Length door's Undo, which offered the way back from
     * Skribl's pick or Beats for eight seconds. */
    var past = [], ahead = [], pending = null, gliding = null, holding = false, quiet = 0;
    var undoBtn = $('musicUndo'), redoBtn = $('musicRedo');
    // The loop as a step keeps it. The magnet is not the loop's: a step put
    // back keeps Snap to the beat as it is now.
    function loopStep() {
      var t = loopNow(), tp = h.tempo ? h.tempo() : null, o = tp ? copyOf(tp) : null;
      if (o) delete o.snap;
      return { start: t.start, end: t.end, ms: h.crossfade(), cut: !!(h.cut && h.cut()), tempo: o, follow: followOf(), pick: beatsPick, chosen: chosen };
    }
    function sameTempo(a, b) {
      if (!a || !b) return !a && !b;
      return a.bpm === b.bpm && a.phase === b.phase && !!a.heard === !!b.heard && a.by === b.by && a.bar === b.bar && a.barBy === b.barBy;
    }
    // How the drawing follows it, as a step keeps it: a copy, so a slide changes none.
    function followOf() { var f = h.follow ? h.follow() : null; return f ? { near: f.near, times: f.times, turns: f.turns, marks: (f.marks || []).slice(), off: !!f.off } : null; }
    function sameFollow(a, b) { return JSON.stringify(a && !a.off ? a : null) === JSON.stringify(b && !b.off ? b : null); }
    function sameStep(a, b) { return near(a.start, b.start) && near(a.end, b.end) && a.ms === b.ms && a.cut === b.cut && sameTempo(a.tempo, b.tempo) && sameFollow(a.follow, b.follow); }
    // A change begins: what the loop was is held until the change lands.
    function before() { if (!quiet && !pending && h.hasTrack()) pending = loopStep(); }
    function setTrim(s, e) { before(); h.setTrim(s, e); }
    function setTempo(tp) { before(); h.setTempo(tp); }
    function setCut(on) { before(); h.setCut(on); }
    function quietly(fn) { quiet++; try { return fn(); } finally { quiet--; } }
    // A step kept: what the loop was, when it is not that now. A change after
    // an Undo starts afresh, and what Redo held goes.
    function keep(was, now) {
      if (!h.hasTrack() || sameStep(now, was)) return;
      past.push(was);
      if (past.length > STEPS) past.shift();
      ahead = [];
    }
    // It landed: a step. Not while a settle glides there or a finger is
    // still down.
    function commit() {
      if (holding || aim || !pending) { syncUndo(); return; }
      var was = pending;
      pending = null;
      gliding = null;
      keep(was, loopStep());
      syncUndo();
    }
    // Every change ends here: kept as a step, then the editor's autosave.
    function changed() { commit(); h.changed(); }
    function forgetSteps() { past = []; ahead = []; pending = null; gliding = null; syncUndo(); }
    function syncUndo() {
      var ok = h.hasTrack(), u = !(ok && past.length > 0), r = !(ok && ahead.length > 0);
      if (undoBtn && undoBtn.disabled !== u) undoBtn.disabled = u;
      if (redoBtn && redoBtn.disabled !== r) redoBtn.disabled = r;
    }
    // A step put back as Skribl's pick puts one: the loop, its restart, its
    // cut and its beat (with the magnet as it is), Beats' count and the card
    // that was lit.
    function putStep(st) {
      var was = h.crossfade(), cutWas = !!(h.cut && h.cut());
      stopGlide();
      quietly(function () {
        h.setTrim(st.start, st.end);
        setFade(st.ms);
        if (h.setCut && cutWas !== st.cut) h.setCut(st.cut);
        if (h.setTempo) {
          var cur = h.tempo ? h.tempo() : null, tp = st.tempo ? copyOf(st.tempo) : null;
          if (tp && cur && cur.snap === false) tp.snap = false;
          if (!sameTempo(cur, tp)) h.setTempo(tp);
        }
        if (h.setFollow && !sameFollow(followOf(), st.follow)) h.setFollow(tidy(st.follow));
      });
      beatsPick = st.pick;
      chosen = st.chosen;
      h.refresh();
      h.changed();
      if (was !== st.ms || cutWas !== st.cut) rejoin();
      sync();
    }
    // Undo or Redo while a settle still glides: it lands first, as a step.
    function land() {
      if (!aim) return;
      var a = aim;
      stopGlide();
      h.setTrim(a[0], a[1]);
      h.refresh();
      changed();
    }
    function undoStep() { land(); if (!past.length || !h.hasTrack()) return; ahead.push(loopStep()); putStep(past.pop()); }
    function redoStep() { land(); if (!ahead.length || !h.hasTrack()) return; past.push(loopStep()); putStep(ahead.pop()); }
    [[undoBtn, undoStep, redoBtn], [redoBtn, redoStep, undoBtn]].forEach(function (pr) {
      if (pr[0]) pr[0].addEventListener('click', function () {
        if (pr[0].disabled) return;
        pr[1]();
        // Focus stays with the pair: on the other one when this has nothing left.
        if (pr[0].disabled && pr[2] && !pr[2].disabled) pr[2].focus();
      });
    });
    // A finger held on the drawer is one step, however many changes it makes
    // on the way; kept once it lifts, after the controls have had the lift
    // (a let-go settles first, and its glide lands as the same step).
    if (detail) detail.addEventListener('pointerdown', function () { holding = true; }, true);
    function lift() { if (!holding) return; holding = false; setTimeout(commit, 0); }
    document.addEventListener('pointerup', lift, true);
    document.addEventListener('pointercancel', lift, true);
    global.addEventListener('blur', lift);

    /* ---- THE BIN (the owner, of the Undo, reach and Repeat page: "All yes";
     * it took the song away at once, with no way back). Each editor's bin
     * hands its song over as it goes: put() puts it back as it was, drop()
     * takes it away again (the bin's own removal, which offers this again).
     * The note says so with an Undo, in New Skribl's words and order
     * (lib/newundo.js): Undo brings the song back with its loop and its
     * history and says "Song restored" with a Redo. Another song or another
     * drawing in by then, there is nothing to bring back, and it says so. */
    function binned(song) {
      if (!song || !h.say) return;
      var kp = past, ka = ahead;
      past = []; ahead = []; pending = null;
      syncUndo();
      h.say('Song removed', { label: 'Undo', onClick: function () {
        var ok = !h.hasTrack();   // another song in: this one is not the drawer's now
        if (ok) { song.put(); ok = h.hasTrack(); }
        if (!ok) { h.say('Couldn’t restore that'); return; }
        past = kp; ahead = ka; pending = null;
        sync();
        h.say('Song restored', { label: 'Redo', onClick: function () { if (h.hasTrack()) song.drop(); } });
      } });
    }

    function matchDrawing() {
      var secs = h.drawingSeconds();
      if (!h.hasTrack() || !(secs > 0)) return false;
      var t = h.trim(), len = T.loopLength(secs + h.crossfade() / 1000, t.duration), s = t.start, e = s + len;
      if (e > t.duration) { e = t.duration; s = Math.max(0, e - len); }
      setTrim(s, e);
      touched();
      h.refresh();
      changed();
      return true;
    }
    if (fit) fit.addEventListener('click', function () { if (matchDrawing()) { choose('fit'); sync(); } });
    if (whole) whole.addEventListener('click', function () {
      if (!h.hasTrack()) return;
      choose('whole');
      setTrim(0, Math.min(h.trim().duration, T.MAX_LOOP_SECONDS));
      if (isSong(h.trim())) {
        if (h.crossfade() > 0) setFade(0);
        var f = followOf();
        if (h.follow && FT && !(f && f.off)) setFollow({ times: 0 });
      }
      touched();
      h.refresh();
      changed();
    });

    /* ---- Hear the loop and Test Seam. --------------------------------------
     * Hear the loop (Preview Loop) plays the posted clip on the gapless
     * engine; where that cannot start (no unlock, now or later), the clip
     * loops on an <audio> element, and before the decode, the track itself
     * loops by hand. */
    var previewBtn = $('previewLoopBtn'), seamBtn = $('testSeamBtn');
    var pv = { on: false, mode: null, engine: null, el: null, tick: null, backstop: null };
    // The click and the lit beat (below): whether it clicks, the beats already
    // sent (by the audio clock's millisecond), and the last half second of
    // beats set, each with its tick and its light.
    var clickBtn = $('musicClickBtn'), clickOn = false, beatDone = {}, beatClip = null, beatsSet = [];
    // Where the song is, on the timeline and in the Restart view.
    function showAt(song) {
      if (!(h.trim().duration > 0)) return;
      if (tl) tl.playhead(song);
      if (rv) rv.playhead(song);
    }
    function every(fn) { if (pv.tick) clearInterval(pv.tick); pv.tick = setInterval(function () { if (pv.on) fn(); }, 30); }
    function stopPreview() {
      pv.on = false;
      clearTimeout(retimeT);
      retimeT = null;
      h.setPreviewing(false);
      if (pv.tick) clearInterval(pv.tick);
      if (pv.backstop) clearTimeout(pv.backstop);
      pv.tick = pv.backstop = null;
      if (pv.el) { try { pv.el.pause(); } catch (e) {} pv.el = null; }
      // Play's own music still needs the engine, the element and the iOS
      // playback session (lib/audiosession.js): only an idle drawing lets go.
      if (!h.playing()) {
        h.loop.stop();
        var a = h.audio();
        if (a) { try { a.pause(); } catch (e) {} }
        if (global.SkriblAudioSession) global.SkriblAudioSession.release();
      }
      pv.mode = pv.engine = null;
      beatsOff();
      beatsSet = [];
      pv.from = null;
      beatDone = {};
      if (tl) tl.playhead(null);
      if (rv) rv.playhead(null);
      syncHear();
    }
    function begin(mode) {
      stopPreview();
      // Claimed before any resume (verify_audiosession section 8's order).
      if (global.SkriblAudioSession) global.SkriblAudioSession.claim();
      pv.on = true;
      pv.mode = mode;
      h.setPreviewing(true);
      syncHear();
    }
    // Whichever started what plays says Stop, and only that one. `secs`: the
    // drawing's length when the caller has measured it (sync, below).
    function syncHear(secs) {
      var looping = pv.on && pv.mode === 'loop';
      if (previewBtn) {
        twoLines(previewBtn, looping ? 'Stop' : 'Hear', once ? 'the tune' : h.hasTrack() && isSong(h.trim()) ? 'the song' : 'the loop');
        previewBtn.classList.toggle('playing', looping);
        previewBtn.disabled = !h.hasTrack();
      }
      if (seamBtn) seamBtn.textContent = pv.on && pv.mode === 'seam' ? 'Stop' : 'Hear the restart';
      syncClick();
      syncPlay(secs);
    }
    // An end moved while the loop plays: the new loop starts where this one
    // comes round, on the gapless engine (the clip on an element keeps its
    // loop until it is heard again: a new element outside a tap may not play).
    var retimeT = null;
    function retime() {
      if (!pv.on || pv.mode !== 'loop' || pv.engine !== 'wa' || !h.loop.playing()) return;
      var dur = h.loop.duration ? h.loop.duration() : 0;
      if (!(dur > 0)) return;
      clearTimeout(retimeT);
      retimeT = setTimeout(function () {
        retimeT = null;
        if (pv.on && pv.mode === 'loop' && pv.engine === 'wa') { h.loop.start(function () { if (pv.on) loopNative(); }, 0); beatsAgain(0); }
      }, Math.max(0, (dur - h.loop.elapsed()) * 1000 - 10));
    }
    function baked() { return h.buffer() ? h.clip() : null; }
    // The baked clip `c` on its own element, from `at` seconds into it.
    function clipElement(c, at) {
      var a = new Audio(c.dataUrl);
      a.loop = !once;
      if (once) a.addEventListener('ended', function () { if (pv.el === a) stopPreview(); });
      // Before its metadata this sets where playback starts, which is the
      // point: play() has to be called inside the tap.
      if (at > 0) { try { a.currentTime = at; } catch (e) {} }
      a.play().catch(function () {});
      pv.el = a;
      pv.engine = 'clip';
      return a;
    }
    function loopNative() {
      if (!pv.on) return;
      var c = baked();
      if (c) {
        var el = clipElement(c, 0);
        every(function () { showAt(h.trim().start + el.currentTime); });
        return;
      }
      var a = h.audio();
      if (!a) { stopPreview(); return; }
      pv.engine = 'track';
      try { a.muted = false; a.currentTime = h.trim().start; } catch (e) {}
      a.play().catch(function () {});
      every(function () {
        var t = h.trim();
        if (a.currentTime >= t.end - 0.05) {
          if (once) { stopPreview(); return; }
          a.currentTime = t.start; a.play().catch(function () {});
        }
        showAt(a.currentTime);
      });
    }
    function startLoop(offset) {
      if (!h.hasTrack()) return;
      begin('loop');
      var handedOff = false;
      var fallback = function () {
        if (handedOff || !pv.on || pv.mode !== 'loop') return;
        handedOff = true;
        loopNative();
      };
      if (h.loop.start(fallback, offset || 0)) {
        pv.engine = 'wa';
        var was = -1;
        every(function () {
          if (!h.loop.playing()) return;
          var e = h.loop.elapsed(), d = h.loop.duration ? h.loop.duration() : 0;
          if (once && d > 0 && (e > d - 0.06 || e + 0.25 < was)) { stopPreview(); return; }
          was = e;
          showAt(h.trim().start + e); beats();
        });
        beatsAgain(offset);
        return;
      }
      fallback();
    }
    function startSeam() {
      if (!h.hasTrack()) return;
      begin('seam');
      var t = h.trim(), c = baked();
      var lead = Math.min(SEAM, c ? c.duration : t.end - t.start);
      var wrapped = false, last = -1;
      // A stop that does not wait on the clip coming round, should it never play.
      pv.backstop = setTimeout(stopPreview, (2 * lead + 3) * 1000);
      if (c) {
        var el = clipElement(c, Math.max(0, c.duration - lead));
        every(function () {
          var now = el.currentTime;
          if (now + 0.25 < last) wrapped = true;          // it came round
          last = now;
          showAt(h.trim().start + now);
          if (wrapped && now >= lead) stopPreview();
        });
        return;
      }
      var a = h.audio();
      if (!a) { stopPreview(); return; }
      pv.engine = 'track';
      try { a.muted = false; a.currentTime = Math.max(t.start, t.end - lead); } catch (e) {}
      a.play().catch(function () {});
      every(function () {
        var tr = h.trim();
        if (!wrapped && a.currentTime >= tr.end - 0.05) { wrapped = true; a.currentTime = tr.start; }
        showAt(a.currentTime);
        if (wrapped && a.currentTime >= tr.start + lead) stopPreview();
      });
    }
    if (previewBtn) previewBtn.addEventListener('click', function () {
      if (pv.on && pv.mode === 'loop') stopPreview(); else startLoop(0);
    });
    if (seamBtn) seamBtn.addEventListener('click', function () {
      if (pv.on && pv.mode === 'seam') stopPreview(); else startSeam();
    });

    /* ---- The click, and the beat lit as it is heard (the owner's picks in
     * the whole-drawer mock, FUTURE.md 6s). The click: a soft tick on each
     * beat while Hear the loop plays, in one pill with it (a third button in
     * the pair pushed "Play with my drawing" out of its own on a phone), off
     * at first and never in a post or a file: its own sound, straight to the
     * speakers. Each beat's dot on the timeline lights as it reaches the ear,
     * bigger on a bar, the click on or off. Both keep the loop's own audio
     * clock, so they never drift from it: every 30ms (the playhead's tick),
     * the beats due in the next half second (BEAT_AHEAD), each tick set to the
     * sample and each light to when it is heard (the context's own record of
     * what the speakers play, or the clock less the time the sound takes to
     * reach the ear). A bar is every four beats from the loop's start, as the
     * timeline draws them. The loop's first beat falls in the moment the
     * engine starts ahead of its sound (lib/audioloop.js LEAD), and it waits
     * for the music: it ticks as the music starts, not 30ms before it (the
     * drawer works out when that is: where the start began in the clip, its
     * top by the loop's clock, and LEAD, kept for the harness on the click
     * as _soundFrom). What
     * is set ahead is called off when the loop stops or starts again, and the
     * ticks when the click goes off, so nothing sounds or lights for a loop
     * no longer playing; and no beat is set within a tenth of a second of the
     * last, nor a start's first beat within most of a beat (0.6) of it, so a
     * loop started again after it came round (its timer late, by however
     * much) does not tick its first beat twice. On the gapless engine only: the
     * fallbacks have no clock to keep. */
    function syncClick() {
      if (!clickBtn) return;
      var can = h.hasTrack() && !!tempo();
      if (clickBtn.disabled !== !can) clickBtn.disabled = !can;
      var on = String(clickOn);
      if (clickBtn.getAttribute('aria-pressed') !== on) clickBtn.setAttribute('aria-pressed', on);
    }
    if (clickBtn) clickBtn.addEventListener('click', function () {
      clickOn = !clickOn;
      var c = h.loop.ctx ? h.loop.ctx() : null;
      if (!clickOn) beatsOff(true);
      // On while the loop plays: the beats already set ahead (lit, not yet
      // ticked) tick too, so the click starts on the very next beat.
      else if (c && c.state === 'running') beatsSet.forEach(function (x) { if (!x.tick && x.when > c.currentTime + 0.005) x.tick = tick(c, x.when, x.bar); });
      syncClick();
      if (c && c.state === 'suspended' && c.resume) { try { c.resume(); } catch (e) {} }
    });
    // One tick, at `at` on the audio clock: a short sine, higher on a bar.
    function tick(c, at, bar) {
      try {
        var o = c.createOscillator(), g = c.createGain();
        o.type = 'sine';
        o.frequency.setValueAtTime(bar ? 1568 : 1175, at);
        g.gain.setValueAtTime(0.0001, at);
        g.gain.exponentialRampToValueAtTime(bar ? 0.3 : 0.2, at + 0.002);
        g.gain.exponentialRampToValueAtTime(0.0001, at + 0.055);
        o.connect(g); g.connect(c.destination);
        o.start(at); o.stop(at + 0.07);
        return { o: o, g: g, at: at };
      } catch (e) { return null; }
    }
    // The beats set ahead, called off (their lights kept when only the click
    // went off); one already sounding stands.
    function beatsOff(keepLights) {
      var c = h.loop.ctx ? h.loop.ctx() : null, now = c ? c.currentTime : 0;
      beatsSet = beatsSet.filter(function (x) {
        if (x.when <= now) return true;
        if (x.tick) { try { x.tick.g.disconnect(); x.tick.o.stop(0); } catch (e) {} x.tick = null; }
        if (!keepLights && x.lit) { clearTimeout(x.lit); x.lit = null; }
        return !!x.lit;
      });
    }
    // The loop started, or started again `off` seconds into the clip: what
    // was set ahead was for the loop before, and the first beat may be due
    // as its sound begins.
    function beatsAgain(off) { beatsOff(); beatDone = {}; beatClip = null; pv.from = null; pv.off = off || 0; beats(); }
    /* HOW FAR AHEAD A BEAT IS SET. A beat whose time has passed is never set
       late, so this is how long the page can be held without a tick dropped.
       At 160ms a busy box held it past a beat and the click went quiet for
       that beat (main's full run after #687, the Pad); half a second rides
       out the longest holds seen on CI, about 350ms. Everything set ahead is
       still called off when the click goes off, Hear stops or an end moves. */
    var BEAT_AHEAD = 0.5;
    function beats() {
      var c = h.loop.ctx ? h.loop.ctx() : null, tp = tempo();
      if (!pv.on || pv.mode !== 'loop' || pv.engine !== 'wa' || !c || c.state !== 'running' || !tp || !h.loop.playing()) return;
      var dur = h.loop.duration ? h.loop.duration() : 0;
      if (!(dur > 0)) return;
      // What plays starts where Cut on silence moved the loop's start to:
      // worked out once for each loop, not each tick.
      var t = h.trim(), key = t.start + '|' + t.end + '|' + h.crossfade() + '|' + !!(h.cut && h.cut());
      if (!beatClip || beatClip.key !== key) beatClip = { key: key, start: t.start + cutNow() };
      // ONE READING OF THE CLOCK (main red after #733, postgres 6/6,
      // verify_musicclick's held row): the loop's elapsed() reads the audio
      // clock again, and a busy box can move it on a block (512 frames,
      // 11.61ms at 44.1kHz) between the two reads. The loop's top then came
      // out a block early, and with it the sound's start and the beats set
      // in that call, the rest on time. Read again until the clock stands
      // still across elapsed(), so both are the same moment.
      var now = c.currentTime, el = h.loop.elapsed();
      for (var again = 0; again < 3 && c.currentTime !== now; again++) { now = c.currentTime; el = h.loop.elapsed(); }
      var p = 60 / tp.bpm, nb = inBar(tp), clip0 = beatClip.start, base = now - el;
      var lead = (global.SkriblAudioLoop && global.SkriblAudioLoop.LEAD) || 0.03;
      if (pv.from == null) pv.from = base + (pv.off || 0) + lead;      // this start's sound began
      var s0 = pv.from;
      if (clickBtn) clickBtn._soundFrom = s0;
      var k0 = Math.round((t.start - tp.phase) / p), k1 = Math.ceil((clip0 - tp.phase) / p - 1e-6);
      beatsSet = beatsSet.filter(function (x) { return x.when > now - 0.5; });
      var last = beatsSet.length ? beatsSet[beatsSet.length - 1].when : -1;
      for (var pass = 0; pass < 2; pass++) {
        for (var k = k1; k < k1 + 4096; k++) {
          var u = tp.phase + k * p - clip0;
          if (u >= dur - 1e-4) break;
          var at = base + pass * dur + u, when = at;
          // The first beat, set as the music starts: only while it is still
          // to start (it is long past, and forgotten, later in the pass). And
          // not when the last tick is closer than most of a beat: that was
          // the old loop's top, ticked as it came round before this start
          // (its timer late, the page held), and it was this beat. The tenth
          // of a second below kept that from ticking twice only for a start
          // up to 70ms late; on a slower box, or a page held longer, the
          // first beat ticked again a fifth of a second on (main red after
          // #723, sqlite 6/6, verify_musicclick).
          if (at < s0 && at > s0 - lead - 0.004) {
            if (now > s0 + 0.004) continue;
            when = Math.max(s0, now);
            if (when - last < 0.6 * p) continue;
          }
          if (when < now - 0.004 || when > now + BEAT_AHEAD || when - last < 0.1) continue;
          var id = Math.round(at * 1000);
          if (beatDone[id] || beatDone[id - 1] || beatDone[id + 1]) continue;
          beatDone[id] = 1;
          var bar = ((k - k0) % nb + nb) % nb === 0, set = { when: when, bar: bar, tick: null, lit: null };
          if (clickOn) set.tick = tick(c, when, bar);
          if (tl && tl.pulse) light(set, tp.phase + k * p, bar, heardIn(c, when, now));
          beatsSet.push(set); last = when;
        }
      }
      var old = Math.round((now - 2) * 1000);
      for (var kk in beatDone) if (+kk < old) delete beatDone[kk];
    }
    // How long until `at` on the audio clock reaches the ear, in ms: from the
    // context's record of what its speakers play now, else the clock less the
    // time the sound takes to reach the ear.
    function heardIn(c, at, now) {
      var ts = c.getOutputTimestamp ? c.getOutputTimestamp() : null, perf = global.performance;
      if (ts && ts.contextTime > 0 && ts.performanceTime > 0 && perf) return Math.max(0, ts.performanceTime + (at - ts.contextTime) * 1000 - perf.now());
      return Math.max(0, (at + (h.loop.latency ? h.loop.latency() : 0) - now) * 1000);
    }
    // A beat's light, `ms` from now: asked again as it comes due, from what
    // the speakers play then (twice at most), so a first guess made as the
    // sound began, before the context's record of it settled, is not early.
    function light(x, song, bar, ms) {
      var tries = 0;
      x.lit = setTimeout(function due() {
        if (!(pv.on && pv.mode === 'loop')) return;
        var c = h.loop.ctx ? h.loop.ctx() : null, left = c ? heardIn(c, x.when, c.currentTime) : 0;
        if (left > 3 && tries++ < 2) { x.lit = setTimeout(due, left); return; }
        x.lit = null;
        tl.pulse(song, bar);
      }, ms);
    }

    /* ---- Play with my drawing. ---------------------------------------------
     * The editor's own Play, so the drawing replays with its music exactly as
     * Play plays it (and Play shows the whole drawing, lib/drawerdetent.js
     * revealTop). It follows the editor's Play however that is pressed. With
     * nothing to replay it waits, as As long as my drawing does: Hear the loop,
     * beside it, plays the music on its own. */
    var play = $('musicPlayBtn');
    function drawn(secs) {
      var b = h.playButton ? h.playButton() : null;
      return b && !b.disabled && (secs != null ? secs : h.drawingSeconds()) > 0 ? b : null;
    }
    function syncPlay(secs) {
      if (!play) return;
      var b = drawn(secs), on = h.playing();
      play.disabled = !h.hasTrack() || (!b && !on);
      play.classList.toggle('playing', on);
      twoLines(play, on ? 'Stop' : 'Play', (on ? 'the ' : 'with my ') + work);
    }
    if (play) play.addEventListener('click', function () {
      var b = drawn();
      if (h.playing()) { var pb = h.playButton && h.playButton(); if (pb) pb.click(); }
      else if (b) { if (pv.on) stopPreview(); b.click(); }
      syncPlay();
    });
    var pb0 = h.playButton ? h.playButton() : null;
    if (pb0 && global.MutationObserver) new MutationObserver(function () { syncPlay(); }).observe(pb0, { attributes: true, attributeFilter: ['class', 'disabled'] });
    // A drawing begun while the drawer was shut: say so when it opens.
    if (panel && global.MutationObserver) new MutationObserver(function () { if (!panel.hidden) sync(); })
      .observe(panel, { attributes: true, attributeFilter: ['hidden'] });

    /* ---- Tap the beat. -----------------------------------------------------
     * Four taps or more, along with Hear the loop; the first tap starts it
     * when it is quiet, and is not counted (it is the start, not a beat). Two
     * seconds without a tap and it settles on the tempo, to the nearest whole
     * beat a minute; tapped again later, it listens again from the start. */
    var tapBtn = $('musicTapBtn'), tapWords = $('musicTapWords'), tempoLine = $('musicTempo');
    var taps = [], tapT = null, tapNote = '';
    function tempo() { return tempoFrom(h.tempo ? h.tempo() : null); }
    function beatSecs() { var tp = tempo(); return tp ? 60 / tp.bpm : 0; }
    // The counts a loop of whole bars takes: 4, 8, 16 and 32 beats, or 3, 6,
    // 12 and 24 in three.
    function counts() { var n = inBar(tempo()); return BARS.map(function (k) { return k * n; }); }
    // The stretch selected for n beats heard: n of them and the smooth
    // restart's length, or twice n when the restart is longer than that
    // (lib/audioloop.js caps the fold at half the loop).
    function lenFor(n) { var want = n * beatSecs(), xf = h.crossfade() / 1000; return xf <= want ? want + xf : 2 * want; }
    // Where the loop has got to, in the song's seconds, as heard while Hear
    // the loop plays: on the gapless engine, the audio clock less the time the
    // sound takes to reach the ear (a phone's speaker, more with Bluetooth), so
    // the beat marked is the beat tapped to.
    function songNow() {
      if (!pv.on || pv.mode !== 'loop') return null;
      var t = h.trim(), a = h.audio();
      if (pv.engine === 'wa' && h.loop.playing()) return t.start + h.loop.elapsed() - (h.loop.latency ? h.loop.latency() : 0);
      if (pv.engine === 'clip' && pv.el) return t.start + pv.el.currentTime;
      if (pv.engine === 'track' && a) return a.currentTime;
      return null;
    }
    // The gaps a person keeps time with: a fifth of a second to two.
    function gapsOf(ts) {
      var g = [];
      for (var i = 1; i < ts.length; i++) {
        var d = (ts[i].at - ts[i - 1].at) / 1000;
        if (d >= 0.2 && d <= 2) g.push(d);
      }
      return g;
    }
    // One beat, from the gaps: the middle gap finds it, so a stray tap cannot
    // move it, and the gaps near the middle one, averaged, settle it.
    function beatOf(ts) {
      var g = gapsOf(ts), m = median(g), near = g.filter(function (d) { return d >= m * 0.8 && d <= m * 1.25; });
      return near.length ? near.reduce(function (a, d) { return a + d; }, 0) / near.length : m;
    }
    function settle() {
      tapT = null;
      var m = beatOf(taps);
      if (taps.length >= 4 && m > 0) {
        var bpm = Math.round(60 / m), p = 60 / bpm, x = 0, y = 0, n = 0, run = [];
        // Where a beat falls: each tap's place in its beat, averaged round the
        // circle, over the taps since the loop last came round (a loop that is
        // not a whole number of beats puts its next time round's beats elsewhere).
        taps.forEach(function (tp) {
          if (tp.song == null) return;
          if (run.length && tp.song < run[run.length - 1].song) run = [];
          run.push(tp);
        });
        run.forEach(function (tp) { var a = 2 * Math.PI * tp.song / p; x += Math.cos(a); y += Math.sin(a); n++; });
        var ph = n ? ((Math.atan2(y, x) / (2 * Math.PI)) * p + p) % p : 0;
        var next = { bpm: bpm, phase: Math.round(ph * 10000) / 10000 }, was = tempo();
        if (was && !snapOn()) next.snap = false;      // tapped again, the switch stays as it was
        // and the bar, and who set it: taps tell the beat, not how many make a bar
        if ((was ? inBar(was) : earsHeard ? earsHeard.bar : 4) === 3) next.bar = 3;
        if (was && was.barBy) next.barBy = was.barBy;
        if (h.setTempo) setTempo(next);
        tapNote = '';
        changed();
      } else tapNote = taps.length ? 'Four taps or more, in time with the music.' : '';
      taps = [];
      sync();
    }
    // Every line here is two lines at most on a phone, as tall as the tap
    // itself: the tap stays put under a finger while its words change. The
    // dot holds on to the word before it, so no line starts with one.
    function syncTap() {
      if (!tapBtn) return;
      var listening = !!tapT, tp = tempo(), m = beatOf(taps);
      tapBtn.classList.toggle('tapping', listening);
      tapBtn.disabled = !h.hasTrack();
      if (tapWords) tapWords.textContent = listening ? 'Keep tapping' : 'Tap the beat';
      if (!tempoLine) return;
      var html = listening
        ? (taps.length >= 2 && m > 0 ? taps.length + ' taps, about <b>' + Math.round(60 / m) + '</b> a minute' : 'Keep tapping along with the beat.')
        : tapNote || (tp ? '<b>' + bpmSays(tp) + ' beats a minute</b>'
            + (tp.by === 'end' ? ', set by the loop\u2019s end\u00a0\u00b7 tap to change it'
              : tp.heard ? ', heard by ' + ((window.SKRIBL_WORDS || {}).app || 'Skribl') + '\u00a0\u00b7 tap to change it' : '\u00a0\u00b7 tap again to change it')
          : ears ? 'Listening for the beat\u2026'
          : earsHeard === false ? ((window.SKRIBL_WORDS || {}).app || 'Skribl') + ' didn\u2019t hear a steady beat. Tap along with the music to count one.'
          : 'Tap along with the music to count its beats.');
      if (tempoLine._html !== html) { tempoLine.innerHTML = html; tempoLine._html = html; }
    }
    if (tapBtn) tapBtn.addEventListener('click', function () {
      if (!h.hasTrack()) return;
      clearTimeout(tapT);
      tapT = setTimeout(settle, TAP_IDLE_MS);
      tapNote = '';
      if (!(pv.on && pv.mode === 'loop')) {
        // The first tap starts the loop from its top; a drawing that was
        // playing gives way to it.
        if (h.playing()) { var pb = h.playButton && h.playButton(); if (pb) pb.click(); }
        taps = [];
        startLoop(0);
      } else taps.push({ at: global.performance.now(), song: songNow() });
      syncTap();
    });

    /* ---- Beats: how many beats the loop is (the owner: "There should be
     * ways to have skribl pick 4 or 8 16 32"; of the mock, "All yes if it's
     * intuitive"). In the Length door, under its three choices, once there
     * is a beat, heard or tapped: of 4, 8, 16 and 32 (3, 6, 12 and 24 in
     * three), the counts the 20s cap and the song have room for, the loop's
     * own lit, none while it is not whole bars. A count tapped while the
     * loop is Skribl's (its card lit), with ears, is Skribl's pick for
     * that many beats where the loop is: the smoothest stretch inside it
     * when shorter, around it when longer, starting on a bar, and the start
     * kept when it is as good. (Picked from the whole song, 8 beats of a
     * test song moved the loop from 4.2s to 23.5s: not what a tap on 8
     * means.) Otherwise the start stays where it is and the loop is that
     * many beats from it, moved back by whole beats only where the song ends
     * first. The loop glides there, and Undo puts it back. */
    var beatsRow = $('musicBeatsRow'), beatsSeg = $('musicBeatsSeg');
    function ours() {
      var tp = tempo();
      return !!earsHeard && !!tp && !!tp.heard && (isPick(pickNow()) || isPick(beatsPick));
    }
    function repick(c, t) {
      var now = heard(t, h.crossfade()), want = c * earsHeard.period, a = t.start + now - want;
      var P = global.SkriblEars.pick(earsHeard, { duration: t.duration, target: want, maxLoop: T.LOOP_SECONDS,
        minLoop: T.MIN_LOOP_SECONDS, fadeMs: PICK_FADE_MS, from: Math.max(0, Math.min(t.start, a)), to: Math.max(t.start, a), near: t.start,
        bar: inBar(tempo()) });
      return P && P.beats === c ? fromEars(P, 0) : null;
    }
    function roomFor(c) {
      var p = beatSecs(), xf = h.crossfade() / 1000;
      return p > 0 && c * p + xf <= Math.min(T.LOOP_SECONDS, h.trim().duration) + EPS;
    }
    function syncBeats() {
      if (!beatsRow || !beatsSeg) return;
      var tp = h.hasTrack() ? tempo() : null, c = countOf(), any = false, btns = beatsSeg.querySelectorAll('button'), cs = counts();
      for (var i = 0; i < btns.length; i++) {
        var n = cs[i], fit = !!tp && roomFor(n);
        if (+btns[i].dataset.beats !== n) { btns[i].dataset.beats = String(n); btns[i].textContent = String(n); }
        if (btns[i].hidden !== !fit) btns[i].hidden = btns[i].disabled = !fit;
        any = any || fit;
        btns[i].classList.toggle('on', fit && n === c);
      }
      if (beatsRow.hidden !== !any) { beatsRow.hidden = !any; if (any) glideIn(beatsRow, 'y'); }
    }
    if (beatsSeg) beatsSeg.addEventListener('click', function (ev) {
      var b = ev.target && ev.target.closest && ev.target.closest('button[data-beats]'), c = b ? +b.dataset.beats : 0;
      if (!b || b.disabled || !h.hasTrack() || !tempo() || c === countOf()) return;
      var t = loopNow(), P = ours() ? repick(c, t) : null, s, e;
      if (P) {
        // a pick's smooth restart, which what is playing takes at once
        if (h.crossfade() !== P.ms) { setFade(P.ms); rejoin(); }
        if (h.setTempo) setTempo(P.tempo);
        s = P.start; e = P.end;
        beatsPick = { start: s, end: e, ms: P.ms };
        choose('pick');
      } else {
        var p = beatSecs(), len = lenFor(c);
        s = t.start;
        if (s + len > t.duration + EPS) s = Math.max(0, s - Math.ceil((s + len - t.duration) / p - 1e-9) * p);
        e = s + len;
      }
      glideTo(s, e);
    });

    // Snap to the beat, the magnet by the zoom (the template's SNAP TO THE
    // BEAT): there once there is a tempo, lit while on, on to start and kept
    // with it in the drafts (SNAP TO THE BEAT, above, has what it does). Its
    // words are its tooltip, which lib/tooltip.js takes from the title into
    // data-tip: the words last set are remembered, so a sync never sets them
    // again only to have them taken again.
    var snapSw = $('musicSnap');
    var SNAP_SAYS = { on: 'Snap to the beat: on. A dragged end lands on the nearest beat.',
                      off: 'Snap to the beat: off. Ends stay where you let them go.',
                      none: 'Snap to the beat, once there is a beat' };
    function syncSnap() {
      if (!snapSw) return;
      var tp = tempo(), lit = String(!!tp && snapOn()), w = !tp ? SNAP_SAYS.none : lit === 'true' ? SNAP_SAYS.on : SNAP_SAYS.off;
      if (snapSw.disabled !== !tp) snapSw.disabled = !tp;
      if (snapSw.getAttribute('aria-pressed') !== lit) snapSw.setAttribute('aria-pressed', lit);
      if (snapSw._skTitle !== w) {
        snapSw._skTitle = w;
        if (snapSw.hasAttribute('data-tip')) snapSw.setAttribute('data-tip', w); else snapSw.title = w;
      }
    }
    if (snapSw) snapSw.addEventListener('click', function () {
      var tp = tempo();
      if (!tp || !h.setTempo) return;
      // Where the beat came from goes with it, heard or set by the end.
      var n = copyOf(tp);
      if (tp.snap !== false) n.snap = false; else delete n.snap;
      setTempo(n);
      changed();
      sync();
    });

    // Beats in a bar, in the Beat door once there is a tempo: 4 or 3 (SONGS IN
    // THREE, above), for when Skribl hears a song's bar wrong. Its words say
    // where the bar came from: "heard by Skribl" for the bar Skribl heard,
    // "set by you" for one set here (set back to the one heard, it is
    // Skribl's again), nothing for a four nobody chose (a tapped beat Skribl
    // never heard). Setting it moves nothing: the loop is counted again.
    var barRow = $('musicBarRow'), barSeg = $('musicBarSeg'), barSays = $('musicBarSays');
    function barWords(tp) {
      if (tp.barBy === 'you') return 'set by you';
      return inBar(tp) === 3 || tp.heard || (earsHeard && earsHeard.bar === inBar(tp)) ? 'heard by ' + ((window.SKRIBL_WORDS || {}).app || 'Skribl') : '';
    }
    function syncBar() {
      if (!barRow) return;
      var tp = h.hasTrack() ? tempo() : null;
      if (barRow.hidden !== !tp) { barRow.hidden = !tp; if (tp) glideIn(barRow, 'y'); }
      if (!tp) return;
      if (barSeg) [].forEach.call(barSeg.querySelectorAll('button[data-bar]'), function (b) {
        var on = +b.dataset.bar === inBar(tp);
        if (b.classList.contains('on') !== on) b.classList.toggle('on', on);
      });
      var w = barWords(tp);
      if (barSays && barSays.textContent !== w) barSays.textContent = w;
    }
    if (barSeg) barSeg.addEventListener('click', function (ev) {
      var b = ev.target && ev.target.closest && ev.target.closest('button[data-bar]'), tp = tempo(), k = b ? +b.dataset.bar : 0;
      if (!b || !tp || !h.setTempo || (k !== 3 && k !== 4) || k === inBar(tp)) return;
      var n = copyOf(tp);
      if (k === 3) n.bar = 3; else delete n.bar;
      if (earsHeard && earsHeard.bar === k) delete n.barBy; else n.barBy = 'you';
      setTempo(n);
      h.refresh();
      changed();
      sync();
    });

    /* ---- Smooth restart: the clip's join, folded over its head. ------------
     * The switch turns it on at its last length (Skribl's pick's, until one is
     * set); Fine-tune's Length sets it, today's Crossfade. Whatever is playing
     * takes the new join: the gapless engine from where it had got to (Play's
     * music too), an element's clip from the top. */
    var cf = $('crossfadeSlider'), cfVal = $('crossfadeVal');
    var smooth = $('musicSmooth'), smoothSub = $('musicSmoothSub'), lastFade = PICK_FADE_MS;
    function setFade(ms) {
      before();
      h.setCrossfade(ms);
      if (ms > 0) lastFade = ms;
      syncCrossfade();
    }
    function syncCrossfade() {
      var ms = h.crossfade(), s = (ms / 1000).toFixed(2) + 's';
      if (cf) { cf.value = ms; fill(cf); }
      if (cfVal) cfVal.textContent = ms > 0 ? s : 'Off';
      setOn(smooth, ms > 0);
      if (smoothSub) smoothSub.textContent = ms > 0
        ? 'The end fades into the start over ' + s + ', which makes the loop ' + s + ' shorter.'
        : 'A clean cut back to the start.';
    }
    function rejoin() {
      clearTimeout(retimeT);
      retimeT = null;
      if (pv.on) {
        if (pv.mode === 'seam') startSeam();
        else if (pv.engine === 'wa' && h.loop.playing()) { var at = h.loop.elapsed(); h.loop.start(function () { if (pv.on) loopNative(); }, at); beatsAgain(at); }
        else startLoop(0);
      } else if (h.loop.playing()) h.loop.start(null, h.loop.elapsed());
    }
    function fadeTo(ms) {
      setFade(ms);
      touched();
      h.refresh();          // the amber crossfade bands follow it
      changed();
      rejoin();
    }
    if (cf) {
      cf.addEventListener('input', function () { fadeTo(parseInt(cf.value, 10) || 0); });
      if (nudgers) nudgers(cf, { step: 5 });
    }
    if (smooth) smooth.addEventListener('click', function () {
      if (h.hasTrack()) fadeTo(h.crossfade() > 0 ? 0 : lastFade);
    });
    syncCrossfade();

    /* ---- FOLLOW THE MUSIC (lib/musicfit.js; the owner's "Music yes to your
     * picks", Dec 22, to its mock: https://claude.ai/artifact/8xBGga19nSPLvcDHkVkDV4).
     * One switch under the one line, in a card of its own. Off, the drawing
     * keeps its own pace, as it was drawn. On, it lasts as long as the music
     * and its lines start on the beat: at once, since it starts all the way
     * on it. Then as deep as you like: On the beat goes from the hand's own
     * timing (0%) to right on it (100%), there once there is a beat; Goes
     * round, how many times, there for a drawing long enough for more than
     * one; and any line held in the lane above goes where it is let go
     * (lib/musictimeline.js), which its hint says until one is. Turned off and
     * on again it is as it was. The Pad's alone: a flip's Beat turns its pages
     * in time already, so Flip gives no `follow` and has no card. */
    var FT = global.SkriblMusicFit, ftCard = $('musicInTime'), ftOn = $('musicInTimeOn'), ftSub = $('musicInTimeSub'), ftMore = $('musicInTimeMore');
    var ftNear = $('musicInTimeNear'), ftVal = $('musicInTimeVal'), ftNearRow = $('musicInTimeNearRow'), ftHint = $('musicInTimeHint');
    var ftTimes = $('musicInTimeTimes'), ftTimesLbl = $('musicInTimeTimesLbl'), ftTimesRow = $('musicInTimeTimesRow'), ftFewer = $('musicInTimeFewer'), ftRound = $('musicInTimeAgain');
    // The line tapped or held last, counted from 0, and its row: where it is,
    // a step either way (to the next half beat with Snap on, else what Each
    // press is), and Let go, once it was put somewhere. ONE CHOICE, HOWEVER IT
    // IS MADE: in the strip, by the arrows, or by a tap on the line itself on a
    // finished drawing (h.lineTap says it can be; editor_music.js), and
    // wherever it was made the drawing lights it (h.lineLit).
    var inHand = null, ftLine = $('musicInTimeLine'), ftAt = $('musicInTimeAt'), ftEarlier = $('musicInTimeEarlier'), ftLater = $('musicInTimeLater'), ftFree = $('musicInTimeFree'), ftPick = $('musicInTimePick');
    function following() { var f = h.follow ? h.follow() : null; return f && !f.off && !!FT && h.enabled() ? f : null; }
    function timesNow(len, secs) { var f = following(); return f ? Math.min(FT.most(len), f.times || FT.timesFor(secs, len)) : 1; }
    /* A SHORT DRAWING UNDER A WHOLE SONG DRAWS ITSELF AGAIN (lib/musicfit.js; its
     * mock's third pick, the owner's "All yes", Dec 22): the same row, turned
     * round. "Draws itself 5 times", as many as leave it no quicker than it was
     * drawn until the artist says otherwise; once is slowly, all the way
     * through. Its lines count on through every time, so any of them may go
     * where it is wanted in that one alone; the first of each time starts it,
     * and stays. */
    function songFit() { var o = loopIs(); o.tempo = tempo(); o.points = h.points ? h.points() : 0; return o; }
    // { n: how many times now, most, may: whether it is offered }, worked out again only when something it reads has changed.
    var turnsKey = null, turnsWere = null;
    function turnsOf(secs) {
      var f = following(), o = songFit(), tp = o.tempo || {}, k;
      if (!f || !isSong(h.trim())) return { n: 1, most: 1, may: false };
      if (secs == null) secs = h.drawingSeconds();
      k = [secs, o.len, o.start, tp.bpm, tp.phase, tp.bar, o.points, f.turns].join();
      if (k !== turnsKey) { turnsKey = k; turnsWere = { n: FT.turns(secs, o, f.turns), most: FT.turnsMost(secs, o), may: FT.turnsFor(secs, o) > 1 }; }
      return turnsWere;
    }
    function turnsNow() { return turnsOf().n; }
    function perTurn() { return lineCount() / turnsNow(); }
    function starts(n) { return n % perTurn() === 0; }
    // The time through that is looked at: the chosen line's, or where the strip is zoomed in to.
    function turnSeen() {
      var n = turnsNow(), v = tl && tl.view(), o = loopIs(), b, k = 0;
      if (n < 2) return 0;
      if (inHand != null) return Math.floor(inHand / perTurn());
      if (!v || v.span > o.len * 0.9) return 0;
      b = FT.begins(songFit(), n);
      while (k + 1 < n && b[k + 1] <= v.v0 + v.span / 2 - o.start) k++;
      return k;
    }
    // The setting written plainly: nothing kept that says nothing.
    function tidy(f) {
      if (!f) return null;
      var o = { near: f.near == null ? 100 : f.near };
      if (f.times) o.times = f.times;
      if (f.turns) o.turns = f.turns;
      if (f.marks && f.marks.length) o.marks = f.marks;
      if (f.off) o.off = true;
      return o;
    }
    function setFollow(ch) {
      var f = followOf() || { near: 100 };
      for (var k in ch) f[k] = ch[k];
      before();
      h.setFollow(tidy(f));
      h.refresh();
    }
    function followed(ch) { setFollow(ch); changed(); sync(); }
    function loopIs() { return { len: heard(h.trim(), h.crossfade()), start: h.trim().start }; }
    // A line put at `t` seconds of the replay, or let go (null), and never past
    // another that was put. While a finger holds it every step shows; the step
    // is kept once it lifts.
    function markLine(n, t) {
      var f = followOf();
      if (!f) return;
      var turns = turnsNow(), per = lineCount() / turns, turn = Math.floor(n / per);
      var m = f.marks.filter(function (x) { return x[0] !== n - turn * per || (x[3] || 0) !== turn; }), put = t != null ? marksNow() : null;
      if (put) {
        var own = turns > 1 ? FT.stretch(songFit(), turns, turn) : null;
        t = Math.max(own ? own.from : 0, own ? Math.min(t, own.from + own.len - 0.06) : t);
        t = Math.max(t, (own ? own.from : 0) + FT.room(n - turn * per));
        for (var k in put) {
          if (+k < n) t = Math.max(t, put[k] + FT.room(n - k));
          else if (+k > n) t = Math.min(t, put[k] - FT.room(k - n));
        }
        m.push(FT.mark(n - turn * per, t, loopIs(), turn));
      }
      m.sort(function (a, b) { return (a[3] || 0) - (b[3] || 0) || a[0] - b[0]; });
      setFollow({ marks: m });
      if (tl) tl.draw();
      syncInTime(h.drawingSeconds());
    }
    // Where the lines put somewhere are, in seconds of the replay: the ones the
    // loop has room for (one whose moment it leaves out waits for it).
    function marksNow() { return following() && h.linesPut ? h.linesPut() : {}; }
    // The replay's beats and half beats, in seconds, while Snap is on.
    function placesNow() {
      if (!snapOn()) return null;
      var o = loopIs(), S = FT.slots({ len: o.len, start: o.start, tempo: tempo() }, timesNow(o.len, h.drawingSeconds()));
      return S ? S.filter(function (s) { return s.w < 2; }).map(function (s) { return s.t; }) : null;
    }
    // A line's moment, said: 29.40s in a loop, 1:29.40 in a song.
    function moment(t) {
      if (!isSong(h.trim())) return t.toFixed(2) + 's';
      var c = Math.round(t * 100), s = c % 6000;
      return Math.floor(c / 6000) + ':' + (s < 1000 ? '0' : '') + (s / 100).toFixed(2);
    }
    // Where each line is now, as the lane has it (walked again only when it has changed).
    var laneIs = null, laneWas = null;
    function laneNow() {
      var k = h.laneKey ? h.laneKey() : null;
      if (!laneIs || k == null || k !== laneWas) { laneWas = k; laneIs = h.lane(); }
      return laneIs;
    }
    function lineAt(n) {
      var m = laneNow().marks.filter(function (q) { return q[4] === n; })[0];
      return m ? m[0] : null;
    }
    function lineCount() { return laneNow().marks.reduce(function (k, q) { return q[4] != null ? Math.max(k, q[4] + 1) : k; }, 0); }
    // `n` chosen, or none (null): the strip rings it, the row says where it is,
    // and the drawing lights it.
    function takeLine(n) {
      if (n != null && !following()) return;
      inHand = n;
      syncInTime(h.drawingSeconds());
      if (tl) { if (inHand != null) tl.seeLine(inHand); else tl.draw(); }
    }
    function nudgeLine(dir) {
      var t = inHand != null && !starts(inHand) ? lineAt(inHand) : null, P = placesNow(), step = stepNow(), to;
      if (t == null) return;
      if (P) to = dir > 0 ? P.filter(function (p) { return p > t + 0.004; })[0] : P.filter(function (p) { return p < t - 0.004; }).pop();
      else to = t + dir * (step > 0 && step < 2 ? step : 0.1);
      if (to == null || !(to > 0.04) || !(to < laneNow().seconds - 0.05)) return;
      markLine(inHand, to);
      changed();
      sync();
      if (tl) { tl.seeLine(inHand); tl.showLine(inHand); }
    }
    function chooseLine(n, way) {
      var c = lineCount();
      if (!following() || perTurn() < 2) return;
      n = (n + c) % c;
      inHand = starts(n) ? (n + (way < 0 ? c - 1 : 1)) % c : n;   // never the one that starts it
      sync();
      if (tl) { tl.seeLine(inHand); tl.showLine(inHand); }
    }
    // Turned off, what it opened folds away as it unfolded, then leaves.
    var folded = false;
    function foldMore() {
      if (folded) return;
      if (still() || !ftMore.animate || !ftMore.offsetParent) { ftMore.hidden = true; return; }
      folded = true;
      ftMore.style.overflow = 'hidden';
      var an = ftMore.animate([{ height: global.getComputedStyle(ftMore).height, opacity: 1 }, { height: '0px', opacity: 0 }], { duration: 200, easing: 'cubic-bezier(.4, 0, .2, 1)' });
      an.onfinish = function () { ftMore.style.overflow = ''; if (folded) { folded = false; ftMore.hidden = true; } };
      an.oncancel = function () { ftMore.style.overflow = ''; };
    }
    function syncInTime(secs) {
      if (!ftCard) return;
      var show = !!FT && !!h.follow && h.hasTrack() && h.enabled() && secs > 0, f = show ? following() : null, len = show ? heard(h.trim(), h.crossfade()) : 0;
      if (ftCard.hidden === show) ftCard.hidden = !show;
      if (!f) inHand = null;
      if (!show) { if (h.lineLit) h.lineLit(null); return; }
      setOn(ftOn, !!f);
      var beat = !!tempo(), put = f && f.marks ? marksNow() : {}, marks = Object.keys(put).length;
      var says = !f ? 'Your ' + work + ' keeps its own pace' + (isSong(h.trim()) && len > secs ? ', then rests while the song plays on.' : '.') : !beat ? 'It lasts as long as the music.'
        : f.near ? 'It lasts as long, and its lines start on the beat.' : 'It lasts as long, at your own timing.';
      if (ftSub.textContent !== says) ftSub.textContent = says;
      if (!f) { if (h.lineLit) h.lineLit(null); if (!ftMore.hidden) foldMore(); return; }
      if (ftMore.hidden || folded) { folded = false; if (ftMore.getAnimations) ftMore.getAnimations().forEach(function (a) { a.cancel(); }); ftMore.hidden = false; glideIn(ftMore, 'y'); }
      if (ftNearRow.hidden === beat) ftNearRow.hidden = !beat;
      if (+ftNear.value !== f.near) ftNear.value = f.near;
      fill(ftNear);
      if (ftVal.textContent !== f.near + '%') ftVal.textContent = f.near + '%';
      // Longer than the music by half of it again: it may go round more than once.
      var turns = turnsOf(secs), again = turns.may, n = again ? turns.n : timesNow(len, secs), many = again || !!f.times || secs >= 1.5 * len, lbl = again ? 'Draws itself' : 'Goes round';
      if (ftTimesRow.hidden === many) ftTimesRow.hidden = !many;
      if (ftTimesLbl.textContent !== lbl) ftTimesLbl.textContent = lbl;
      if (ftTimes.textContent !== n + (n === 1 ? ' time' : ' times')) ftTimes.textContent = n + (n === 1 ? ' time' : ' times');
      ftFewer.disabled = n <= 1;
      ftRound.disabled = n >= (again ? turns.most : FT.most(len));
      var at = inHand != null ? lineAt(inHand) : null, first = at != null && starts(inHand);
      if (at == null) inHand = null;
      if (h.lineLit) h.lineLit(inHand);
      if (ftLine.hidden === (at != null)) ftLine.hidden = at == null;
      if (at != null) {
        var name = 'Line ' + (inHand + 1) + ' \u00b7 ' + moment(at), placed = put[inHand] != null;
        if (ftAt.textContent !== name) ftAt.textContent = name;
        ftFree.disabled = !placed;
        ftEarlier.disabled = ftLater.disabled = first;
      }
      var hint = at != null ? first ? again && n > 1 ? 'Your first line starts each time, so it stays.' : 'Your first line starts the music, so it stays.' : '' : marks ? marks === 1 ? 'One line is where you put it.' : marks + ' lines are where you put them.'
        : 'Want a line at a certain moment? ' + (h.lineTap && h.lineTap() ? 'Tap it on your ' + work + '.' : 'Drag it there, in the strip above.');
      if (ftHint.textContent !== hint) { ftHint.textContent = hint; }
      if (ftHint.hidden === !!hint) ftHint.hidden = !hint;
    }
    if (ftEarlier) ftEarlier.addEventListener('click', function () { nudgeLine(-1); });
    if (ftLater) ftLater.addEventListener('click', function () { nudgeLine(1); });
    if (ftFree) ftFree.addEventListener('click', function () { if (inHand != null) { var n = inHand; inHand = null; markLine(n, null); changed(); sync(); if (ftPick) ftPick.focus(); } });
    // Without a pointer: the lines one after another, by this and the arrows.
    if (ftPick) {
      ftPick.addEventListener('click', function () { chooseLine((inHand || 0) + 1); });
      ftPick.addEventListener('keydown', function (e) {
        var d = e.key === 'ArrowRight' || e.key === 'ArrowDown' ? 1 : e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? -1 : 0;
        if (d) { e.preventDefault(); chooseLine((inHand || 0) + d, d); }
      });
    }
    if (ftOn) ftOn.addEventListener('click', function () { if (h.hasTrack()) followed({ off: !!following() }); });
    if (ftNear) {
      ftNear.addEventListener('input', function () { followed({ near: parseInt(ftNear.value, 10) || 0 }); });
      if (nudgers) nudgers(ftNear, { step: 5 });
    }
    [[ftFewer, -1], [ftRound, 1]].forEach(function (pr) {
      if (pr[0]) pr[0].addEventListener('click', function () {
        var len = heard(h.trim(), h.crossfade()), secs = h.drawingSeconds(), turns = turnsOf(secs), n = (turns.may ? turns.n : timesNow(len, secs)) + pr[1];
        if (following() && n >= 1 && n <= (turns.may ? turns.most : FT.most(len))) followed(turns.may ? { turns: n } : { times: n });
      });
    });

    /* ---- Cut on silence (lib/audioloop.js cutFrames). ----------------------
     * A clean cut clicks where the loop's last sample jumps to its first. On,
     * both ends move together, a few thousandths at most, to where the end
     * runs into the start without the jump; the loop keeps its length, so
     * As long as my drawing and whole bars stay exact. On for a new song. Its words
     * say what it moved, from the same arithmetic as the bake; with a smooth
     * restart there is nothing to cut, and they say that. Whatever plays
     * takes the new cut, as a new smooth restart does. */
    var cutSw = $('musicCut'), cutSub = $('musicCutSub');
    function cutNow() {
      var AL = global.SkriblAudioLoop, t = h.trim();
      if (!AL || !AL.cutSeconds || !h.cut || !h.cut() || !h.buffer()) return 0;
      return AL.cutSeconds({ currentAudioBuffer: h.buffer(), trimStart: t.start, trimEnd: t.end, loopCrossfadeMs: h.crossfade(), cut: true });
    }
    function syncCut() {
      if (!cutSw) return;
      var on = !!(h.cut && h.cut()), d = on ? cutNow() : 0, words;
      setOn(cutSw, on);
      cutSw.disabled = !h.hasTrack();
      if (!on) words = 'Each end cuts exactly where it is set.';
      else if (h.crossfade() > 0) words = 'For a clean cut: with Smooth restart on, the restart is already smooth.';
      else if (!h.buffer()) words = 'The two ends move together to where the loop joins without a click.';
      else if (d === 0) words = 'The end already runs into the start without a click.';
      else words = 'Both ends move ' + (Math.abs(d) < EPS ? 'under a thousandth of a second' : Math.abs(d).toFixed(3) + 's') + ' '
        + (d > 0 ? 'later' : 'earlier') + ', to where the end runs into the start without a click.';
      if (cutSub && cutSub.textContent !== words) cutSub.textContent = words;
    }
    if (cutSw) cutSw.addEventListener('click', function () {
      if (!h.hasTrack() || !h.setCut) return;
      setCut(!h.cut());
      touched();
      h.refresh();
      changed();
      rejoin();
    });

    /* ---- The music switch, in the file row. --------------------------------
     * Off is silence now: Play's music and any preview. On again while the
     * drawing plays, the music comes back. A preview is a request of its own,
     * so Hear the whole loop and Hear the restart still play while the switch
     * is off. */
    var sw = $('musicToggle');
    if (sw) sw.addEventListener('click', function (e) {
      e.stopPropagation();          // the row behind it would open the picker
      var on = !h.enabled();
      h.setEnabled(on);
      if (!on) { stopPreview(); h.musicOff(); }
      else if (h.playing()) h.musicOn();
      h.syncRow();
      h.changed();
    });

    // The Restart view's hint: the beats to line up once there is a tempo,
    // the music itself before.
    var rvHint = $('musicRvHint');
    function syncRvHint() {
      if (!rvHint) return;
      var w = (tempo() ? 'Line the beats up across the middle: drag either side.' : 'Drag either side to line the music up across the middle.')
        + ' Pull the dot to blend them.';
      if (rvHint.textContent !== w) rvHint.textContent = w;
    }

    // Everything the drawer says, from the loop as it is: the editors call it
    // at the end of every repaint (their updateTrimUI) and when the drawing's
    // length changes. The length is one walk over every point on the Pad, so
    // it is measured once here, and not at all with no song.
    var hadBeat = false;
    function sync() {
      var secs = h.hasTrack() ? h.drawingSeconds() : 0;
      // The Pad picks when the song's length is known, before it is decoded:
      // the ears start once it is (Flip picks after). A song a draft brings
      // back with a beat Skribl heard is heard again, quietly: its loop and
      // its beat stay as kept (heardIt moves only a new song's pick), and
      // Skribl's pick, the way back to it and Beats know the heard pick
      // again. Not heard again, the pick itself offered the way back
      // ("Back to Skribl's pick", then), and that went to the song's first
      // 20 seconds, 40.8 beats from 0:00. A song brought back with no beat
      // at all is listened to as well, its loop kept and the beat heard set
      // (HEARD IS KEPT): it was never listened to again, and stayed at "Tap
      // it" on every open. Only a tapped beat is not listened over.
      if (!h.hasTrack()) { if (earsFor || pickedNew) forgetEars(); }
      else if (h.buffer) {
        var buf = h.buffer(), kept = tempo();
        if (buf && buf !== earsFor && (pickedNew || !kept || kept.heard)) listenTo(buf);
      }
      // A BEAT LANDING OR LEAVING changes the drawer's height in two ways at
      // once: the tap's row gets shorter or taller in one frame while Beats
      // and Beats in a bar glide in or out. The page is held through it
      // (lib/drawerdetent.js holdThrough), or at its end it clamps and hops.
      var hasBeat = !!(h.hasTrack() && tempo()), det = global.SkriblDrawerDetent;
      var turn = hasBeat !== hadBeat && det && det.holdThrough && detail && detail.offsetParent !== null;
      hadBeat = hasBeat;
      var writes = function () {
        // Smooth restart's switch, words and length too: Flip's draft and file
        // opens set the loop's smooth restart and repainted only the rest, so
        // the line said 19.75s under a switch that said Off (the owner's phone).
        syncCrossfade();
        syncTimes(false);
        syncSteps();
        syncLock();
        syncLength(secs);
        syncBeats();
        syncHear(secs);
        syncTap();
        syncSnap();
        syncBar();
        syncInTime(secs);
      };
      if (turn) det.holdThrough(detail, writes, 320); else writes();
      syncCut();
      syncRvHint();
      syncUndo();
      doorWords();
      if (tl) tl.draw();
      if (rv) rv.draw();
      fwPlace();
    }
    sync();

    return {
      sync: sync, syncCrossfade: syncCrossfade, resetView: resetView,
      matchDrawing: matchDrawing, applyPick: applyPick, stopPreview: stopPreview,
      // Play's music: where the song is (song seconds), or null to hide it.
      playhead: function (t) { if (t == null) { if (tl) tl.playhead(null); if (rv) rv.playhead(null); } else showAt(t); },
      previewing: function () { return pv.on; },
      door: function () { return open; },
      tempo: tempo,
      // The drawing's lines, while it follows its music, and the one chosen.
      lines: function () { return following() ? perTurn() : 0; },
      turnSeen: turnSeen,
      line: function () { return inHand; },
      takeLine: takeLine,
      binned: binned
    };
  }

  global.SkriblMusicDrawer = { wire: wire, tempoFrom: tempoFrom, heard: heard, songOf: songOf };
})(window);
