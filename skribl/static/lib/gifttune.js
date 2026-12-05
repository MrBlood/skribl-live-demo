/* THE GIFT'S TUNE (Wrap, step 4; DECISIONS.md, "Wrap, mocked", answer 9,
 * the owner's A, "hand over"): silent until the Open tap; the gift's tune
 * plays as the paper comes off and glides into the drawing's own music; with
 * none, it plays to its end and fades. Watch again plays the drawing's music
 * only. A post's mute is respected throughout.
 *
 * One module for the players that open a wrap (app.js, the link page;
 * inlineplayer.js, a card), fetched only for a wrap whose paper plays a tune
 * (its `tune: true`), so a drawing without one pays nothing.
 *
 * ITS BYTES BEFORE THE TAP, ITS SOUND ONLY FROM IT. A tune is posted as WAV,
 * six seconds of stereo about 1.15 MB, and it has until the hand over (0.6 s
 * after the tap for Lift) to come: asked for in the tap, on a phone's
 * connection it came too late and did not play at all (verify_wrapopen's
 * row, red at 9 Mbps). So a player asks for it where the paper is seen with
 * the sound on (the link page with the page, a card once in view), once;
 * nothing of it plays until the tap.
 *
 *   SkriblGiftTune.ask(src) -> a promise of the tune's bytes, asked for once
 *     a page (a failure is forgotten, so the tap asks again)
 *
 *   SkriblGiftTune.start(o) -> { at, xf, mute(off), stop(), playing() }
 *     o.ctx     the player's AudioContext, or none: one is made here, in the
 *               tap (a browser lets sound begin only in a gesture)
 *     o.src     the tune's address (/s/<id>/paper/tune)
 *     o.on      whether the player's sound is on (its mute)
 *     o.ms      how long the paper takes to come off
 *     o.music   whether the drawing has music of its own to hand over to
 *     o.fade    the artist's Fade (the wrap's paper's `fade`, ms; the Post
 *               sheet's, under the tune): how long the hand over takes, or
 *               with no music, how long the tune's end fades. A post made
 *               before it says none: 1.8 s over, 1.2 s at its end
 *     o.ended   told once, when the tune is over (the link page lets go of
 *               the phone's audio session then)
 *   at, xf      with music of its own: when the drawing's music begins
 *               (performance.now()) and how long it rises (ms), while the
 *               tune falls over the same time. Without, 0.
 *   mute(off)   the player's mute, glided as it glides its own music
 *   stop()      a pause, a scrub or Watch again: the tune fades in a moment
 *               and is over, and the drawing's music is the player's again
 *
 *   SkriblGiftTune.rise(g, ms)
 *     a fade gain the player has just begun its music on (lib/audioloop.js
 *     fadeIn's; inlineplayer.js's word-for-word copy) rises over `ms`
 *     instead of 5ms, to where it was going, and its glide record says so,
 *     so a mute or a stop meanwhile starts from where the rise has got to
 *
 * CAL'S CALL, the owner's to undo: the hand over begins three quarters of
 * the way through the paper coming off and takes the artist's Fade (1.8 s
 * until they move it); with no music of the drawing's own, the tune's end
 * fades over it; a tune not here by the hand over (a slow phone) does not
 * play, so the drawing's music is never held for it, and one with nothing to
 * hand over to waits at most 3 s. A Fade of 0 is as short as a fade goes
 * without a click (IN).
 */
(function (global) {
  'use strict';
  var HAND = 0.75, XF = 1800, END = 1200, WAIT = 3000, IN = 0.03, OUT = 0.12, LEAD = 0.03;

  function now() { return global.performance.now(); }

  // Asked for once a page. A failure is forgotten, so the tap asks again,
  // and always caught: a page that asked early and dropped the answer (the
  // link page, a card) says nothing in its console when there is no tune.
  var asked = {};
  function ask(src) {
    var p = asked[src];
    if (!p) {
      p = asked[src] = global.fetch(src, { credentials: 'same-origin' })
        .then(function (r) { if (!r.ok) throw new Error('no tune'); return r.arrayBuffer(); });
      p.catch(function () { if (asked[src] === p) delete asked[src]; });
    }
    return p;
  }

  function rise(g, ms) {
    var p = g.gain, t = g.at != null ? g.at : g.context.currentTime + LEAD,
        to = p._glide ? p._glide.v1 : 1, end = t + ms / 1000;
    p.cancelScheduledValues(t);
    p.setValueAtTime(0, t);
    p.linearRampToValueAtTime(to, end);
    p._glide = { v0: 0, t0: t, v1: to, t1: end };
  }

  function start(o) {
    var AC = global.AudioContext || global.webkitAudioContext, ctx = o.ctx, t0 = now(),
        done = false, src = null, env = null, sw, hand, me,
        set = typeof o.fade === 'number' && o.fade >= 0,
        xf = set ? Math.max(IN * 1000, Math.min(4000, o.fade)) : XF, end = set ? xf : END;
    if (!ctx && AC) { try { ctx = new AC(); } catch (e) { ctx = null; } }
    if (!ctx || !o.src) return null;
    if (ctx.state === 'suspended' && ctx.resume) { try { ctx.resume(); } catch (e) {} }
    hand = o.music ? t0 + Math.max(0, o.ms || 0) * HAND : 0;
    me = { at: hand, xf: o.music ? xf : 0 };
    function over() {
      if (done) return;
      done = true;
      if (o.ended) o.ended();
    }
    // The tune's own switch, ahead of the speakers: the player's mute.
    sw = ctx.createGain();
    sw.gain.value = o.on ? 1 : 0;
    sw.connect(ctx.destination);
    // A copy decoded: decoding takes its bytes, and they are the page's.
    ask(o.src)
      .then(function (ab) { return ctx.decodeAudioData(ab.slice(0)); })
      .then(function (buf) {
        var late = now(), t, D, p, h;
        // Stopped meanwhile, or its moment has passed: the drawing's music
        // is never held for a tune still on its way.
        if (done || (o.music ? late > hand - 100 : late > t0 + WAIT)) return over();
        t = ctx.currentTime + LEAD;
        D = buf.duration;
        src = ctx.createBufferSource();
        src.buffer = buf;
        env = ctx.createGain();
        p = env.gain;
        p.setValueAtTime(0, t);
        p.linearRampToValueAtTime(1, t + IN);   // from silence: no click where it begins
        if (o.music) {
          // THE HAND OVER: the tune falls as the drawing's music rises.
          h = Math.max(t + IN, Math.min(t + (hand - late) / 1000, t + D - xf / 1000));
          p.setValueAtTime(1, h);
          p.linearRampToValueAtTime(0, h + xf / 1000);
          D = Math.min(D, h - t + xf / 1000);
        } else {
          // NOTHING TO HAND OVER TO: it plays to its end, the end fading.
          p.setValueAtTime(1, Math.max(t + IN, t + D - end / 1000));
          p.linearRampToValueAtTime(0, t + D);
        }
        src.connect(env);
        env.connect(sw);
        src.onended = function () { try { src.disconnect(); env.disconnect(); sw.disconnect(); } catch (e) {} over(); };
        src.start(t);
        src.stop(t + D + 0.02);
      })
      .catch(function () { over(); });
    me.mute = function (off) {
      var t = ctx.currentTime;
      sw.gain.cancelScheduledValues(t);
      sw.gain.setValueAtTime(sw.gain.value, t);
      sw.gain.linearRampToValueAtTime(off ? 0 : 1, t + 0.005);
    };
    me.stop = function () {
      me.at = 0;
      if (!src || done) return over();
      var t = ctx.currentTime;
      env.gain.cancelScheduledValues(t);
      env.gain.setValueAtTime(env.gain.value, t);
      env.gain.linearRampToValueAtTime(0, t + OUT);
      try { src.stop(t + OUT + 0.02); } catch (e) {}
    };
    me.playing = function () { return !done; };
    return me;
  }

  global.SkriblGiftTune = { ask: ask, start: start, rise: rise, HAND: HAND, XF: XF, END: END };
})(window);
