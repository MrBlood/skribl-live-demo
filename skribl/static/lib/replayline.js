/* How fast a replay runs, and the line that says what you are watching.
 *
 *   SkriblReplayLine.RATES                     the speeds offered, ¼× to 16×
 *   SkriblReplayLine.rate(choice, playMs)      a choice ('fit' or a rate) -> a number
 *   SkriblReplayLine.fromPost(v, drawnMs, inTime)   the author's pick in a post -> a choice
 *   SkriblReplayLine.drawnMs(points)           how long it took to draw
 *   SkriblReplayLine.madeOver(ms)              "over 3 weeks": the sittings' span, or ''
 *   SkriblReplayLine.attach(host, opts)        the line, its speed button and the speeds
 *   SkriblReplayLine.say(opts)                what attach()'s line says, for another to say it
 *   SkriblReplayLine.clockMap(timeline, pts)   replay ms -> the artist's ms
 *   SkriblReplayLine.scrub(bar, opts)          the drawing's shape in the bar, and dragging it
 *   SkriblReplayLine.sitting(fracs, f)         "sitting 4 of 9" at f, or '' (round four's A)
 *
 * THE OWNER'S SPEC (WORKING-AGREEMENTS.md, "Skribl Pad first"): real time,
 * time-lapse and slow motion, about ¼× to 16× plus "fit", and say what you are
 * watching -- "drawn in 47 min · watching at 8×". The owner picked, from the
 * mocks, the speed IN that line (option B): the words say how fast it is, and
 * the speed in them is the button that opens the speeds. One tap picks and
 * closes. Shared by the Pad's preview (editor_draw.js) and the player
 * (app.js), so the two cannot offer different speeds or say it differently.
 *
 * ONLY THE CLOCK IS SCALED. The stored `t` values are the artifact; a speed is
 * a way of looking at them. What the AUTHOR picks travels in the post as
 * `playSpeed` and is where a viewer STARTS, nothing more: the viewer's own
 * pick is never written anywhere but this browser's preview.
 *
 * FIT lands the whole replay in about FIT_MS, never slower than as drawn, and
 * says the real number it chose ("Fit · 94×"), so a fit is never a mystery.
 * It works on the replay's own length (playMs: the author's pause setting
 * applied), which is what the clock actually runs through.
 *
 * "DRAWN IN" IS THE ARTIST'S TIME, pauses and all: every positive gap between
 * consecutive points, uncapped. A take restarts its clock, so the gap across a
 * take boundary is not positive and adds nothing -- the time spent away
 * between takes is not time spent drawing. When the replay skips a tenth or
 * more of that (Trim or Tight on a drawing with long pauses) the line says
 * "long pauses skipped", so "drawn in 47 min" beside a 3-minute replay at 1×
 * never reads as a wrong number.
 */
(function (global) {
  'use strict';

  var RATES = [0.25, 0.5, 1, 2, 4, 8, 16];
  var FIT_MS = 30000;    // Fit: the whole replay in about this long
  var AUTO_MS = 60000;   // Auto: as drawn under a minute of drawing, Fit over it

  function rate(choice, playMs) {
    return choice === 'fit' ? Math.max(1, (playMs || 0) / FIT_MS) : choice;
  }

  /* THE SONG KEEPS UP BETWEEN HALF AND DOUBLE, and keeps its own speed outside
     them. At 2x a song pitched up to stay with the drawing is the better
     trade; at 8x, or a Fit at 94x, it "just sounds like a weird constant
     noise" (the owner, after the desk test, in a post's player). So past
     those the song plays as recorded, under the drawing, which still ends
     it. One rule for the Pad, a link and every post (app.js, inlineplayer.js).
     And the viewer's own pick, when there is one ("maybe should have the
     option of music replay speed too?"; all yes to A): 'with' the drawing at
     every speed, or 'own', its normal speed at every speed. */
  function songRate(r, pick) { return pick === 'with' ? r : pick === 'own' ? 1 : r >= 0.5 && r <= 2 ? r : 1; }

  /* The post's `playSpeed`: 'auto', 'drawn', 'fit' or one of RATES. Anything
     else, and a post from before it existed, plays as drawn -- which is
     exactly how every post played until now. One that follows its music
     (`inTime`) is as long as the music however long it took, so Auto starts
     it in time with it. */
  function fromPost(v, drawnMs, inTime) {
    if (v === 'fit' || RATES.indexOf(v) >= 0) return v;
    return v === 'auto' && drawnMs > AUTO_MS && !inTime ? 'fit' : 1;
  }

  function drawnMs(pts) {
    var ms = 0;
    for (var i = 1; i < (pts ? pts.length : 0); i++) {
      var g = pts[i].t - pts[i - 1].t;
      if (g > 0) ms += g;
    }
    return ms;
  }

  function words(ms) {
    var s = Math.round(ms / 1000), m = Math.round(ms / 60000);
    return s < 60 ? Math.max(1, s) + ' sec'
      : m < 60 ? m + ' min'
      : Math.floor(m / 60) + ' hr' + (m % 60 ? ' ' + m % 60 + ' min' : '');
  }

  /* OVER HOW LONG IT WAS MADE (the Studio's sittings, the owner's "All yes",
     Dec 12): a line's `over` (skribl/validation.py _payload_sittings), as
     the pill says it after the time: "over 3 weeks"; '' under two days, where
     the time it took says enough. */
  function madeOver(ms) {
    var d = (+ms || 0) / 864e5;
    return d < 2 ? '' : 'over ' + (d < 14 ? Math.round(d) + ' days' : d < 61 ? Math.round(d / 7) + ' weeks'
      : d < 730 ? Math.round(d / 30.44) + ' months' : Math.round(d / 365.25) + ' years');
  }

  function label(r) {
    return r === 0.25 ? '¼×' : r === 0.5 ? '½×'
      : (r < 10 ? Math.round(r * 10) / 10 : Math.round(r)) + '×';
  }

  /* WHAT A LINE SAYS, worked out once for every line there is: attach()'s words, below, and the ones a
     full screen wears (lib/ownink.js), which read `o` off the host (`_skLine`). */
  function say(o) {
    var c = o.choice(), p = o.playMs(), d = o.drawnMs ? o.drawnMs() : null, r = rate(c, p), mo = d && o.madeMs ? madeOver(o.madeMs()) : '';
    // One that follows its music (lib/musicfit.js), at the speed it was set to: in time with it.
    var it = !!(o.inTime && o.inTime()), on = it && c === 1;
    return { choice: c, time: on, speed: on ? 'in time with its music' : (c === 'fit' ? 'Fit · ' : '') + label(r),
      made: d ? '<span class="rl-m">Drawn in </span><b>' + words(d) + '</b>' + (mo ? '<span class="rl-m"> ' + mo + '</span>' : '') +
        '<span class="rl-m"> · </span>' : o.lead ? o.lead() || '' : '',
      skips: !it && !!(d && d - p >= d / 10 && d - p >= 1000), song: o.song && o.song() ? o.songPick() || (songRate(r) === r ? 'with' : 'own') : '' };
  }

  var CARET = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5"/></svg>';
  var n = 0;

  /* attach(host, { choice, pick, playMs, drawnMs, fit, lead, song, songPick, pickSong })
   *   choice()   the current choice ('fit' or a rate)
   *   pick(c)    the caller applies a new choice (re-anchoring its own clock)
   *   playMs()   the replay's length at 1×, for Fit and its number
   *   drawnMs()  the artist's time, or null where it means nothing (a Flip)
 *   madeMs()   over how long it was made (the sittings' span, a line's
 *              `over`): "Drawn in 4 hr 12 min over 3 weeks"; omitted or 0, nothing
   *   fit        false to leave Fit out (a Flip loops; it has no "whole")
   *   lead()     what the line opens with when there is no drawn time -- the
   *              in-post player's "<b>12 pages</b> · " for a Flip -- or omitted
   *   song()     the drawing has a song: a second pill opens with the speeds,
   *              With the drawing or Normal speed (THE SONG'S PILL, below);
   *              songPick() the viewer's pick, 'with', 'own' or null, and
   *              pickSong(p) the caller applies one (restarting its song)
   *   inTime()   the drawing follows its music (its song's `follow`): at the
   *              speed it was set to it is "in time with its music", and its
   *              pace is the song's, so no pauses are said to be skipped
   * Returns { update, close }. The caller calls update() whenever the
   * drawing or the choice changes under it. */
  function attach(host, o) {
    if (!host || !o) return null;
    var id = 'rl' + (++n);
    host.classList.add('replay-line');
    host._skLine = o;
    /* The quiet words are in .rl-m spans, so a page that cannot name a
       muted colour (the in-post player, on a host's page) can quieten them
       and leave the numbers at full strength. */
    host.innerHTML = '<span class="rl-text"><span class="rl-drawn"></span>' +
      '<span class="rl-m rl-at">watching at</span> <button type="button" class="rl-speed" aria-expanded="false" aria-controls="' + id +
      '"><span></span>' + CARET + '</button><span class="rl-skip">long pauses skipped</span></span>' +
      '<span class="rl-chips" id="' + id + '" role="group" aria-label="Speed" hidden>' +
      RATES.map(function (r) { return '<button type="button" data-r="' + r + '">' + label(r) + '</button>'; }).join('') +
      (o.fit === false ? '' : '<button type="button" data-r="fit" title="The whole replay in about 30 seconds">Fit</button>') +
      '</span>' +
      /* THE SONG'S PILL (the owner's all yes to A of "Text, Song and Drafts"):
         with the speeds, for a drawing with a song. The lit choice is what
         the song is doing at this speed (the rule, songRate) until the viewer
         picks; their pick then holds at every speed. */
      (o.song ? '<span class="rl-chips rl-song" role="group" aria-label="Song" hidden><span class="rl-song-k" aria-hidden="true">Song</span>' +
        '<button type="button" data-s="with">With the drawing</button><button type="button" data-s="own">Normal speed</button></span>' : '');
    var btn = host.querySelector('.rl-speed'), chips = host.querySelector('.rl-chips'), song = host.querySelector('.rl-song');
    var drawn = host.querySelector('.rl-drawn'), skip = host.querySelector('.rl-skip'), at = host.querySelector('.rl-at');

    function open(on) {
      chips.hidden = !on;
      if (song) song.hidden = !on || !o.song();
      btn.setAttribute('aria-expanded', '' + on);
      host.classList.toggle('open', on);
    }
    function update() {
      var s = say(o);
      at.hidden = s.time;
      btn.firstChild.textContent = s.speed;
      drawn.innerHTML = s.made;
      skip.hidden = !s.skips;
      // The speeds lit by the choice, the song's two (data-s) by what it is doing.
      host.querySelectorAll('.rl-chips button').forEach(function (b) {
        b.setAttribute('aria-pressed', '' + (b.dataset.s ? b.dataset.s === s.song : b.dataset.r === String(s.choice)));
      });
    }
    btn.addEventListener('click', function () { open(chips.hidden); });
    // One tap picks and closes, a speed or the song's choice. On the pills, not
    // the host: a line built again on the same host (the link page's stand-in,
    // then its own) takes its pills, and their taps, with it.
    function tap(e) {
      var b = e.target.closest('button');
      if (!b) return;
      if (b.dataset.s) o.pickSong(b.dataset.s); else o.pick(b.dataset.r === 'fit' ? 'fit' : +b.dataset.r);
      update();
      open(false);
      btn.focus();
    }
    chips.addEventListener('click', tap);
    if (song) song.addEventListener('click', tap);
    host.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !chips.hidden) { open(false); btn.focus(); e.stopPropagation(); }
    });
    document.addEventListener('pointerdown', function (e) {
      if (!chips.hidden && !host.contains(e.target)) open(false);
    });
    update();
    return { update: update, close: function () { open(false); } };
  }

  /* THE ARTIST'S CLOCK. A replay runs through the pauses the author kept and
     skips the rest, so its milliseconds are not the artist's. This maps one
     to the other: each point's replay time (timeline[k].playT) against its
     drawing time (the positive gaps so far, as drawnMs() counts them), and
     between two points it moves in proportion, so a squeezed 40-minute pause
     passes in its 50ms instead of jumping. */
  function clockMap(tl, pts) {
    var d = [0], acc = 0, k;
    for (k = 1; k < tl.length; k++) {
      var g = pts[tl[k].i].t - pts[tl[k - 1].i].t;
      if (tl[k - 1].fresh) acc = 0;   // drawn again under its song: the artist's clock too
      d.push(acc += g > 0 ? g : 0);
    }
    return function (ms) {
      var lo = 0, hi = tl.length - 1;
      if (hi < 1 || ms >= tl[hi].playT) return acc;
      while (lo < hi - 1) { k = (lo + hi) >> 1; if (tl[k].playT <= ms) lo = k; else hi = k; }
      var span = tl[hi].playT - tl[lo].playT;
      return d[lo] + (span > 0 ? (d[hi] - d[lo]) * (ms - tl[lo].playT) / span : 0);
    };
  }
  function clock(ms) {
    var s = Math.floor(ms / 1000), h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60;
    return (h ? h + ':' + (m < 10 ? '0' : '') : '') + m + ':' + (s % 60 < 10 ? '0' : '') + s % 60;
  }

  /* THE SCRUBBER (the owner's pick S3 from the mocks).
   *
   * THE DRAWING'S SHAPE IN THE BAR: one column per few pixels, as tall as the
   * ink laid down in that stretch of the replay, flat where the artist
   * paused. An outline, a fill and the details read as shapes you can aim at,
   * and on a two-hour piece that is the difference between finding the moment
   * the face went in and guessing. Played columns are the accent; the rest
   * are the accent faded. Painted in the bar's own `color`, so the theme is
   * styles.css's business and not this file's.
   *
   * THE ARTIST'S CLOCK IN A BUBBLE while dragging, so "where am I" is
   * answered in the time the line talks in. It rides LIFT px over a finger or
   * a pen, and up with it into fine scrub: 10px over the bar was under the
   * fingertip and on the line's words on the owner's iPhone (P5, their pick
   * A). A mouse covers nothing, so there it keeps to 10px over the bar. Kept
   * on screen at both ends; the words beside the bar fade while it shows
   * (styles.css), so two lines of words never sit on each other.
   *
   * FINE SCRUB: slide the finger up off the bar and the same movement covers
   * half, then a quarter, of the replay (iPhone video does this). A press
   * jumps to where it lands; after that every move is RELATIVE, which is what
   * makes the slower pace possible at all.
   *
   * AND THE DRAWING ITSELF, A RECORD UNDER THE FINGER (scratch to watch, the
   * owner's "All yes", Dec 16): drag(surface) hands the drawing to
   * lib/tappause.js scratch(), which owns the gesture on every surface (a
   * sideways drag at the finger's speed, back un-drawing; held still, it runs
   * on at 4x, 8x, 16x; a tap still pauses). Here it moves the bar and says the
   * clock over it, with a hold's speed beside it.
   *
   * scrub(bar, { points, total, map, frac, seek, start, end, shape, draw, tip })
   *   points()  the timeline (each with x, y, playT, start)
   *   total()   the replay's length at 1x
   *   map()     clockMap() for it, or null (a Flip: no artist's clock)
   *   frac()    where the replay is, 0..1
   *   seek(f)   show the drawing at f
   *   start()   a drag began (hold the replay); end() it ended
   *   shape()   optional: the columns already worked out (0..1, any count),
   *             which win over points() -- the in-post player has them
   *             before it has the drawing, and keeps them after
   *   draw(ctx, f, w, h, dpr)  optional: paint the bar yourself (the
   *             in-post player draws a Flip's pages); return false to leave
   *             it to the columns. The caller's code, so a surface that
   *             needs neither does not carry it.
   *   tip(f)    optional: the bubble's words instead of the clock
   * Returns { paint(f), reset(), drag(surface, on) }.
   *
   * A DOT IN EACH NEW COLOUR WHERE A LINE CHANGED IT (the owner, of the
   * desktop checks: "the scrubber shows nothing during the recolor part", and
   * then "all yes" to B of the mock). A recolour lays no ink, so the columns
   * were empty while colours ran; each moment is now a dot of the colour it
   * gave, in the middle of its run, found in the timeline itself (the pair of
   * entries lib/recolorplay.js place() puts there a RUN apart, the first in
   * the new colour), so every player that hands over its points has them and a
   * Flip, whose points are none, has none. Played, a dot is whole; ahead, half
   * as strong, as the columns are faded. A colour that would not read on the
   * track (under 3:1 against what is painted there) is ringed in the bar's own
   * colour, which does, in both themes. */
  var FINE = [[110, 0.25], [48, 0.5]], LIFT = 56;
  function rgbOf(c) {
    var m = /^#([0-9a-f]{6})$/i.exec(c || '');
    if (m) return [parseInt(m[1].slice(0, 2), 16), parseInt(m[1].slice(2, 4), 16), parseInt(m[1].slice(4), 16), 1];
    m = /rgba?\(([^)]+)\)/.exec(c || '');
    // color-mix()'s colour as the browser hands it back, color(srgb r g b / a), each 0 to 1
    var s = !m && /color\(srgb ([^)]+)\)/.exec(c || '');
    if (!m && !s) return null;
    var v = (m || s)[1].split(/[\s,/]+/).map(parseFloat), k = s ? 255 : 1;
    return [v[0] * k, v[1] * k, v[2] * k, v.length > 3 ? v[3] : 1];
  }
  function over(a, b) { return [0, 1, 2].map(function (k) { return a[k] * a[3] + b[k] * (1 - a[3]); }); }
  function lum(c) {
    return [0.2126, 0.7152, 0.0722].reduce(function (s, w, k) {
      var v = c[k] / 255; return s + w * (v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4));
    }, 0);
  }
  // What is painted where the bar is: its own ground over its ancestors'.
  function behind(el) {
    var ls = [], c = [255, 255, 255];
    for (; el && el.nodeType === 1; el = el.parentElement) {
      var b = rgbOf(getComputedStyle(el).backgroundColor);
      if (b && b[3] > 0) { ls.push(b); if (b[3] >= 1) break; }
    }
    while (ls.length) c = over(ls.pop(), c);
    return c;
  }
  function scrub(bar, o) {
    if (!bar || !o) return null;
    bar.classList.add('rl-scrub');
    /* ITSELF, FOR ANOTHER TO WEAR (`_skScrub`; a full screen's line, lib/ownink.js, which is this one's with
       another face): while one is worn, it is the one that is painted, dragged from the drawing and spoken on. */
    var me = bar._skScrub = { o: o, bar: bar, paint: paint, moments: moments, reset: function () { cols = null; }, drag: dragOn, worn: null };
    var cv = document.createElement('canvas'), tip = document.createElement('span'),
        head = document.createElement('span');
    cv.className = 'rl-strip'; tip.className = 'rl-bubble'; head.className = 'rl-head';
    [cv, head, tip].forEach(function (e) { e.setAttribute('aria-hidden', 'true'); bar.appendChild(e); });
    var cols = null, drawnCol = -2, drag = null, marks = [], marksOf = null;
    function moments() {
      var tl = o.points() || [], T = o.total() || 1;
      if (tl === marksOf) return marks;
      marksOf = tl; marks = [];
      for (var k = 0; k < tl.length; k++) {
        var e = tl[k], n = tl[k + 1];
        if (e.rc && !e.rcEnd) marks.push({ f: (e.playT + (n && n.rcEnd ? n.playT : e.playT)) / 2 / T, c: e.color });
      }
      return marks;
    }

    function bin() {
      var tl = o.points() || [], T = o.total() || 1, w = bar.clientWidth;
      var n = Math.max(12, Math.round(w / 5)), c = new Array(n).fill(0), mx = 0, k;
      var sh = o.shape && o.shape();
      drawnCol = -2;
      if (sh && sh.length) {
        // Stored at a fixed count; each column here takes the tallest of the
        // stored ones it covers, so a narrow bar keeps its peaks.
        cols = c.map(function (_, j) {
          var v = 0, q = Math.floor(j * sh.length / n), e = Math.max(q + 1, Math.floor((j + 1) * sh.length / n));
          for (; q < e && q < sh.length; q++) v = Math.max(v, sh[q]);
          return v;
        });
        return;
      }
      for (k = 1; k < tl.length; k++) {
        if (tl[k].start) continue;
        var j = Math.min(n - 1, Math.floor(tl[k].playT / T * n));
        c[j] += Math.hypot(tl[k].x - tl[k - 1].x, tl[k].y - tl[k - 1].y);
      }
      for (k = 0; k < n; k++) mx = Math.max(mx, c[k]);
      // No ink to show (a Flip, whose pages are not a stroke timeline): an
      // even track, so the played part still reads.
      cols = c.map(function (v) { return mx ? (v ? Math.sqrt(v / mx) : 0) : 0.2; });
    }
    function paint(f) {
      if (me.worn) return me.worn.paint(f);
      var dpr = Math.min(2, window.devicePixelRatio || 1), w = bar.clientWidth, h = bar.clientHeight;
      if (!w || !h) return;
      // A new width is a new number of columns, so it bins again.
      if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) {
        cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); cols = null;
      }
      if (!cols) bin();
      f = Math.max(0, Math.min(1, f));
      head.style.left = f * 100 + '%';   // the playhead moves smoothly; the columns step
      // A painter of the caller's may fill continuously, so its key is the
      // playhead's device pixel; the columns step.
      var n = cols.length, at = Math.round(f * (o.draw ? cv.width : n));
      if (at === drawnCol) return;   // only when the playhead crosses a column
      drawnCol = at;
      var x = cv.getContext('2d'), cw = cv.width / n, H = cv.height;
      x.clearRect(0, 0, cv.width, H);
      var ink = x.fillStyle = getComputedStyle(bar).color;
      if (o.draw && o.draw(x, f, cv.width, H, dpr) !== false) return;
      var cuts = chapters(x, cv.width, H, dpr);
      x.fillStyle = ink;
      at = Math.round(f * n);
      for (var k = 0; k < n; k++) {
        if (!cols[k] || cuts && cuts.some(function (c) { return Math.abs(c - (k + 0.5) * cw) < 2 * dpr + cw * 0.3; })) continue;
        var ch = Math.max(2 * dpr, (0.15 + 0.85 * cols[k]) * H * 0.78);
        x.globalAlpha = k < at ? 1 : 0.36;
        x.fillRect(k * cw + cw * 0.2, (H - ch) / 2, cw * 0.6, ch);
      }
      var ms = moments(), track = ms.length ? behind(bar) : null;
      for (k = 0; k < ms.length; k++) {
        var c = rgbOf(ms[k].c);
        if (!c) continue;
        var la = lum(over(c, track)), lb = lum(track);
        x.globalAlpha = ms[k].f < f ? 1 : 0.5;
        x.beginPath(); x.arc(ms[k].f * cv.width, H / 2, 3.5 * dpr, 0, 2 * Math.PI);
        x.fillStyle = ms[k].c; x.fill();
        if ((Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05) < 3) { x.strokeStyle = ink; x.lineWidth = dpr; x.stroke(); }
      }
      x.globalAlpha = 1; x.fillStyle = ink;
    }
    /* THE SITTINGS, LIKE CHAPTERS (round four's A, the owner's "Yes", Dec 13):
     * o.sittings() gives where each sitting after the first began, each a
     * fraction of the replay (a post's line `begins` over its `play`; the Pad
     * works out its own from its takes). The track breaks there, the page
     * showing through, each sitting a track of its own with round ends, as
     * chapters do; nothing snaps to one (the owner's "exact control"). The bar's
     * own ground steps aside while it is drawn here, in the bar's own colour,
     * so a break is truly open: on a page, a band or a drawing alike. The
     * breaks, in the canvas's pixels, or null for a drawing of one sitting. */
    function chapters(x, W, H, dpr) {
      var g = o.sittings && o.sittings(), e = [0], k;
      bar.style.background = '';
      if (!g || !g.length) return null;
      var st = getComputedStyle(bar), c = rgbOf(st.backgroundColor), gw = 3 * dpr,
          rr = (parseFloat(st.borderTopLeftRadius) || 0) * dpr;   // each sitting rounded as the bar is
      bar.style.background = 'none';
      g.forEach(function (v) { e.push(v * W); });
      e.push(W);
      if (c) x.fillStyle = 'rgba(' + c + ')';
      for (k = 1; c && k < e.length; k++) {
        var a = e[k - 1] + (k > 1 ? gw / 2 : 0), b = e[k] - (k < e.length - 1 ? gw / 2 : 0);
        if (b <= a) continue;
        x.beginPath();
        if (x.roundRect) x.roundRect(a, 0, b - a, H, Math.min(rr, H / 2, (b - a) / 2)); else x.rect(a, 0, b - a, H);
        x.fill();
      }
      return e.slice(1, -1);
    }
    // r is the bar's box; lift how far over it the bubble's foot wants to be.
    function speak(f, fine, r, lift, fast) {
      var T = o.total() || 0, m = o.map && o.map(), vw = document.documentElement.clientWidth,
          w = sitting(o.sittings && o.sittings(), f);
      tip.textContent = ((o.tip && o.tip(f)) || clock(m ? m(f * T) : f * T)) + (w ? ' · ' + w : '')
        + (fine < 1 ? '  · fine ' + label(fine) : '') + (fast ? '  · ' + label(fast) : '');
      var w = tip.offsetWidth / 2;
      tip.style.left = Math.max(w + 8, Math.min(vw - w - 8, r.left + f * r.width)) - r.left + 'px';
      tip.style.bottom = 'calc(100% + ' + Math.max(10, Math.min(lift, r.top - tip.offsetHeight - 8)) + 'px)';
    }
    function begin(e, f) {
      drag = { x: e.clientX, f: f, id: e.pointerId };
      bar.classList.add('dragging');
      o.start();
      move(e);
    }
    function move(e) {
      if (!drag || e.pointerId !== drag.id) return;
      var r = bar.getBoundingClientRect(), up = r.top - e.clientY, fine = 1;
      FINE.forEach(function (p) { if (fine === 1 && up > p[0]) fine = p[1]; });
      drag.f = Math.max(0, Math.min(1, drag.f + (e.clientX - drag.x) / r.width * fine));
      drag.x = e.clientX;
      o.seek(drag.f); paint(drag.f); speak(drag.f, fine, r, e.pointerType === 'mouse' ? 10 : up + LIFT);
    }
    function finish(e) {
      if (!drag || (e && e.pointerId !== drag.id)) return;
      drag = null;
      bar.classList.remove('dragging');
      o.end();
    }
    bar.addEventListener('pointerdown', function (e) {
      if (e.button > 0) return;
      try { bar.setPointerCapture(e.pointerId); } catch (_) {}
      var r = bar.getBoundingClientRect();
      e.preventDefault();
      begin(e, Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)));
    });
    bar.addEventListener('pointermove', move);
    bar.addEventListener('pointerup', finish);
    bar.addEventListener('pointercancel', finish);

    function dragOn(surface, on) {
      var T = global.SkriblTapPause, w = me;
      if (T && T.scratch) T.scratch(surface, { on: on, total: o.total, frac: o.frac,
        start: function () { (w = me.worn || me).hold(); }, seek: function (f, rt, e) { w.moved(f, rt, e); }, end: function () { w.gone(); } });
    }
    me.hold = function () { bar.classList.add('dragging'); o.start(); };
    // The clock rides LIFT over a finger or a pen, as on the bar; over a mouse, just over the bar.
    me.moved = function (f, rt, e) {
      var r = bar.getBoundingClientRect();
      o.seek(f); paint(f); speak(f, 1, r, !e || e.pointerType === 'mouse' ? 10 : r.top - e.clientY + LIFT, rt);
    };
    me.gone = function () { bar.classList.remove('dragging'); o.end(); };
    return me;
  }

  /* WHICH SITTING YOU ARE WATCHING (round four's A): "sitting 4 of 9" at the
   * fraction f of a replay whose sittings after the first began at the
   * fractions g (o.sittings), or '' for a drawing made in one sitting. Said
   * between the two clocks where a player has them, and in the bubble. */
  function sitting(g, f) {
    if (!g || !g.length) return '';
    var n = 1;
    g.forEach(function (v) { if (v <= f) n++; });
    return 'sitting ' + n + ' of ' + (g.length + 1);
  }

  global.SkriblReplayLine = {
    RATES: RATES, FIT_MS: FIT_MS, rate: rate, songRate: songRate, fromPost: fromPost,
    drawnMs: drawnMs, words: words, madeOver: madeOver, label: label, say: say, attach: attach,
    clockMap: clockMap, clock: clock, scrub: scrub, sitting: sitting
  };
})(window);
