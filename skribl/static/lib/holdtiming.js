/* Per-page timing — the ONE definition of how long a page lasts and how much
 * of a drawing page has been revealed, shared by the Flip editor and every
 * surface that plays one.
 *
 * A page with `hold: n` occupies n base-fps slots instead of one. That is a
 * two-line idea, and it was implemented twice:
 *
 *     flip.js  frameHold()      clamp to [1, MAX_HOLD], default 1
 *     flip.js  runPlayTimer()   a self-rescheduling setTimeout per page
 *     app.js   flipHolds        the SAME clamp, with the 4 written out again
 *     app.js   flipIndexAt()    a cumulative table, elapsed -> page index
 *
 * The two schedulers disagreed. app.js's cumulative table was right the whole
 * time; flip.js's timer took its delay from frames[playI] AFTER playStep() had
 * advanced playI, and never wrapped playI, so a hold stretched the page BEFORE
 * the one carrying it and was ignored entirely from the second loop onward.
 * Reported as "hold doesn't do anything noticeable", which is exactly what it
 * did. What makes that expensive is not the bug, it is that the EDITOR was
 * disagreeing with what a viewer sees: nothing in the preview could reveal it.
 *
 * Same shape as the eraser multiplier before lib/erasersize.js and
 * MAX_LOOP_SECONDS before lib/looptrim.js — a rule duplicated across surfaces
 * with nothing forcing the copies to agree. This module owns the clamp, the
 * cumulative table, and the two questions each surface actually asks:
 *
 *     displayAt()  which page is on screen at time t  (the player's clock)
 *     pageMs()     how long page i should stay up      (the editor's timer)
 *
 * A PAGE THAT DRAWS ITSELF IS EXEMPT FROM fps, which is why this module now
 * denominates a page in MILLISECONDS rather than in fps slots. `hold` says how
 * many slots a still page occupies; `draw` says the page replays its own
 * strokes over their recorded timing instead, exactly as the Pad does, and a
 * stroke timeline is not a whole number of slots at any frame rate.
 *
 * pageMs() is the one answer both questions are now built on: a still page is
 * holdOf()/fps, a drawing page is its own span. Everything else — the
 * cumulative table, the cycle duration, elapsed -> index — falls out of it, so
 * a drawing page cannot mean one thing in the editor and another in the player.
 * That is the same failure this module was created for; `draw` is simply the
 * second field capable of causing it.
 *
 * THE SLOT-DENOMINATED API IS GONE rather than kept beside this one. table(),
 * units(), durationMs(), indexAt() and slotMs() answered the same question in
 * a unit that can no longer express every page, and two ways to ask "how long
 * is page i" is the duplication this file was extracted to remove. A document
 * with no `draw` gets identical numbers either way, so no existing post
 * changes.
 *
 * AND THE SECOND HALF OF THE SAME LESSON, learned one release later. `draw`
 * shipped with pageMs() shared and the RENDER left to each surface, so four of
 * them — the editor's reveal loop, app.js, inlineplayer.js and flip.js's
 * exporter — each turned a progress into a stroke count themselves. They
 * agreed in the middle of the range and disagreed at both ends. The inline
 * player decided a page was still whenever its progress read 0, which is also
 * what a drawing page reads at the instant it begins, so on the feed alone a
 * Draw-on page opened FINISHED and then wiped and redrew; the exporter
 * re-denominated the page in fps slots and ran it short. Neither was visible
 * from the editor, which is the same blind spot as the original bug above.
 *
 *     dueCount()   how much of page i is on screen at progress p
 *
 * is therefore here beside pageMs(), and for the same reason: how long a page
 * lasts and how much of it you can see are one question asked twice.
 *
 * The two mechanisms stay different — the player maps a clock to an index, the
 * editor reschedules a timer — because they are solving different problems.
 * What they can no longer do is disagree about the ANSWER.
 *
 * Every caller keeps an inline fallback, as the other libs here do, so a
 * surface that somehow loads without this file behaves exactly as it did.
 */
(function () {
  'use strict';

  /* 8, not 4: subdividing a document doubles every stored hold (see flip.js's
   * carveForInsert), so a page the artist holds x4 stores as 8. The ceiling is
   * on the STORED unit, not on what anyone chooses in the editor -- the badge
   * still cycles 1..4. skribl/validation.py carries the same number and
   * verify_sharedrules.py fails if they part company. */
  var MAX_HOLD = 8;

  /* Read defensively: a payload written before per-page holds has no `hold`
   * field at all, so every page must read as 1 and play bit-for-bit as it
   * always did. NaN, 0, negatives and junk all land on 1 for the same reason. */
  function holdOf(frame) {
    var h = Math.round(Number(frame && frame.hold));
    return (isFinite(h) && h >= 1) ? Math.min(h, MAX_HOLD) : 1;
  }

  /* Read defensively for the same reason holdOf() does: a payload written
   * before per-page draw has no `draw` field, so every page must read as false
   * and play bit-for-bit as it always did. Only a literal true counts — a
   * truthy string from a hand-edited payload is not an opt-in. */
  function drawOf(frame) {
    return !!(frame && frame.draw === true);
  }

  /* How long this page's own strokes took to make, from the points' recorded
   * `t`. Floored at DRAW_MIN so a page holding one dot is not zero-length and
   * therefore skipped entirely; capped at DRAW_MAX so one very long page cannot
   * make a loop unwatchable. A page with no strokes has no span and falls back
   * to DRAW_MIN rather than 0, for the same skip reason. */
  var DRAW_MIN = 320, DRAW_MAX = 8000;
  /* A pause plays as a beat (owner, DECISIONS.md): each gap between a drawing
   * page's points counts up to GAP_MAX, the Pad's "Trim" cap. A page with no
   * usable `t` draws in point order, 16 ms a point. */
  var GAP_MAX = 250;
  function playTimes(p) {
    for (var t = [0], a = 0, i = 1, g; i < p.length; i++) t.push(a += (g = p[i].t - p[i - 1].t) > 0 ? Math.min(g, GAP_MAX) : 0);
    if (!a) for (i = 1; i < p.length; i++) t[i] = i * 16;
    return untie(t, p);
  }

  /* POINTS THAT ARRIVED TOGETHER PLAY ONE AFTER ANOTHER (owner's iPhone,
   * after v323: "Why is it jumpy when drawing? ... It does it at 1x too").
   * A pointermove hands over every sample since the last one, a frame's worth
   * or more, and the editors stamp the whole bundle with one time; so a replay
   * put the bundle down at once, held still, and jumped, and the slower the
   * speed the longer the hold. Here a bundle of equal times is spread evenly
   * over the moment before it (at most 34 ms, so a pause still reads as
   * a pause), its last point kept where it was. Played times only: the
   * drawing is not changed, its length is not changed (the last point of
   * each bundle stays put), and every drawing ever made plays smoothly.
   * One rule for every replay: the Pad's (app.js), the posted player's
   * (inlineplayer.js) and a Flip page that draws itself (playTimes above). */
  /* untie(times, points) on a list of times, or untie(timeline) on a
   * replay's timeline, whose points carry their own playT. */
  function untie(t, p) {
    var o = !p, n = t.length, j = 0, k, m, s, q, T = function (i) { return o ? t[i].playT : t[i]; };
    for (p = p || t; j < n; j = k + 1) {
      for (k = j; k + 1 < n && T(k + 1) === T(j) && !p[k + 1].start;) k++;
      m = k - j + 1;
      s = j && m > 1 ? Math.min(T(j) - T(j - 1), 34) : 0;
      for (q = 0; s > 0 && q < m; q++) o ? t[j + q].playT = T(k) - s + s * (q + 1) / m : t[j + q] = T(k) - s + s * (q + 1) / m;
    }
    return t;
  }
  /* A DRAWING THAT FOLLOWS ITS MUSIC (the owner's "Music yes to your picks",
   * Dec 22; FUTURE.md 6bf). Where each of its lines goes was worked out in the
   * Pad (lib/musicfit.js) and is said in the song's own settings, `follow`:
   *   at  each line's start and end, in ms from the replay's start, in order
   *   ms  when its music has gone round, which is when the replay ends
   * lay(timeline, follow) lays a replay's points down by it: every point of a
   * line between that line's two ends in the proportion it was drawn, and
   * what is between two lines (a recolour's moment, lib/recolorplay.js)
   * between them. ONLY THE CLOCK MOVES, as at another speed: the points keep
   * the times they were drawn at, and everything that reads the timeline (the
   * bar, the scrub, the water, a file) follows by itself. After its last line
   * the picture rests until `ms`: an entry that paints nothing (`rest`). The
   * list says it was laid (`follows`), for whoever tells a viewer so.
   * One that does not name every line is not this drawing's, and it plays as
   * drawn. skribl/validation.py _follow_times is its other copy, for the line
   * under a post, held to this one by verify_follow.
   * A SHORT DRAWING UNDER A WHOLE SONG DRAWS ITSELF AGAIN (its mock's third
   * pick, the owner's "All yes", Dec 22): `at` names every line as many times
   * over as it is drawn, and the list says the drawing that many times. Before
   * each time after the first is an entry that paints nothing and asks for the
   * bare paper (`fresh`), and `turns` says where: { i, t }, its place in the
   * list and its ms. Everything that reads the list plays it by itself; what
   * paints it clears the ink there. A moment before, the finished drawing
   * fades (ink(), how much of it shows at `ms`); and a painter that starts
   * from the bare paper need go no further back than turnAt(), the last of
   * them before entry `i`, the first it will not draw. Ninety-nine times at the most, and no longer
   * a list than a phone can hold; past that it plays as drawn.
   * A WHOLE SONG THE DRAWING DOES NOT FOLLOW (Dec 22): `ms` and no `at`. It is
   * drawn as it was drawn, then the picture rests while the song plays on to
   * its end. Either way the replay is as long as its song (`thru`). */
  var MAX_TURNS = 99, MAX_LAID = 200000;
  function lay(tl, f) {
    var at = f && f.at, ms = f && +f.ms, n = tl ? tl.length : 0, m = at ? at.length / 2 : 0, L = [], N, T, one, i, k, b, q, r, z = 0;
    for (i = 0; i < n; i++) if (!tl[i].rc && (!i || tl[i].start)) L.push(i);
    N = L.length;
    if (!n || !(ms > 0) || (at && (!m || m % N || m / N > MAX_TURNS || (m > N && m / N * n > MAX_LAID)))) return tl;
    q = tl[n - 1];
    function rest() {
      if (ms > q.playT) { tl.push({ x: q.x, y: q.y, color: q.color, size: q.size, pen: q.pen, i: q.i, playT: ms, rest: true }); tl.thru = true; }
      return tl;
    }
    if (!at) return rest();
    T = tl.map(function (p) { return p.playT; });
    one = tl.slice();
    // Entries `i` to `e` of this time through (it starts at `z`), in the proportion they were between points a and b: from y to y1.
    function run(i, e, a, b, y, y1) {
      for (; i <= e; i++) tl[z + i].playT = y + (T[b] > T[a] ? (y1 - y) * (T[i] - T[a]) / (T[b] - T[a]) : 0);
    }
    for (r = 0; r < m; r += N) {
      if (r) {
        (tl.turns = tl.turns || []).push({ i: tl.length, t: at[2 * r] });
        tl.push({ x: q.x, y: q.y, color: q.color, size: q.size, i: q.i, playT: at[2 * r], rest: true, fresh: true });
        z = tl.length;
        one.forEach(function (p, j) {
          var o = {}, w;
          for (w in p) o[w] = p[w];
          if (!j) o.start = true;
          if (p.rc) o.rcPos = z + j;
          tl.push(o);
        });
      }
      for (k = 0; k < N; k++) {
        for (b = (k + 1 < N ? L[k + 1] : n) - 1; one[b].rc;) b--;
        run(L[k], b, L[k], b, at[2 * (r + k)], at[2 * (r + k) + 1]);
        if (k + 1 < N) run(b + 1, L[k + 1] - 1, b, L[k + 1], at[2 * (r + k) + 1], at[2 * (r + k) + 2]);
      }
      for (i = b + 1; i < n; i++) tl[z + i].playT = at[2 * (r + N) - 1] + T[i] - T[b];   // a moment after the last line
    }
    q = tl[tl.length - 1];
    tl.follows = tl.thru = true;
    return rest();
  }
  var AWAY = 400;   // ms
  function ink(tl, ms) {
    var a = 1;
    (tl.turns || []).forEach(function (q) { if (q.t > ms && q.t - ms < AWAY) a = (q.t - ms) / AWAY; });
    return a;
  }
  function turnAt(tl, i) {
    var a = 0;
    (tl.turns || []).forEach(function (q) { if (q.i < i) a = q.i; });
    return a;
  }
  /* WHERE A WHOLE SONG BEGINS IN ITS FILE, in seconds; 0 for any other
   * (lib/postedaudio.js, A WHOLE SONG). One Skribl kept small has a mark laid
   * before it: two thousandths of a second of tone in the quiet, four tenths
   * before its first moment. What this browser's decoder put ahead of the file
   * moved both alike, so the mark says where the song is. It is asked for by
   * its shape: the file's first moments have to be that mark and next to
   * nothing else, which no song is. */
  function songAt(b) {
    var x = b.getChannelData(0), r = b.sampleRate, k = 0, all = 0, s = 0, e = 0, i, w;
    if (b.duration < 20) return 0;
    for (i = 1; i < r / 4; i++) if (Math.abs(x[i]) > Math.abs(x[k])) k = i;
    for (i = 0; i < k + r / 4; i++) {
      all += x[i] * x[i];
      w = (i - k) / r * 1000;
      if (Math.abs(w) < 1) s += x[i] * (w = Math.pow(Math.cos(Math.PI / 2 * w), 2) * Math.cos(6 * Math.PI * w)), e += w * w;
    }
    return s * s > e * all / 2 ? k / r + 0.4 : 0;
  }
  function spanMs(frame) {
    var p = frame && frame.strokes;
    if (!p || p.length < 2) return DRAW_MIN;
    return Math.max(DRAW_MIN, Math.min(DRAW_MAX, playTimes(p)[p.length - 1]));
  }

  /* THE ONE ANSWER. How many milliseconds page `frame` occupies. Takes the
   * FRAME, not a hold, for the reason slotMs() does: a caller cannot read the
   * wrong page's field. A drawing page ignores fps entirely — that is the
   * point of it. */
  function pageMs(frame, fps) {
    if (drawOf(frame)) return spanMs(frame);
    return (1000 / fpsOf(fps)) * holdOf(frame);
  }

  /* Per-page milliseconds, in page order. The ms counterpart of table(). */
  function msTable(frames, fps) {
    var out = [], i, n = frames && frames.length ? frames.length : 0;
    for (i = 0; i < n; i++) out.push(pageMs(frames[i], fps));
    return out;
  }

  /* THE OTHER ONE ANSWER: how much of a drawing page is on screen at progress
   * `prog`. pageMs() owns how long a page lasts; this owns what that duration
   * has revealed, and it is here for the same reason — four surfaces were each
   * computing it, and they disagreed at the boundaries.
   *
   * Progress 0 reveals NOTHING. That is the case the copies got wrong: the
   * inline player read progress 0 as "not a drawing page" and painted the
   * finished picture, so a page that reveals in the editor and in /s/ arrived
   * on the feed already drawn, then redrew. The three classes are exactly:
   *   prog <= 0   -> 0 points        (the page has not started)
   *   0 < prog < 1 -> a prefix       (the points whose t has come due)
   *   prog >= 1   -> every point     (the page is complete)
   * A non-finite prog is a clock that has not produced a reading yet, which is
   * the start of the page, so it lands on 0 with every other non-positive. */
  function dueCount(frame, prog) {
    var p = frame && frame.strokes, q = Number(prog), n = 0;
    if (!p || !p.length || !(q > 0)) return 0;
    if (q >= 1) return p.length;
    var t = playTimes(p), due = q * t[p.length - 1];
    while (n < p.length && t[n] <= due) n++;
    return n;
  }

  /* A LOOPED STRETCH (owner: Blooby's card -- "keep it looping forever so he
   * just keeps waving ... and it doesn't start over"). A document may carry
   * one `loop`: pages from..to (0-based, inclusive) play on repeat, then the
   * document carries on. Exactly one of:
   *   times    -- the stretch plays this many times in all (2..MAX_LOOP_TIMES)
   *   ms       -- it repeats for about this long: whole passes, the nearest
   *               count to ms, never fewer than one (LOOP_MS_MIN..LOOP_MS_MAX)
   *   forever  -- it never ends: the pages before it play once, then the
   *               stretch repeats for as long as the Flip is on screen, and
   *               any page after it never plays.
   * Read defensively, as hold and draw are: a payload without `loop`, or with
   * one that does not parse, plays exactly as it always did. The bounds are a
   * shared rule with skribl/validation.py (verify_sharedrules). */
  var MAX_LOOP_TIMES = 8, LOOP_MS_MIN = 500, LOOP_MS_MAX = 30000;
  var LOOP_KINDS = { times: [2, MAX_LOOP_TIMES], ms: [LOOP_MS_MIN, LOOP_MS_MAX], forever: 0 };
  function isInt(v) { return typeof v === 'number' && v === Math.floor(v); }
  function loopOf(raw, n) {
    if (!raw || typeof raw !== 'object' || !(n > 0)) return null;
    var from = raw.from, to = raw.to, kind = null, k, v, b;
    if (!isInt(from) || !isInt(to) || from < 0 || to < from || to >= n) return null;
    // The server's shape exactly: no key it would refuse, and one kind only.
    // A loop it would not have posted is not one to honour from a draft either.
    for (k in raw) {
      if (!Object.prototype.hasOwnProperty.call(raw, k) || k === 'from' || k === 'to') continue;
      if (kind || !Object.prototype.hasOwnProperty.call(LOOP_KINDS, k)) return null;
      kind = k;
    }
    if (!kind) return null;
    v = raw[kind]; b = LOOP_KINDS[kind];
    if (b ? !(isInt(v) && v >= b[0] && v <= b[1]) : v !== true) return null;
    var out = { from: from, to: to }; out[kind] = v;
    return out;
  }

  /* THE PAGE UNDERNEATH (owner, on Blooby's card: the card drawn once on page
   * 1 and kept under the waving pages, "rasterized" as it plays rather than
   * copied onto every page). A document may carry one `under`: page `page`
   * is painted, COMPLETE, beneath every page `from`..`to` (0-based,
   * inclusive). The page itself still plays where it stands, so a card can
   * draw itself on page 1 and then stay under pages 2-8. Only the stored
   * shape is decided here -- each surface paints it once into an offscreen
   * image and puts that image beneath the page's ink, so the page's own
   * eraser reveals the card instead of cutting it, as in the editor.
   * The shape is validation.py's exactly (verify_sharedrules), so an `under`
   * either posts and shows everywhere or does neither. */
  function underOf(raw, n) {
    if (!raw || typeof raw !== 'object' || !(n > 0)) return null;
    for (var k in raw) {
      if (Object.prototype.hasOwnProperty.call(raw, k) && k !== 'page' && k !== 'from' && k !== 'to') return null;
    }
    var p = raw.page, a = raw.from, b = raw.to;
    if (!isInt(p) || !isInt(a) || !isInt(b) || p < 0 || p >= n || a < 0 || b < a || b >= n) return null;
    if (p >= a && p <= b) return null;    // a page cannot sit under itself
    return { page: p, from: a, to: b };
  }

  /* THE POSTER PAGE: what a Flip shows before it plays. The first page with
   * ink among the pages something sits under (Blooby's card is page 1, empty
   * of him, and the first page over it is the picture), else the first page
   * with ink, else page 0. Flip draws its share card from it and the /s/
   * player rests on it, so the link and every card show the same page. */
  function posterOf(frames, raw) {
    var u = underOf(raw, frames.length), ink = function (f) { return f && f.strokes && f.strokes.length; };
    var k = u ? frames.slice(u.from, u.to + 1).findIndex(ink) : -1;
    if (k >= 0) return u.from + k;
    k = frames.findIndex(ink);
    return k < 0 ? 0 : k;
  }

  /* THE PLAY ORDER. Every surface that plays a Flip asks this, not the page
   * list, so a loop cannot mean one thing in the editor and another in a
   * player -- the reason this module exists. `slots` is the order pages play
   * in for one finite pass (the pages before the loop, the stretch repeated,
   * the pages after); a forever loop's pass is the pages before plus the
   * stretch ONCE, and its clock wraps inside the stretch, never to page 1.
   * Without a loop, slots are 0..n-1 and every answer is the old one. */
  function plan(frames, fps, rawLoop) {
    var ms = msTable(frames, fps), n = ms.length, lp = loopOf(rawLoop, n);
    var slots = [], i, r;
    if (!lp) { for (i = 0; i < n; i++) slots.push(i); }
    else {
      var stretch = 0;
      for (i = lp.from; i <= lp.to; i++) stretch += ms[i];
      var reps = lp.forever ? 1 : lp.times ? lp.times
               : Math.max(1, Math.round(lp.ms / Math.max(1, stretch)));
      for (i = 0; i < lp.from; i++) slots.push(i);
      for (r = 0; r < reps; r++) for (i = lp.from; i <= lp.to; i++) slots.push(i);
      if (!lp.forever) for (i = lp.to + 1; i < n; i++) slots.push(i);
    }
    var starts = [], acc = 0;
    for (i = 0; i < slots.length; i++) { starts.push(acc); acc += ms[slots[i]]; }
    var introMs = 0;
    if (lp) for (i = 0; i < lp.from; i++) introMs += ms[i];
    return { ms: ms, loop: lp, slots: slots, starts: starts, cycle: Math.max(1, acc),
             forever: !!(lp && lp.forever), introMs: introMs,
             stretchMs: Math.max(1, acc - introMs) };
  }

  /* Elapsed time since play began -> time within the plan. A finite plan
   * cycles whole, as every Flip always has; a forever plan never goes back
   * before its loop. */
  function wrapMs(p, elapsedMs) {
    var e = Number(elapsedMs);
    if (!(e >= 0)) e = 0;
    if (p.forever && e >= p.introMs) return p.introMs + ((e - p.introMs) % p.stretchMs);
    return e % p.cycle;
  }

  /* Which slot is on screen at plan time `t`, and the page it shows. */
  function slotAt(p, t) {
    var lo = 0, hi = p.slots.length - 1;
    while (lo < hi) { var mid = (lo + hi + 1) >> 1; if (p.starts[mid] <= t) lo = mid; else hi = mid - 1; }
    return lo;
  }

  /* WHICH PAGE TO PAINT, AND HOW MUCH OF IT — the composition, not a third
   * helper beside the other two.
   *
   * pageMs() and dueCount() were each correct and still could not, together,
   * ever show a drawing page finished. A slot owns its page over the
   * HALF-OPEN interval [start, end): at end the next slot is current. So a
   * drawing page's progress climbs toward 1 and the clock takes the page away
   * before it arrives, and dueCount() releases the last point only at 1. On a
   * 1,150ms page of 26 points the 26th was never due while that page was up —
   * its final mark simply never appeared, and if that mark began a stroke, the
   * whole stroke was missing. An inclusive stroke timeline does not fit a
   * half-open display interval; something has to give, and it must not be the
   * millisecond semantics of dueCount().
   *
   * So the last thing RENDERED gives instead. When the clock has moved off a
   * drawing page that has not yet been shown whole, this returns that page at
   * progress 1 for one more display frame, and only then yields. The caller
   * passes back what it last painted, which is what makes this terminate: once
   * that carries progress 1, the next call moves on. One frame late at a page
   * turn, which is the same tolerance the exporter already accepts, and it is
   * the only way the invariant can read the same on every surface:
   *
   *   a drawing page begins empty, reveals monotonically, reaches its complete
   *   recorded state, and only then yields to the next page.
   *
   * NOT FOR SEEKING. A scrub asks for a page and must get that page; the guard
   * belongs to playback, where the pages go by on their own. (Outside review of
   * v286, P1-M-03.)
   *
   * Over a PLAN, keyed by SLOT rather than page, since a one-page loop shows
   * the same page in consecutive slots. Takes ELAPSED time since play began
   * and wraps it itself. An empty document has no slots and reads as page 0. */
  function displayAt(p, frames, elapsedMs, last) {
    var t = wrapMs(p, elapsedMs), s = slotAt(p, t), i = p.slots[s] | 0;
    if (last && last.slot !== s && last.slot >= 0 && last.progress < 1
        && drawOf(frames && frames[last.index])) {
      return { slot: last.slot, index: last.index, progress: 1 };
    }
    var prog = 0;
    if (drawOf(frames && frames[i])) {
      var into = t - p.starts[s], span = p.ms[i] || 1;
      prog = into > 0 ? Math.max(0, Math.min(1, into / span)) : 0;
    }
    return { slot: s, index: i, progress: prog };
  }

  function fpsOf(fps) {
    var f = Number(fps);
    return (isFinite(f) && f > 0) ? f : 12;
  }

  /* WHILE A SONG PLAYS, THE PLAYER'S CLOCK KEEPS TO THE SONG, AS HEARD (the
   * owner's yes, after Match the beat). The editor's Flip already waits on it
   * with Beat as the speed (flip.js runPlayTimer); the link page and a post's
   * box counted the wall's time alone, so an audio stall (a busy phone, a
   * Bluetooth hiccup) left the song behind the pages for good: 0.3s held,
   * measured, and every round after it came 0.34s early on the link page and
   * 0.31s early in the feed. The song's time is the audio context's, from
   * where its source began, less the time the sound takes to reach the ear.
   *
   * THE DRAWING GOES AT THE WALL'S PACE AND WAITS FOR THE SONG. A browser
   * moves the audio clock a callback at a time, 9 to 20ms a frame here and
   * more on a phone, so a drawing that read its time off it stepped where it
   * should glide. So the drawing keeps the wall's pace, and the song decides
   * when it waits: from its start until the song is heard (the speaker's
   * delay), and whenever the song falls more than 50ms behind it (a stall),
   * until the song comes past it again. It never steps back. 50ms is past the
   * audio clock's own steps (40ms at most, a phone's Bluetooth), so a song
   * that is playing is never waited for. A context that has not run yet (an
   * unlock still on its way) is not the clock; once it runs, the drawing
   * waits for the song to catch up.
   *
   * AND IT EASES ONTO THE SONG. The two clocks drift (2ms a second here), and
   * a hiccup under 50ms is not waited for, so the drawing would slide off the
   * beat until the next stall. It eases instead: by a tenth of how far it is
   * from the song each frame, never more than a tenth of the frame, so it
   * goes at most a tenth faster or slower while it does. How far is the
   * least it has been lately (`lead`, let rise 1ms a frame): the audio
   * clock's own steps only ever add to it.
   *
   * IT WAITS A SECOND AT MOST. A song gone longer than that (a call, the lock
   * screen: its context stops, and nothing here starts it again) is not waited
   * for: the drawing carries on at the wall's pace, a second behind where it
   * would have been, and when the song comes back the drawing goes on from
   * where it is at the song's pace, waiting for the next stall again. Waiting
   * without end froze a phone's drawing until someone tapped.
   *
   *   c = songClock(); c.began(ctx, ms, rate)  a source began on ctx where the
   *     drawing's time is ms, the drawing moving `rate` ms per ms of the song;
   *   c.ended(); c.at(wallMs)  the time to show (the wall's when no song is the
   *     clock): the caller's own time, which goes on from the last one shown. */
  function songClock() {
    var a = null, last = 0, free = 0;
    return {
      began: function (c, ms, rate, t) { a = c ? { c: c, t: t || c.currentTime, ms: ms, rate: rate, wait: true, lead: 0 } : null; last = free = ms; },
      ended: function () { a = null; },
      when: function (ms) { return a ? a.t + (ms - a.ms) / 1000 / a.rate : 0; },   // the context's time as the song reaches `ms`
      at: function (wall) {
        free += wall - last;   // where the drawing would be had it not waited
        if (a && a.c.state === 'running') a.on = true;
        if (!a || !a.on) return (last = free = wall);
        var heard = a.c.currentTime - a.t - (a.c.baseLatency || 0) - (a.c.outputLatency || 0),
            s = a.ms + Math.max(0, heard) * 1000 * a.rate, k = a.rate;
        if (a.gone != null) {                          // gone: the wall's pace, until it moves
          if (s > a.gone) { a.ms += wall - s; a.gone = null; }
          return (last = free = wall);
        }
        if (a.wait) {
          if (s > last) { a.wait = false; a.lead = 0; return (last = free = s); }   // heard: on from here
          if (free - last > 1000 * k) { a.gone = s; return (last = free = free - 1000 * k); }
          return last;
        }
        var g = wall - s, d = wall - last;
        if (g > 50 * k) { a.wait = true; return last; }              // the song fell behind
        a.lead = Math.min(g, a.lead + k);
        return (last = free = wall - Math.max(-d, Math.min(d, a.lead)) / 10);
      }
    };
  }

  var api = {
    MAX_HOLD: MAX_HOLD,
    holdOf: holdOf,
    DRAW_MIN: DRAW_MIN,
    DRAW_MAX: DRAW_MAX,
    drawOf: drawOf,
    spanMs: spanMs,
    pageMs: pageMs,
    msTable: msTable,
    dueCount: dueCount,
    MAX_LOOP_TIMES: MAX_LOOP_TIMES,
    loopOf: loopOf,
    underOf: underOf,
    posterOf: posterOf,
    plan: plan,
    wrapMs: wrapMs,
    displayAt: displayAt,
    untie: untie,
    lay: lay,
    ink: ink,
    turnAt: turnAt,
    MAX_TURNS: MAX_TURNS,
    MAX_LAID: MAX_LAID,
    songAt: songAt,
    songClock: songClock
  };

  if (typeof window !== 'undefined') window.SkriblHold = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
