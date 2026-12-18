/* THE CREDIT AT THE END (I28: the owner's "Yes to all", Dec 18, to its mock's
 * B; DECISIONS.md, "A credit at the end"). Where a host gives a credit
 * (skribl/brand.py `credit`), a GIF or a video from the Pad or Flip ends with
 * it: the finished drawing holds as it always has, then settles smaller
 * toward the top, and one line comes in under it, the host's icon and
 * "drawn on Blooby · @ana" ("drawn on Blooby" for somebody signed out), on
 * the drawing's own paper in an ink that reads there. Never on the drawing,
 * never on a PNG (a still has no end). The Export sheet's Ending, Credit or
 * None, says whether; Credit is where it starts.
 *
 * ONE PIECE OF CODE for both editors and all their files (the GIF, the MP4,
 * the WebM): each says where its own frames are and asks this for the
 * ending's, so the Pad and Flip cannot end differently.
 *
 *   SkriblCredit.from(doc)          the sheet's credit while Ending is Credit,
 *                                   else null: {label, who, icon, words}
 *   SkriblCredit.ready(c)           a Promise of c with its icon loaded (an
 *                                   icon that will not load is left out)
 *   SkriblCredit.paint(ctx, w, h, t, o)
 *                                   the ending t ms in, over the whole of a
 *                                   w x h frame: o = {credit, picture (the
 *                                   finished frame, w x h), paper (its colour,
 *                                   or null for a see-through GIF), chip (the
 *                                   drawing's paper, under the line where
 *                                   there is no paper)}
 *   SkriblCredit.steps(fps)         a GIF's ending: [{t, ms}], a frame each
 *                                   1/fps while it moves, the last held
 *   SkriblCredit.gain(t)            the music's level t ms into it, 1 to 0
 *   SkriblCredit.inks(paper)        {ink, accent} for that paper
 *   SkriblCredit.MS                 how long it is: 2500
 *
 * THE MOCK'S TIMING: the drawing settles over CHANGE ms, eased in and out; the
 * words come in over WORDS ms from WORDS_FROM; then it rests to MS. After the
 * hold before it (the Pad's 0.7 s, and Flip's last page the same), a file is
 * 2.5 s longer than with None.
 *
 * THE MUSIC FADES OUT UNDER IT (the mock's "fades out with the credit"): from
 * the ending's start to the file's end, a quarter of a cosine, so the song
 * ends gently and is never cut off (lib/mp4export.js per sample,
 * lib/videorecord.js on a gain).
 *
 * THE MOCK'S SHAPES, at its 816 x 612, and in proportion at any other size
 * (k, the smaller of the two scales): the drawing to 73% of itself, about its
 * top's middle, 22k down; the line's middle 56k above the foot; the icon 44k
 * square, its corners 11k; 12k between it and the words; the words 26k, 500,
 * the name 700 in the violet; a line wider than 92% of the frame (a long
 * @name in a small GIF) made smaller until it fits.
 *
 * THE INK: Blooby's ink and violet on a light paper (16.1:1 and 7.4:1 on the
 * cream it was mocked on), its light ink and violet on a dark one (16.9:1 and
 * 10.1:1); on any other paper whichever pair reads better, black or white
 * where neither ink reaches 4.5:1 (a middling paper), and the name in the ink
 * wherever the violet would read under 3:1. A SEE-THROUGH GIF has no
 * paper: the line sits on a small rounded piece of the drawing's own paper,
 * so it reads wherever the GIF lands and its words keep smooth edges.
 *
 * Editors only; the player does not export.
 */
(function (global) {
  'use strict';

  var CHANGE = 600, WORDS_FROM = 250, WORDS = 500, MS = 2500;
  var MOVED = WORDS_FROM + WORDS;           // everything is where it rests
  var LIGHT = { ink: '#14171d', accent: '#4c31c4' };
  var DARK = { ink: '#eef1f6', accent: '#c1b2ff' };

  function ease(u) {
    if (u <= 0) return 0;
    if (u >= 1) return 1;
    return u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;
  }

  function rgb(hex) {
    var m = /^#?([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(String(hex || '').trim());
    if (!m) return null;
    var h = m[1].length === 3 ? m[1].replace(/./g, '$&$&') : m[1];
    return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
  }
  function lum(c) {
    var v = c.map(function (x) { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2];
  }
  function ratio(a, b) {
    var x = lum(a), y = lum(b);
    return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
  }

  function inks(paper) {
    var p = rgb(paper);
    if (!p) return { ink: LIGHT.ink, accent: LIGHT.accent };
    var pair = ratio(rgb(LIGHT.ink), p) >= ratio(rgb(DARK.ink), p) ? LIGHT : DARK;
    var ink = pair.ink;
    // A MIDDLING PAPER (Skribl's own purple, a pure red) gives neither ink
    // 4.5:1; black or white, whichever reads better, always does (4.58:1 at
    // the least, on the paper where the two are equal).
    if (ratio(rgb(ink), p) < 4.5) ink = ratio([0, 0, 0], p) >= ratio([255, 255, 255], p) ? '#000000' : '#ffffff';
    return { ink: ink, accent: ratio(rgb(pair.accent), p) >= 3 ? pair.accent : ink };
  }

  function words(c) {
    return 'drawn on ' + c.label + (c.who ? ' \u00b7 ' + c.who : '');
  }

  /* The sheet's credit (_skribl_export.html), or null: none given here, or
   * Ending set to None. */
  function from(doc) {
    var row = (doc || document).getElementById('exportEnd');
    if (!row) return null;
    var on = row.querySelector('[data-end="credit"]');
    if (!on || on.getAttribute('aria-pressed') !== 'true') return null;
    var c = { label: row.getAttribute('data-credit-label') || '', who: row.getAttribute('data-credit-who') || '',
              icon: row.getAttribute('data-credit-icon') || '' };
    if (!c.label) return null;
    c.words = words(c);
    return c;
  }

  function ready(c) {
    if (!c || !c.icon) return Promise.resolve(c);
    return new Promise(function (res) {
      var im = new Image();
      im.onload = function () { c.img = im; res(c); };
      im.onerror = function () { c.img = null; res(c); };
      im.src = c.icon;
    });
  }

  function font() {
    try { return global.getComputedStyle(document.body).fontFamily || 'sans-serif'; }
    catch (e) { return 'sans-serif'; }
  }

  function rounded(ctx, x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }

  /* The line, a in 0..1 as it comes in. */
  function line(ctx, w, h, k, a, c, paper, chip) {
    var ground = paper || chip;
    var ink = inks(ground), fam = font();
    var head = 'drawn on ', tail = c.who ? ' \u00b7 ' + c.who : '';
    var size = 26 * k, icon = c.img ? 44 * k : 0, gap = c.img ? 12 * k : 0;
    function measure() {
      ctx.font = '500 ' + size + 'px ' + fam;
      var a1 = ctx.measureText(head).width, a3 = tail ? ctx.measureText(tail).width : 0;
      ctx.font = '700 ' + size + 'px ' + fam;
      var a2 = ctx.measureText(c.label).width;
      return { head: a1, name: a2, tail: a3, all: icon + gap + a1 + a2 + a3 };
    }
    var m = measure();
    if (m.all > w * 0.92) {
      var f = (w * 0.92) / m.all;
      size *= f; icon *= f; gap *= f;
      m = measure();
    }
    var x = (w - m.all) / 2, mid = h - 56 * k, tall = Math.max(icon, size * 1.25);
    ctx.globalAlpha = a;
    if (!paper && chip) {
      var pad = 10 * k + size * 0.3;
      ctx.fillStyle = chip;
      rounded(ctx, x - pad, mid - tall / 2 - pad * 0.6, m.all + pad * 2, tall + pad * 1.2, (tall + pad * 1.2) / 2);
      ctx.fill();
    }
    if (c.img) {
      ctx.save();
      rounded(ctx, x, mid - icon / 2, icon, icon, icon / 4);
      ctx.clip();
      ctx.drawImage(c.img, x, mid - icon / 2, icon, icon);
      ctx.restore();
    }
    var tx = x + icon + gap;
    ctx.textBaseline = 'middle';
    ctx.textAlign = 'left';
    ctx.fillStyle = ink.ink;
    ctx.font = '500 ' + size + 'px ' + fam;
    ctx.fillText(head, tx, mid);
    ctx.fillStyle = ink.accent;
    ctx.font = '700 ' + size + 'px ' + fam;
    ctx.fillText(c.label, tx + m.head, mid);
    if (tail) {
      ctx.fillStyle = ink.ink;
      ctx.font = '500 ' + size + 'px ' + fam;
      ctx.fillText(tail, tx + m.head + m.name, mid);
    }
  }

  function paint(ctx, w, h, t, o) {
    var u = ease(t / CHANGE), u2 = ease((t - WORDS_FROM) / WORDS);
    var k = Math.min(w / 816, h / 612), s = 1 - 0.27 * u;
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
    if (o.paper) { ctx.fillStyle = o.paper; ctx.fillRect(0, 0, w, h); }
    else ctx.clearRect(0, 0, w, h);
    if (o.picture) {
      ctx.imageSmoothingEnabled = true;
      ctx.imageSmoothingQuality = 'high';
      ctx.drawImage(o.picture, (w - w * s) / 2, 22 * k * u, w * s, h * s);
    }
    if (u2 > 0 && o.credit) line(ctx, w, h, k, u2, o.credit, o.paper, o.chip);
    ctx.restore();
  }

  /* A GIF's frames for the ending: one each 1/fps while anything moves, then
   * the rest held in one frame, so it costs little. Each {t, ms}: the frame
   * at t shows for ms; they add up to MS. */
  function steps(fps) {
    var step = 1000 / fps, out = [], t;
    for (t = step; t < MOVED; t += step) out.push({ t: t, ms: step });
    var used = out.length * step;
    out.push({ t: MOVED, ms: MS - used });
    return out;
  }

  function gain(t) {
    var u = t <= 0 ? 0 : t >= MS ? 1 : t / MS;
    return Math.cos(u * Math.PI / 2);
  }

  /* THE SHEET'S ENDING, Credit or None: a tap is the choice, as Background's
   * (the GIF's own pill, lib/segslider.js glides it). Wired once, here, for
   * both editors. */
  function wire() {
    var row = document.getElementById('exportEnd');
    if (!row || row._wired) return;
    row._wired = true;
    var btns = row.querySelectorAll('[data-end]');
    Array.prototype.forEach.call(btns, function (b) {
      b.addEventListener('click', function () {
        Array.prototype.forEach.call(btns, function (x) {
          x.classList.toggle('active', x === b);
          x.setAttribute('aria-pressed', x === b ? 'true' : 'false');
        });
        // The line under it says what the files will do, either way: "…end
        // with drawn on Blooby · @ana, after the drawing." or "…end with the
        // drawing." The two share one place (styles.css), so the sheet keeps
        // the taller one's height and nothing under it moves.
        var on = b.getAttribute('data-end') === 'credit';
        Array.prototype.forEach.call(row.parentNode.querySelectorAll('[data-end-says]'), function (s) {
          s.toggleAttribute('data-end-off', s.getAttribute('data-end-says') !== (on ? 'credit' : 'none'));
        });
      });
    });
    var seg = row.querySelector('.gif-seg');
    if (seg && typeof global.attachSegSlider === 'function') global.attachSegSlider(seg);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wire);
  else wire();

  global.SkriblCredit = { from: from, ready: ready, paint: paint, steps: steps, gain: gain, inks: inks,
                          words: words, MS: MS, CHANGE: CHANGE };
})(window);
