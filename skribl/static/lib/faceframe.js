/* A face from a drawing you already have, placed in the circle and made a face of its own.
 *
 * After v330; the owner's "all yes" on mock A, Nov 11: "Use one you made:
 * pick a skribl, then place it in the circle", and "your face is its own
 * copy, so deleting or changing the original never empties your circle".
 *
 * docs/INTEGRATION.md, "A face from a drawing you already have". A host with
 * a drawing (one of the person's skribls, fetched as any player fetches it,
 * or a .skribl file they saved) and a square the person placed on it gets a
 * NEW drawing back: square, the placed square filling it, every point moved
 * and sized to fit, its timing untouched. Posted the way a face drawn in the
 * Pad's face mode is (the same payload, with its own share card), it IS such
 * a face, so the face player, the bar's still You and a Gallery card's circle
 * need nothing new. The drawing it came from is never touched.
 *
 *   start(w, h)               the square a face starts on: the drawing's middle
 *                             square, the one a face shows today.
 *   fit(payload)              the square whose circle holds ALL of the drawing's
 *                             ink, each point's own size included, with a little
 *                             room (its middle square when it has none): where a
 *                             face from the Pad's face mode starts in the circle
 *                             (after v330, the owner: "there should be a way to
 *                             adjust the size so it fits in the circle")
 *   range(w, h)               the sides a person may choose: from a quarter of
 *                             the short side (four times in) to the drawing's
 *                             diagonal (the whole drawing inside the circle,
 *                             with paper around it).
 *   clamp(sq, w, h)           that square, its side kept to the range and its
 *                             middle on the drawing.
 *   check(payload)            null, or why it cannot be a face yet: 'flip' (a
 *                             flip book), 'photo' (a picture under it), 'empty'
 *                             (nothing drawn), 'unreadable'. Said at once, so a
 *                             picture the drawing began on (its base) counts
 *                             until inspect() has looked at it.
 *   inspect(payload)          a Promise of check()'s answer once any base has
 *                             been looked at: a see-through one is the blank a
 *                             take began on, which every drawing made in the
 *                             Pad carries, and no picture at all. Ask it, not
 *                             check(), before placing a drawing.
 *   place(payload, sq, side)  the new drawing, `side` CSS px square.
 *   card(payload, box)        a Promise of its share card (a data URL), painted
 *                             by the in-post player's own engine in `box` (a
 *                             skribl_inline_draft box the host puts aside) and
 *                             composed by lib/postedcard.js, as an editor's is.
 *
 * WHAT TRAVELS. Points move and their sizes scale, so a line keeps its weight
 * against the drawing; time, colour, `start`, `erase`, the strokeGroups and the
 * recolours (which name points by their index) are kept, and so is the
 * background colour, which fills wherever the square reaches past the drawing.
 * Music stays behind: a face makes no sound (the face player). A photo, or a
 * picture the drawing began on, is not moved yet: check() says 'photo', and
 * the host says so kindly.
 *
 * THE BLANK A TAKE BEGAN ON IS NO PICTURE (after v330: "Use one you made"
 * refused every drawing made in the Pad). Until Jan 1 the Pad kept the canvas
 * as it was when a drawing's first take began, its `baseSnapshot`, under the
 * take, whether or not there was anything on it, and on a fresh Pad there is
 * nothing: a see-through picture, and nothing a face would lose. It is kept
 * now only with something on it (app.js beginRecording), and every drawing from
 * before then still has one. inspect() looks at each base by the Pad's own rule (forgetBlankBase,
 * editor_draft.js): any pixel painted, and it is a picture. A base it cannot
 * read is a picture too, so nothing is ever left out unseen; and place() takes
 * a base only once inspect() has seen it blank, and leaves it out.
 */
(function (global) {
  'use strict';

  var IN = 4;   // the closest a face comes: a quarter of the short side

  function num(n) { return typeof n === 'number' && isFinite(n); }

  function sizeOf(payload) {
    var c = payload && payload.canvasSize;
    var w = c ? +c.cssWidth : NaN, h = c ? +c.cssHeight : NaN;
    return (w > 0 && h > 0 && w <= 8192 && h <= 8192) ? { w: w, h: h } : null;
  }

  /* The drawing's one frame, a legacy payload's top-level drawing as one. */
  function frameOf(payload) {
    if (!payload || typeof payload !== 'object') return null;
    if (Array.isArray(payload.frames)) return payload.frames.length === 1 ? payload.frames[0] : null;
    if (Array.isArray(payload.strokes)) {
      return { strokes: payload.strokes, strokeGroups: payload.strokeGroups, background: payload.background,
               photo: payload.photo, baseSnapshot: payload.baseSnapshot, recolors: payload.recolors };
    }
    return null;
  }

  function start(w, h) {
    var s = Math.min(w, h);
    return { x: (w - s) / 2, y: (h - s) / 2, side: s };
  }

  /* A little room around the ink inside the circle, as a share of it. */
  var ROOM = 1.04;

  function fit(payload) {
    var s = sizeOf(payload), f = frameOf(payload);
    if (!s || !f) return null;
    var x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    (Array.isArray(f.strokes) ? f.strokes : []).forEach(function (p) {
      if (!p || p.erase || !num(p.x) || !num(p.y)) return;
      var r = num(p.size) && p.size > 0 ? p.size / 2 : 0;
      x0 = Math.min(x0, p.x - r); y0 = Math.min(y0, p.y - r);
      x1 = Math.max(x1, p.x + r); y1 = Math.max(y1, p.y + r);
    });
    if (!(x1 > x0) || !(y1 > y0)) return start(s.w, s.h);
    var side = Math.sqrt((x1 - x0) * (x1 - x0) + (y1 - y0) * (y1 - y0)) * ROOM;
    return clamp({ x: (x0 + x1) / 2 - side / 2, y: (y0 + y1) / 2 - side / 2, side: side }, s.w, s.h);
  }

  function range(w, h) {
    return { min: Math.min(w, h) / IN, max: Math.sqrt(w * w + h * h) };
  }

  function clamp(sq, w, h) {
    var r = range(w, h);
    var was = num(sq && sq.side) && sq.side > 0 ? sq.side : Math.min(w, h);
    var cx = (num(sq && sq.x) ? sq.x : 0) + was / 2, cy = (num(sq && sq.y) ? sq.y : 0) + was / 2;
    var side = Math.max(r.min, Math.min(r.max, was));
    cx = Math.max(0, Math.min(w, cx));
    cy = Math.max(0, Math.min(h, cy));
    return { x: cx - side / 2, y: cy - side / 2, side: side };
  }

  /* The pictures a drawing began on: its frame's base, and a legacy
     payload's own. */
  function basesOf(payload, f) {
    var out = [];
    [f && f.baseSnapshot, payload && payload.baseSnapshot].forEach(function (s) {
      if (s && out.indexOf(s) < 0) out.push(s);
    });
    return out;
  }

  /* The bases inspect() has seen blank, by the drawing they belong to: the
     very bases, so a drawing given another one is looked at again. */
  var SEEN = typeof WeakMap === 'function' ? new WeakMap() : null;

  function reason(payload, basesBlank) {
    if (!payload || typeof payload !== 'object') return 'unreadable';
    if (payload.playbackMode === 'flip' || (Array.isArray(payload.frames) && payload.frames.length > 1)) return 'flip';
    var f = frameOf(payload);
    if (!f || !sizeOf(payload) || !Array.isArray(f.strokes)) return 'unreadable';
    if (f.photo && f.photo.data) return 'photo';
    var bases = basesOf(payload, f);
    if (bases.length && !(basesBlank === true || (SEEN && SEEN.get(payload) === bases.join('\n')))) return 'photo';
    if (!f.strokes.length) return 'empty';
    return null;
  }

  function check(payload) { return reason(payload, false); }

  /* One base, looked at: true when no pixel of it is painted. */
  function blank(src) {
    return new Promise(function (resolve) {
      var doc = global.document;
      if (typeof src !== 'string' || !doc || typeof global.Image !== 'function') { resolve(false); return; }
      var img = new global.Image();
      img.onload = function () {
        try {
          var c = doc.createElement('canvas');
          c.width = Math.max(1, img.naturalWidth || img.width);
          c.height = Math.max(1, img.naturalHeight || img.height);
          var x = c.getContext('2d');
          x.drawImage(img, 0, 0);
          var d = x.getImageData(0, 0, c.width, c.height).data;
          for (var i = 3; i < d.length; i += 4) if (d[i]) { resolve(false); return; }
          resolve(true);
        } catch (e) { resolve(false); }   // unreadable: a picture, kept
      };
      img.onerror = function () { resolve(false); };
      img.src = src;
    });
  }

  function inspect(payload) {
    var said = reason(payload, true);
    if (said) return Promise.resolve(said);
    var bases = basesOf(payload, frameOf(payload));
    if (!bases.length) return Promise.resolve(null);
    return Promise.all(bases.map(blank)).then(function (all) {
      for (var i = 0; i < all.length; i++) if (!all[i]) return 'photo';
      if (SEEN) SEEN.set(payload, bases.join('\n'));
      return reason(payload, false);
    });
  }

  /* One point, moved and sized; written by lib/pointwrite.js's rule when the
     page has it, so a face's points are spelled as every other drawing's. */
  function moved(p, x0, y0, k) {
    var q = {}, key;
    for (key in p) if (Object.prototype.hasOwnProperty.call(p, key)) q[key] = p[key];
    if (num(p.x)) q.x = (p.x - x0) * k;
    if (num(p.y)) q.y = (p.y - y0) * k;
    if (num(p.size)) q.size = p.size * k;
    var W = global.SkriblPointWrite;
    if (W && W.point) return W.point(q);
    if (num(q.x)) q.x = Math.round(q.x * 100) / 100;
    if (num(q.y)) q.y = Math.round(q.y * 100) / 100;
    if (num(q.size)) q.size = Math.round(q.size * 100) / 100;
    return q;
  }

  function place(payload, sq, side) {
    var why = check(payload);
    if (why) throw new Error(why);
    var f = frameOf(payload);
    var out = Math.round(side) || 707;
    var k = out / sq.side, x0 = sq.x, y0 = sq.y;
    var frame = {
      strokes: f.strokes.map(function (p) { return moved(p, x0, y0, k); }),
      strokeGroups: Array.isArray(f.strokeGroups) ? f.strokeGroups.slice() : [],
      baseSnapshot: null,
      // Its colour, and its paper when it is on one (the papers, A).
      background: (function (b) {
        var o = { color: (b && b.color) || null };
        if (b && typeof b.grain === 'string' && b.grain) o.grain = b.grain;
        return o;
      })(f.background),
      photo: null,
      music: null
    };
    if (Array.isArray(f.recolors) && f.recolors.length) frame.recolors = f.recolors.slice();
    var made = {
      version: 2, schemaVersion: 2, playbackMode: 'replay', playSpeed: 'auto', fps: null,
      frames: [frame],
      canvasSize: { cssWidth: out, cssHeight: out, dpr: 1 }
    };
    if (typeof payload.pauseMode === 'string') made.pauseMode = payload.pauseMode;
    return made;
  }

  /* WHAT A LINE DRAWN OVER A FACE TAKES THE PLACE OF (a face that blinks:
     lib/faceblink.js): their eyes, drawn closed right over the open ones, and
     what was under them goes. `lines` are the new ones, each { p: [{ x, y, w }] };
     the answer is which of the drawing's own lines are not there while they are:
     every one a new line touches that is no bigger than the eye it could be, and
     whatever lies in those, or most of it (a pupil at the edge of its eye). A line
     that touches nothing takes nothing's place. */
  function split(st) {
    var out = [];
    (st || []).forEach(function (p, i) { if (p.start || !i) out.push([]); out[out.length - 1].push(p); });
    return out;
  }
  function boxOf(l, w) {
    var b = [Infinity, Infinity, -Infinity, -Infinity];
    l.forEach(function (p) {
      var r = (p[w] || 0) / 2;
      b[0] = Math.min(b[0], p.x - r); b[1] = Math.min(b[1], p.y - r);
      b[2] = Math.max(b[2], p.x + r); b[3] = Math.max(b[3], p.y + r);
    });
    return b;
  }
  function under(payload, lines) {
    var f = frameOf(payload), old = split(f && f.strokes), at = old.map(function (l) { return boxOf(l, 'size'); }), gone = {};
    (lines || []).forEach(function (n) {
      var N = boxOf(n.p, 'w'), w = Math.max(N[2] - N[0], N[3] - N[1]), U = null;
      if (w < 17) return;
      old.forEach(function (l, i) {
        var B = at[i], near = Infinity, a, b;
        if (l[0].erase || B[2] - B[0] > 1.9 * w || B[3] - B[1] > 1.9 * w || B[2] < N[0] || B[0] > N[2] || B[3] < N[1] - 0.6 * w || B[1] > N[3] + 0.3 * w) return;
        for (a = 0; a < l.length; a++) for (b = 0; b < n.p.length; b += 2) {
          near = Math.min(near, Math.hypot(l[a].x - n.p[b].x, l[a].y - n.p[b].y) - ((l[a].size || 0) + n.p[b].w) / 2);
        }
        if (near > 0.05 * w) return;
        gone[i] = 1;
        U = U ? [Math.min(U[0], B[0]), Math.min(U[1], B[1]), Math.max(U[2], B[2]), Math.max(U[3], B[3])] : B;
      });
      if (U) at.forEach(function (B, i) {
        var in_ = Math.max(0, Math.min(B[2], U[2]) - Math.max(B[0], U[0])) * Math.max(0, Math.min(B[3], U[3]) - Math.max(B[1], U[1]));
        if (!old[i][0].erase && in_ > 0.6 * (B[2] - B[0]) * (B[3] - B[1])) gone[i] = 1;
      });
    });
    return Object.keys(gone).map(Number).sort(function (a, b) { return a - b; });
  }

  /* THE CARD, AS AN EDITOR MAKES ONE: the drawing painted whole by the in-post
     player's engine (its own replay of these very points, so the card is the
     face it will draw), then lib/postedcard.js's composition. The box is the
     host's, put aside off the screen; it is painted at one pixel a point.
     Resolves the card's data URL; cards() below resolves the card and its
     small one, { full, small } (the speed check, Nov 29). */
  function card(payload, box, want) {
    return new Promise(function (resolve, reject) {
      var SI = global.SkriblInline, PC = global.SkriblPostedCard;
      if (!SI || !SI.attach || !PC || !PC.build || !box) { reject(new Error('unavailable')); return; }
      var player = SI.attach(box, payload, { ambient: true, dpr: 1 });
      if (!player) { reject(new Error('unavailable')); return; }
      var waited = 0;
      (function ready() {
        var s = player.state();
        if (s.failed) { reject(new Error('failed')); return; }
        if (!s.loaded) {
          if (++waited < 240) global.requestAnimationFrame(ready);
          else reject(new Error('unavailable'));
          return;
        }
        player.seek(s.totalMs);
        var canvas = box.querySelector('.skribl-inline-canvas');
        var made = canvas ? (want === 'pair' && PC.buildPair ? PC.buildPair(canvas)
                                                              : { full: PC.build(canvas), small: null }) : null;
        if (made && made.full) resolve(want === 'pair' ? made : made.full); else reject(new Error('failed'));
      })();
    });
  }

  /* The card and its small one, { full, small }: what a face carries as
     `thumbnail` and `thumbnailSmall` (lib/postedcard.js buildPair). */
  function cards(payload, box) {
    return card(payload, box, 'pair');
  }

  global.SkriblFaceFrame = { start: start, fit: fit, range: range, clamp: clamp, check: check, inspect: inspect, place: place, card: card, cards: cards, under: under };
})(typeof window !== 'undefined' ? window : this);
