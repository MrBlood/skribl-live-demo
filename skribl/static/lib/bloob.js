/* THE BLOOB: a drawing's words, typed on the back of its paper, for the Pad and Flip alike (FUTURE.md 6az; the owner's idea,
 * Dec 19 and 26; their yes to it drawn, Dec 27).
 *
 * INK ON TOP, WORDS UNDERNEATH. What is seen is strokes, Text's own (lib/textwrite.js): five styles, any size and ink, able to
 * write themselves. What is typed into is a real text field lying exactly over them, its own letters unseen. THE FIELD'S LETTERS
 * STAND WHERE THE INK DOES, because it is set in a face made here on the spot that has no ink, only widths, each character as
 * wide as its letter is written (widths, below). So a tap, a held finger and its magnifier, a word chosen by two taps, its
 * handles, Paste, dictation, corrections, a keyboard's arrows and a screen reader are the phone's own, and land on the ink.
 * The caret alone is ours, since a phone's own is late when the paper moves.
 *
 * WHERE THE LINES BREAK IS ASKED OF THE PAGE (measure), never worked out twice: a second copy of the field's text, out of sight.
 * All of it is laid out in the drawing's own units, never the screen's, so the lines are the same on a phone and on a desk.
 *
 *   SkriblBloob.mount(paper, hooks) -> a Bloob on that element (its box is the paper's)
 *     hooks.size()     the drawing's own size, { width, height }
 *     hooks.changed(why)   the words or their look changed ('words', 'look')
 *     hooks.caret(top, bottom)  where the line being written is, in the paper's own px, once it is laid out
 *     hooks.load(style)   a style's lettering, where the editor has its own of one (Blooby's, with the words' own outline round him)
 *     hooks.rim()         the outline round the words, as lib/textlook.js makes one, or null
 *     hooks.mist          where lib/inkmist.js is, for a paper that was opened to be written on (below, AN EMPTY ONE'S WORDS)
 * A paper that opens on its words has its field and the rest of this in the page (_skribl_words_first.html), and each is found there and gone on with.
 */
(function () {
  'use strict';
  var T = window.SkriblText;
  if (!T || !T.layoutLine) return;

  var CAP = 0.7;                   // a capital, as a share of the field's own em (as most faces have it)
  var UP = 1.48, DOWN = 0.77;      // a line's room over its baseline and under it, in capitals: more than Text's, since a Bloob is there to be read
  var LINE = UP + DOWN;
  var EDGE = 0.08;                 // the margin, a share of the paper's width
  var OVER = 1.7;                  // a paper as tall as its words: what is over them and under them, in capitals
  var FOOT = 0.18;                 // ...and under them where it is posted, a share of its width: on a card the button that writes them out stands there, and on none of them
  var LEAST = 16.5;                // a field's letters are never set smaller than this, or an iPhone magnifies the page
  var MOST = 5000;                 // characters
  var TILE = 340;                  // the ink's canvases, each this tall in the page's px
  var FACE = ', system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", sans-serif';
  var Q = T.QUOTES;

  /* ---- A face with no ink ----
   * A TrueType file made here: a width for each character and nothing to see. `boxes` draws each as its own box, for a check to
   * hold the field to the ink. */
  function widths(family, wide, boxes) {
    var U = 1000, codes = Object.keys(wide).map(function (c) { return c.charCodeAt(0); }).sort(function (a, b) { return a - b; });
    var n = codes.length + 1, adv = [500].concat(codes.map(function (c) { return Math.round(wide[String.fromCharCode(c)] * CAP * U); }));
    function table(fill) {
      var b = [], t = { b: b, s: function () { for (var i = 0; i < arguments.length; i++) b.push(arguments[i] >> 8 & 255, arguments[i] & 255); return t; },
        l: function () { for (var i = 0; i < arguments.length; i++) t.s(arguments[i] >>> 16, arguments[i] & 65535); return t; },
        w: function (s) { for (var i = 0; i < s.length; i++) b.push(s.charCodeAt(i) & 255); return t; } };
      fill(t); return b;
    }
    var up = Math.round(UP * CAP * U), down = Math.round(DOWN * CAP * U), most = Math.max.apply(null, adv), loca = [0], glyf = [], side = [];
    adv.forEach(function (a, i) {
      side[i] = 0;
      if (!i || (boxes && codes[i - 1] !== 32 && codes[i - 1] !== 160)) {      // (the first is the one for a character it has not got: a speck)
        var x0 = i ? Math.round(a / 4) : 0, x1 = i ? Math.round(a * 3 / 4) : 1, y1 = i ? CAP * U : 1; side[i] = x0;
        glyf = glyf.concat(table(function (t) { t.s(1, x0, 0, x1, y1, 3, 0); t.b.push(1, 1, 1, 1); t.s(x0, 0, x1 - x0, 0, 0, y1, 0, -y1); while (t.b.length % 4) t.b.push(0); }));
      }
      loca.push(glyf.length / 2);
    });
    var seg = codes.length + 1, near = Math.pow(2, Math.floor(Math.log2(seg))), names = [family, 'Regular', family + ' 1', family, 'Version 1', family.replace(/[^\w-]/g, '')];
    var made = {
      'OS/2': table(function (t) { t.s(4, 500, 400, 5, 0, 650, 600, 0, 75, 650, 600, 0, 350, 50, 300, 0, 0, 0, 0, 0, 0).l(1, 0, 0, 0).w('NONE').s(0xC0, codes[0], codes[codes.length - 1], up, -down, 0, up, down).l(1, 0).s(500, CAP * U, 0, 32, 0); }),
      'cmap': table(function (t) {
        t.s(0, 1, 3, 1).l(12).s(4, 16 + 8 * seg, 0, 2 * seg, 2 * near, Math.log2(near), 2 * (seg - near));
        codes.forEach(function (c) { t.s(c); }); t.s(65535, 0); codes.forEach(function (c) { t.s(c); }); t.s(65535);
        codes.forEach(function (c, i) { t.s(i + 1 - c); }); t.s(1); for (var i = 0; i < seg; i++) t.s(0);
      }),
      'glyf': glyf,
      'head': table(function (t) { t.l(0x10000, 0x10000, 0, 0x5F0F3CF5).s(3, U).l(0, 0, 0, 0).s(0, 0, most, up, 0, 6, 2, 0, 0); }),
      'hhea': table(function (t) { t.l(0x10000).s(up, -down, 0, most, 0, 0, most, 1, 0, 0, 0, 0, 0, 0, 0, n); }),
      'hmtx': table(function (t) { adv.forEach(function (a, i) { t.s(a, side[i]); }); }),
      'loca': table(function (t) { loca.forEach(function (v) { t.s(v); }); }),
      'maxp': table(function (t) { t.l(0x10000).s(n, 4, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0); }),
      'name': table(function (t) { var at = 0; t.s(0, names.length, 6 + 12 * names.length); names.forEach(function (s, i) { t.s(3, 1, 0x409, i + 1, 2 * s.length, at); at += 2 * s.length; }); names.forEach(function (s) { for (var i = 0; i < s.length; i++) t.s(s.charCodeAt(i)); }); }),
      'post': table(function (t) { t.l(0x30000, 0).s(-100, 50).l(0, 0, 0, 0, 0); })
    };
    var tags = Object.keys(made).sort(), m = tags.length, at = 12 + 16 * m, body = [], whole = 0;
    function sum(b) { var s = 0; for (var i = 0; i < b.length; i += 4) s = (s + ((b[i] << 24 | (b[i + 1] || 0) << 16 | (b[i + 2] || 0) << 8 | (b[i + 3] || 0)) >>> 0)) >>> 0; return s; }
    var head = table(function (t) {
      t.l(0x10000).s(m, 128, 3, 16 * m - 128);
      tags.forEach(function (g) { var b = made[g]; t.w(g).l(sum(b), at + body.length, b.length); if (g === 'head') whole = at + body.length; body = body.concat(b); while (body.length % 4) body.push(0); });
    });
    var file = new Uint8Array(head.concat(body)), fix = (0xB1B0AFBA - sum(file)) >>> 0;
    new DataView(file.buffer).setUint32(whole + 8, fix);
    return file.buffer;
  }

  /* ---- A style's letters, as a Bloob has them ----
   * Each letter's two tries (a hand has a second e, t, a ...) stand in the middle of one width, since a field has one width for a
   * letter wherever it comes. Asked of Text's own way of laying a line out, so no style is known here by name. */
  var made = 0;
  function moved(glyphs, dx) {
    return glyphs.map(function (g) {
      return { ch: g.ch, timed: g.timed, lines: g.lines.map(function (l) { var m = l.map(function (p) { return [p[0] + dx, p[1], p[2], p[3]]; }); if (l.as) m.as = l.as; return m; }) };
    });
  }
  /* NO LETTERING COULD BE HAD (no signal, and never here before): every character is then one its style has no letter for,
   * so the words are there to read and to change, in the phone's own face. */
  var NONE = { kind: 'font', name: 'none', adv: 0.6, g: {} };
  function faceOf(style, faces, load) {
    return Promise.all([style ? load(style) : NONE, T.load('print')]).then(function (both) {
      var f = both[0], print = style ? both[1] : null;
      if (!f) return null;
      var key = style === 'yours' ? style + localStorage.getItem('skribl.letters.v1').length : style;
      if (faces[key]) return faces[key];
      var chars = {}, letters = {}, wide = {};
      [f.g, print ? print.g : {}].forEach(function (g) { Object.keys(g).forEach(function (c) { if (c.length === 1) chars[c] = 1; }); });
      ('áéóúýàèòùäëöüÿãñõçÁÉÓÚÝÀÈÒÙÄËÖÜÃÑÕÇ \u00a0' + Object.keys(Q).join('')).split('').forEach(function (c) { chars[c] = 1; });
      Object.keys(chars).forEach(function (c) {
        var s = Q[c] != null ? Q[c] : c === '\u00a0' ? ' ' : c, one = T.layoutLine(s, f, print), w1 = one.width, l;
        if (one.skipped || !(w1 > 0)) return;
        if (s === ' ') l = { wide: w1 };
        else {
          var two = T.layoutLine(s + s, f, print), w2 = two.width - w1, w = Math.round((w1 + w2) / 2 * CAP * 1000) / CAP / 1000;
          l = { wide: w, tries: [moved(one.glyphs, (w - w1) / 2), moved(two.glyphs.slice(one.glyphs.length), (w - w2) / 2 - w1)] };
        }
        letters[c] = l; wide[c] = l.wide;
      });
      var me = { key: key, style: style, font: f, print: print, letters: letters, wide: wide, family: 'bl-' + (style || 'none') + '-' + (++made) };
      var ff;
      try { ff = new FontFace(me.family, widths(me.family, wide, window.SKRIBL_BLOOB_BOXES)); } catch (e) { return (faces[key] = me); }
      // (Where a phone lets no page bring a face, Lockdown Mode, the ink stands where that phone's own letters do: walk.)
      return ff.load().then(function () { document.fonts.add(ff); return (faces[key] = me); }, function () { me.bare = true; return (faces[key] = me); });
    });
  }

  function mount(paper, hooks) {
    var doc = document, face = null, faces = {}, load = hooks.load || T.load;
    var look = {};      // (one object for good: what an editor's drawer paints itself from is this one)
    function plain() { return { style: 'skribl', size: 0.05, weight: 4, speed: 4, ink: null, align: 'left', his: { line: null, edge: null }, rim: { line: null, edge: null } }; }
    function wear(to) {
      Object.keys(look).forEach(function (k) { delete look[k]; });
      Object.assign(look, plain(), JSON.parse(JSON.stringify(to || {})));
      ['his', 'rim'].forEach(function (k) { if (!look[k] || typeof look[k] !== 'object') look[k] = plain()[k]; });
    }
    wear();
    function el(tag, cls, into) { var e = doc.createElement(tag); e.className = cls; if (into) into.appendChild(e); return e; }
    function part(tag, cls, into) { return into.querySelector(':scope > .' + cls) || el(tag, cls, into); }
    var early = paper.classList.contains('bl-early');
    var view = part('div', 'bl-view', paper), page = part('div', 'bl-page', view), ink = part('div', 'bl-ink', page), caret = part('i', 'bl-caret', page), set = part('div', 'bl-set', page);
    var mirror = part('div', 'bl-mirror', set), field = part('textarea', 'bl-field', set), quiet = part('p', 'bl-quiet', paper), hand = quiet.querySelector('path');
    caret.setAttribute('aria-hidden', 'true'); mirror.setAttribute('aria-hidden', 'true'); quiet.setAttribute('aria-hidden', 'true');
    if (!quiet.firstChild) quiet.textContent = hooks.quiet || 'Write what it means to you';
    if (!field.hasAttribute('aria-label')) field.setAttribute('aria-label', hooks.label || 'Bloob, the words on the back of your drawing');
    field.maxLength = MOST; field.rows = 1; field.spellcheck = true;
    [['autocapitalize', 'sentences'], ['autocorrect', 'on'], ['autocomplete', 'off'], ['writingsuggestions', 'false'], ['enterkeyhint', 'enter'], ['data-gramm', 'false']].forEach(function (a) { field.setAttribute(a[0], a[1]); });

    var W = 0, H = 0, share = 0, near = false, k = 1, f = 1, cap = 0, inner = null;      // the paper; what a letter's size is a share of; screen px to one of its units; the field's own scale; a capital
    var rows = [], cache = {}, tiles = {}, tall = 0, padTop = 0, now = null;
    var still = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };

    // The ink picked, or the one each style is at home in: Blooby's own purple, and for the rest a dark one, or a light one on dark paper.
    function inkNow() {
      if (look.ink) return look.ink;
      if (look.style === 'blooby') return '#7c5cff';
      var m = /^#?([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(hooks.paper ? hooks.paper() || '' : '');
      return m && 0.3 * parseInt(m[1], 16) + 0.59 * parseInt(m[2], 16) + 0.11 * parseInt(m[3], 16) < 110 ? '#f6f2ea' : '#1f1b2e';
    }

    /* ---- Where the lines are ---- */
    // What a phone's own field keeps inside its box at the sides: the width at which two words that just fit a line do.
    function innerOf() {
      if (inner != null) return inner;
      var p = el('textarea', 'bl-field bl-probe', set), one = face.wide.M || 0.8, size = 40, w = (8 * one + face.wide[' ']) * CAP * size, h;
      p.rows = 1; p.value = 'MMMM MMMM'; p.style.cssText = 'box-sizing:content-box;padding:0;height:0;font:400 ' + size + 'px/' + size + 'px "' + face.family + '"' + FACE;
      for (inner = 0; inner < 16; inner++) { p.style.width = (w + inner + 0.1) + 'px'; h = p.scrollHeight; if (h < size * 1.5) break; }
      p.remove();
      if (inner > 15) inner = 0;
      return inner;
    }
    var range = doc.createRange();
    // Where a letter is. (An iPhone gives a line's first letter two boxes: an empty one at the end of the line before, then its own.)
    function box(node, i, j) {
      range.setStart(node, i); range.setEnd(node, j);
      var q = range.getClientRects(), n = q.length;
      while (n > 1 && !q[n - 1].width) n--;
      return n ? q[n - 1] : range.getBoundingClientRect();
    }
    function measure(e, s, half) {
      var node = e.firstChild, n = s.length, out = [], a = 0, lo, hi, m, t;
      if (!n) return [{ a: 0, b: 0 }];
      function top(i) { var c = s.charCodeAt(i); return box(node, c >= 0xDC00 && c < 0xE000 && i ? i - 1 : i, i + 1).top; }
      while (a < n) {
        t = top(a) + half; lo = a; hi = n - 1;
        if (top(hi) < t) { out.push({ a: a, b: n }); break; }
        while (hi - lo > 1) { m = (lo + hi) >> 1; if (top(m) < t) lo = m; else hi = m; }
        out.push({ a: a, b: hi }); a = hi;
      }
      return out;
    }
    // One line's letters, each where it stands, in capitals. A character this style has no letter for is set in the phone's own
    // face, in the words' ink (an emoji is its own); where such a one is, the page says where everything on the line stands.
    function walk(s, e, a) {
      var x = 0, seen = {}, glyphs = [], at = [], type = [], i, c, l, n, own = !face.bare, unit = cap * k, from;
      for (i = 0; own && i < s.length; i++) if (!face.letters[s[i]] && s[i] !== '\t') own = false;
      if (!own && s.length) from = box(e.firstChild, a, a + 1).left;
      for (i = 0; i < s.length; i++) {
        c = s[i]; l = face.letters[c];
        var q = own ? null : box(e.firstChild, a + i, a + i + 1);
        if (q && (q.width || q.left)) x = (q.left - from) / unit;
        at.push(x);
        if (l) {
          var wide = q && face.bare ? q.width / unit : l.wide;
          if (l.tries) { n = seen[c] || 0; seen[c] = n + 1; glyphs = glyphs.concat(moved(l.tries[n % 2], x + (wide - l.wide) / 2)); } else glyphs.push({ space: true });
          x += wide;
        } else {
          if (type.length && type[type.length - 1].b === i) { type[type.length - 1].s += c; type[type.length - 1].b = i + 1; } else type.push({ s: c, x: x, b: i + 1, after: glyphs.length });
          x += q ? q.width / unit : 0.5;
        }
      }
      at.push(x);
      return { glyphs: glyphs, width: x, at: at, type: type, skipped: 0 };
    }
    /* A PAPER AS TALL AS ITS WORDS, where it is the words' alone (hooks.tall: FUTURE.md 6az, "THE PAPER'S SIZE"; the owner's yes, Dec 31): `least` tall, then a
     * line more as a line more is written, up to `most`, and past that it scrolls. `as` is 1, or the height a finger pulled it to, which it is never less than;
     * 0 is a shape somebody picked, and that is the height it is. Only its lower edge moves: what is written over it stays where it was. */
    function tallest(own, words, was) {
      var to = Math.ceil(own.as > 1 ? Math.max(own.as, Math.min(own.most, words)) : Math.max(own.least, Math.min(own.most, words)));
      if (Math.abs(to - H) > .5) { H = to; hooks.grow(H, was); }
    }
    // The least a paper of its own can be and hold every word of it; and how far down one that is `h` tall the first of them begins: in its middle, or, its foot left free (`foot`: where they
    // are in front, lib/bloobwatch.js front), as far up as that takes.
    function needs(foot) { return Math.round((rows.length * LINE + OVER) * cap + (foot ? FOOT * W : OVER * cap)); }
    function over(h, foot) { var left = h - rows.length * LINE * cap; return Math.max(near ? Math.min(EDGE * W, OVER * cap) : EDGE * W, Math.min(left / 2, foot ? left - FOOT * W : left)); }
    var laidKey = '';
    function lay() {
      if (!face || !W) return;
      var text = field.value, pars = text.split('\n'), n = 0;
      cap = Math.max(6, look.size * share); f = Math.max(1, LEAST * CAP / cap);
      var edge = EDGE * W, step = LINE * cap, key = [face.key, cap, f, W, look.align].join('|');
      var fresh = key !== laidKey, dress = [look.weight, inkNow(), look.speed, JSON.stringify([look.his, look.rim]), hooks.paper ? hooks.paper() : ''].join('|');
      if (fresh) {
        laidKey = key;
        var css = '400 ' + (cap * f / CAP) + 'px/' + (step * f) + 'px "' + face.family + '"' + FACE, room = (W - 2 * edge) * f, p = innerOf();
        [field, mirror].forEach(function (e) { e.style.font = css; e.style.textAlign = look.align; });
        mirror.style.width = room + 'px';
        field.style.width = W * f + 'px';
        field.style.paddingLeft = field.style.paddingRight = (edge * f - p / 2) + 'px';
      }
      set.style.transform = 'scale(' + (k / f) + ')';
      var was = rows, wasTop = padTop, wasTall = tall, half = step * k / 2, used = {}, left = null;
      rows = [];
      pars.forEach(function (s, i) {
        var e = mirror.children[i];
        if (!e) { e = el('div', '', mirror); e._s = null; }
        if (e._s !== s) { e.textContent = s; e._s = s; e._rows = null; }
      });
      while (mirror.children.length > pars.length) mirror.lastChild.remove();
      pars.forEach(function (s, i) {
        var e = mirror.children[i];
        if (fresh || !e._rows) e._rows = measure(e, s, half);
        e._rows.forEach(function (r) {
          var line = s.slice(r.a, r.b), id = [key, dress, line].join('|'), x = 0;
          if (look.align !== 'left') {
            if (left == null) left = mirror.getBoundingClientRect().left;
            x = line ? (box(e.firstChild, r.a, r.a + 1).left - left) / k : (W - 2 * edge) / (look.align === 'center' ? 2 : 1);
          }
          var one = used[id] || cache[id];
          if (!one) one = walk(line, e, r.a);
          used[id] = one;
          rows.push({ a: n + r.a, b: n + r.b, last: r.b === s.length, x: edge + x, one: one, id: id });
        });
        n += s.length + 1;
      });
      cache = used;
      var own = hooks.tall && hooks.tall();
      if (own && own.as) tallest(own, needs(), was.length);
      padTop = over(H);
      tall = Math.max(H, 2 * padTop + rows.length * step);
      rows.forEach(function (r, i) { r.y = padTop + (i * LINE + UP) * cap; });
      // (Words that fit their paper are just as tall as it is on the screen, whose height is a whole px where the drawing's own may not be: they went up by one under a finger.)
      var foot = tall > H ? tall * k : Math.min(tall * k, paper.clientHeight || Infinity);
      field.style.paddingTop = padTop * f + 'px'; field.style.height = foot / k * f + 'px';
      mirror.style.top = padTop * f + 'px'; mirror.style.left = edge * f + 'px';
      page.style.height = foot + 'px';
      if (text && said) hush();
      quiet.style.opacity = text || bare ? '0' : '';
      return { from: was.length ? (wasTop - padTop) * k : 0, taller: tall !== wasTall };
    }

    /* ---- The ink ---- */
    function strokesOf(one) {
      if (!one.strokes) {
        var p = one.glyphs.length ? T.makePlan({ laid: [{ glyphs: one.glyphs, width: one.width, skipped: 0, x: 0, y: 0 }], font: face.font, print: face.print, size: look.size * share / Math.min(W, H), speed: look.speed,
          canvas: { width: W, height: H }, pen: { color: inkNow(), size: look.weight }, paper: hooks.paper && hooks.paper(), rim: hooks.rim && hooks.rim() }) : { strokes: [], ms: 0 };
        one.strokes = p.strokes; one.ms = p.ms;
        p.strokes.forEach(function (s) { s.even = s.every(function (q) { return q.size === s[0].size; }); });
      }
      return one.strokes;
    }
    function stroke(c, pts, from, to) {
      c.strokeStyle = pts[0].color;
      if (pts.even && !from && to === pts.length - 1) {
        c.lineWidth = pts[0].size; c.beginPath(); c.moveTo(pts[0].x, pts[0].y);
        for (var j = 1; j <= to; j++) c.lineTo(pts[j].x, pts[j].y);
        if (pts.length === 2 && pts[0].x === pts[1].x && pts[0].y === pts[1].y) c.lineTo(pts[0].x + 0.01, pts[0].y);
        return c.stroke();
      }
      for (var i = Math.max(1, from); i <= to; i++) { c.lineWidth = pts[i].size; c.beginPath(); c.moveTo(pts[i - 1].x, pts[i - 1].y); c.lineTo(pts[i].x + 0.01, pts[i].y); c.stroke(); }
    }
    function row(c, r) {
      c.save(); c.translate(r.x, r.y);
      strokesOf(r.one).forEach(function (s) { stroke(c, s, 0, s.length - 1); });
      r.one.type.forEach(function (t) { c.font = '400 ' + cap / CAP + 'px ' + FACE.slice(2); c.fillStyle = inkNow(); c.fillText(t.s, t.x * cap, 0); });
      c.restore();
    }
    // (While a finger has the paper's edge nothing is written out again: the words are only somewhere else, and their ink goes there as it is.)
    var held = false, inkAt = 0;
    function paint(all) {
      if (!face) return;
      if (held) { ink.style.transform = 'translateY(' + (padTop - inkAt) * k + 'px)'; return; }
      ink.style.transform = ''; inkAt = padTop;
      var th = TILE / k, d = Math.min(3, window.devicePixelRatio || 1), top = view.scrollTop / k, seen = view.clientHeight / k || H, on = {}, i;
      for (i = Math.max(0, Math.floor((top - seen / 2) / th)); i * th < Math.min(tall, top + seen * 1.5); i++) on[i] = 1;
      Object.keys(tiles).forEach(function (j) { if (!on[j]) { tiles[j].remove(); delete tiles[j]; } });
      Object.keys(on).forEach(function (j) {
        // (The last one ends where the paper does: whatever hung under its foot was there to scroll to, and a finger pushed a short poem up off its paper.)
        var t = tiles[j], y = j * th, high = Math.max(1, Math.min(TILE, Math.floor(tall * k - j * TILE))), w = Math.round(W * k * d), h = Math.round(high * d);
        if (!t) { t = tiles[j] = el('canvas', 'bl-tile', ink); t.style.top = j * TILE + 'px'; }
        if (t.width !== w || t.height !== h) { t.width = w; t.height = h; t.style.width = W * k + 'px'; t.style.height = high + 'px'; t._had = null; }
        var here = rows.filter(function (r) { return r.y + cap > y && r.y - 1.6 * cap < y + th; }), had = t._had, c = t.getContext('2d');
        // Only the lines that changed are painted again, with the ones either side of them (a tail reaches down into the next).
        var a = 0, b = here.length, m = had ? had.length : 0;
        function same(p, q) { return p && q && p.id === q.id && p.x === q.x && p.y === q.y; }
        if (had && !all) { while (a < b && same(here[a], had[a])) a++; if (a === b && a === m) return; if (b === m) while (b > a && same(here[b - 1], had[b - 1])) b--; else b = Infinity; }
        t._had = here.map(function (r) { return { id: r.id, x: r.x, y: r.y }; });
        c.setTransform(1, 0, 0, 1, 0, 0); c.save();
        c.setTransform(d * k, 0, 0, d * k, 0, -y * d * k);
        c.lineCap = c.lineJoin = 'round';
        var y0 = had && !all && a < Math.max(here.length, m) ? Math.min(here[a] ? here[a].y : Infinity, had[a] ? had[a].y : Infinity) - 1.45 * cap : y, y1 = had && !all && b !== Infinity ? here[b - 1].y + 0.75 * cap : y + th;
        c.beginPath(); c.rect(0, y0, W, y1 - y0); c.clip(); c.clearRect(0, y0, W, y1 - y0);
        here.forEach(function (r) { if (r.y + cap > y0 && r.y - 1.6 * cap < y1) row(c, r); });
        c.restore();
      });
    }

    /* ---- The caret ---- */
    function place(i) {
      var j = rows.length - 1;
      while (j > 0 && rows[j].a > i) j--;
      var r = rows[j];
      if (!r) return null;
      return { x: Math.min(W - 2, r.x + r.one.at[Math.min(i - r.a, r.one.at.length - 1)] * cap), y: r.y, row: j };
    }
    var spot = '';
    function point() {
      var on = doc.activeElement === field, a = field.selectionStart, b = field.selectionEnd, p = on && a === b ? place(a) : bare && !field.value ? place(0) : null;
      caret.style.opacity = p ? '' : '0';
      // (An iPhone colours a chosen word and its two handles as it would the caret, and draws none for one that cannot be seen.)
      field.classList.toggle('bl-range', on && a !== b);
      caret.classList.toggle('on', !!p);
      now = place(b);
      if (!p) { spot = ''; caret.style.height = '0'; }      // (unseen, it is nowhere: left where it was, it hung under the foot of a paper made shorter)
      if (p) {
        var key = [p.x, p.y, k, cap].join();
        caret.style.height = 1.5 * cap * k + 'px';
        caret.style.transform = 'translate(' + (p.x * k - 1).toFixed(2) + 'px,' + ((p.y - 1.24 * cap) * k).toFixed(2) + 'px)';
        // It stands still while it is moving on, and begins to come and go once it rests.
        if (key !== spot) { spot = key; if (caret.getAnimations) caret.getAnimations().forEach(function (q) { q.currentTime = 0; }); }
      }
      return now;
    }
    /* AN EMPTY ONE'S WORDS. On the back of a drawing it says "Write what it means to you", until somebody taps it. ON A PAPER THAT WAS OPENED TO BE WRITTEN ON
     * (_skribl_words_first.html) it says "Write anything", in the hand that says "Draw anything" on its other side, and that goes as those words do (the
     * owner's pick, Dec 30; lib/handwords.js leave): there to be read, and then to mist. WHAT IS LEFT IS THE PLACE THE WRITING BEGINS, coming and going by
     * itself, on a phone too, where nobody's finger is in the field yet: a paper with nothing on it is for drawing on, and this one says it is for words.
     * A letter typed takes them at once. Another paper begun says it again; words rubbed out again do not. */
    var said = 0, bare = false, cloud = null, whole = hand && hand.getAttribute('d'), READ = 1150;
    function unmist() { if (cloud) { cloud.end(); hand.setAttribute('d', whole); } cloud = null; }
    function hush() { said = 0; bare = true; setTimeout(unmist, 320); }      // (what is left of them goes in the one fade)
    function say() {
      if (!hand) return;
      unmist(); bare = false; quiet.style.opacity = ''; quiet.classList.remove('is-gone');
      var me = said = ++say.n;
      function mine() { return said === me && !field.value; }
      // (Gone to mist, there is nothing left to fade: whole again for a moment, they came back to go a second time.)
      function gone() { quiet.classList.toggle('is-gone', !!cloud); unmist(); said = 0; bare = true; quiet.style.opacity = '0'; point(); }
      (function look() {
        if (said !== me) return;
        if (doc.visibilityState !== 'visible' || !paper.clientWidth || doc.body.classList.contains('bl-turning')) return setTimeout(look, 200);
        setTimeout(function () {
          if (!mine()) return;
          misted().then(function (here) {
            if (!mine()) return;
            if (!here || still.matches || !quiet.clientWidth) return gone();      // (they fade, as everything of an empty one does)
            var box = hand.ownerSVGElement.viewBox.baseVal, t0 = 0;
            cloud = window.SkriblInkMist.over(hand.ownerSVGElement.parentNode, hand, { box: [box.width, box.height], size: +hand.getAttribute('stroke-width'),
              strokes: whole.split('M').slice(1).map(function (s) { var n = s.split(/[ L]/).map(Number), o = []; for (var i = 0; i < n.length; i += 2) o.push(n[i], n[i + 1], 0); return n.length === 4 && n[0] === n[2] && n[1] === n[3] ? o.slice(0, 3) : o; }) });
            requestAnimationFrame(function step(t) {
              if (!mine() || !cloud) return;
              t0 = t0 || t;
              if (t - t0 >= cloud.long) return gone();
              cloud.at(t - t0);
              requestAnimationFrame(step);
            });
          });
        }, READ);
      })();
    }
    say.n = 0;
    function misted() {
      if (window.SkriblInkMist || !hooks.mist) return Promise.resolve(!!window.SkriblInkMist);
      return new Promise(function (ok) {
        var s = doc.createElement('script');
        s.src = hooks.mist; s.onload = function () { ok(!!window.SkriblInkMist); }; s.onerror = function () { ok(false); };
        doc.head.appendChild(s);
        setTimeout(function () { ok(!!window.SkriblInkMist); }, 4000);
      });
    }
    // The words glide from where they were seen to where they are now.
    function glide(by, ms) {
      if (Math.abs(by) > 1 && !still.matches && page.animate) page.animate([{ transform: 'translateY(' + by + 'px)' }, { transform: 'none' }], { duration: ms, easing: 'cubic-bezier(.2,.85,.25,1)' });
    }
    // How much of the paper can be seen (null: all of it): the rest is under a phone's keyboard and the tools on it.
    // (A paper that grows is as tall as it is on its way to being: asked of the one who makes it so, since the words on it are laid out only once it is there.)
    function high() { return near ? Math.round(hooks.size().height * k) : paper.clientHeight; }
    function seen(px) {
      var y = view.scrollTop, tallest = high(), to = px != null && px < tallest ? Math.max(60, px) + 'px' : '';
      if (view.style.height === to) return;
      view.style.height = to;
      point(); follow(true); paint();      // (with a drawer up nobody is writing, and the words are still what it is about)
      glide(view.scrollTop - y, 360);
    }
    // The line being written stays in view, with a line's room over it and under it (`any`: the last one that was).
    function follow(any) {
      if (!now || (!any && doc.activeElement !== field)) return;
      var h = view.clientHeight, top = (now.y - 1.6 * cap) * k, foot = (now.y + 0.9 * cap) * k, y = view.scrollTop, room = Math.min(LINE * cap * k, Math.max(0, (h - (foot - top)) / 2));
      var to = Math.max(0, Math.min(tall * k - h, top - room < y ? top - room : foot + room > y + h ? foot + room - h : y));
      if (Math.abs(to - y) > 0.5) view.scrollTop = to;
    }

    /* ---- What was done, and taken back ---- */
    var past = [], ahead = [], last = null, lastAt = 0, lastWhy = '';
    function state() { return { text: field.value, a: field.selectionStart, b: field.selectionEnd, look: JSON.stringify(look), tall: hooks.sized && hooks.sized() }; }
    function note(why) {      // before a change: a run of letters is one step, and a space, a line or a breath begins another
      var t = Date.now(), s = last;
      if (s && (why !== lastWhy || why === 'other' || t - lastAt > 1200)) { past.push(s); if (past.length > 200) past.shift(); }
      ahead = []; lastWhy = why; lastAt = t;
    }
    function back(from, to) {
      var s = from.pop();
      if (!s) return;
      to.push(state()); lastWhy = '';
      field.value = s.text; wear(JSON.parse(s.look));
      try { field.setSelectionRange(s.a, s.b); } catch (e) {}
      var t = hooks.sized && hooks.sized();
      if (s.tall && (s.tall.h !== t.h || s.tall.as !== t.as)) hooks.sized(s.tall);
      last = state(); refresh('back');
    }

    // The look is another: one step of Undo, and a run of the same change (a slider on its way) is one step too.
    function looked(was, run) {
      var t = Date.now();
      if (!run || lastWhy !== run || t - lastAt > 1200) { past.push(was); if (past.length > 200) past.shift(); }
      ahead = []; lastWhy = run || ''; lastAt = t; last = state();
      if (hooks.changed) hooks.changed('look');
      return refresh('look');
    }
    /* A STYLE THAT IS NOT HERE is stood in for, and never written over: your own hand on a device that has none is Skribl's to
       look at and Yours still in what is kept; a lettering that did not come is asked for again when the signal is back. */
    var late = false;
    function refresh(why) {
      var st = look.style;
      return faceOf(st, faces, load).then(function (g) {
        return g || (st === 'skribl' ? null : faceOf('skribl', faces, load));
      }).then(function (g) { return g || faceOf('', faces, load); }).then(function (g) {
        if (st !== look.style) return;      // (another was picked meanwhile, and is on its way itself)
        late = g.style !== st && st !== 'yours';
        face = g; draw(why);
      });
    }
    window.addEventListener('online', function () { if (late) refresh('late'); });
    function draw(why) {
      var y = view.scrollTop, was = early && field.value ? field.cloneNode() : null, move = lay();
      if (!move) return;
      paint(); point(); follow();
      if (early) {      // (what was typed before the ink was here gives way to it, where it stands)
        early = false;
        paper.classList.remove('bl-early');
        field.style.color = field.style.webkitTextFillColor = '';
        if (was) {
          was.value = field.value; was.className = 'bl-was'; was.tabIndex = -1; was.inert = true; was.removeAttribute('aria-label'); was.setAttribute('aria-hidden', 'true');
          paper.appendChild(was);
          var ms = still.matches || !was.animate ? 0 : 220;
          if (ms) { ink.animate([{ opacity: 0 }, { opacity: 1 }], { duration: ms, easing: 'ease-out' }); was.animate([{ opacity: 1 }, { opacity: 0 }], { duration: ms, easing: 'ease-out', fill: 'forwards' }); }
          setTimeout(function () { was.remove(); }, ms);
        }
      }
      // The words stand in the paper's middle while they fit it, so another line moves them all up half a line: they glide there.
      var by = move.from + (view.scrollTop - y);
      if (why === 'typed') glide(by, 200);
      if (hooks.caret && now) hooks.caret((now.y - 1.3 * cap) * k - view.scrollTop, (now.y + 0.6 * cap) * k - view.scrollTop);
    }
    field.addEventListener('beforeinput', function (e) {
      if (e.inputType === 'historyUndo' || e.inputType === 'historyRedo') { e.preventDefault(); if (e.inputType === 'historyUndo') back(past, ahead); else back(ahead, past); return; }
      last = last || state();
    });
    field.addEventListener('input', function (e) {
      var kind = e.inputType || '', typed = /^insert(Text|CompositionText)$/.test(kind);
      note(typed ? 'type' : /^delete/.test(kind) ? 'delete' : 'other');
      if (typed && /\s$/.test(e.data || '')) lastWhy = 'a word';      // (a word and the space after it are one)
      last = state();
      draw('typed');
      // (A phone cuts a paste off at the end of the room without a word.)
      if (field.value.length >= MOST && hooks.full) hooks.full(MOST);
      if (hooks.changed) hooks.changed('words');
    });
    function moveOn() { if (doc.activeElement === field) { if (last) { last.a = field.selectionStart; last.b = field.selectionEnd; } point(); follow(); } }
    doc.addEventListener('selectionchange', moveOn); field.addEventListener('selectionchange', moveOn); field.addEventListener('select', moveOn); field.addEventListener('keyup', moveOn);
    field.addEventListener('focus', function () { last = state(); point(); });
    field.addEventListener('blur', function () { point(); });
    view.addEventListener('scroll', function () { paint(); }, { passive: true });

    /* THE FIRST TAP. A phone slides the page up to show a field it is asked to write in, by a rule of its own; asked for by the page
       itself, it does not (WebKit's preventScroll). So the tap that begins the writing is the page's, and the caret goes to the end
       of the word it was on, as a phone's does; every tap after it is the phone's own. */
    var tap = null;
    view.addEventListener('touchstart', function (e) { var t = e.touches[0]; tap = e.touches.length === 1 && doc.activeElement !== field ? { x: t.clientX, y: t.clientY, at: Date.now() } : null; }, { passive: true });
    view.addEventListener('touchmove', function (e) { var t = e.touches[0]; if (tap && Math.hypot(t.clientX - tap.x, t.clientY - tap.y) > 10) tap = null; }, { passive: true });
    view.addEventListener('touchcancel', function () { tap = null; });
    view.addEventListener('touchend', function (e) {
      var was = tap; tap = null;
      if (!was || Date.now() - was.at > 450) return;
      e.preventDefault();
      start(was.x, was.y);
    });
    function indexAt(x, y) {      // the end or the start of the word there, whichever is nearer
      var b = view.getBoundingClientRect(), px = (x - b.left) / k, py = (y - b.top + view.scrollTop) / k, text = field.value, r, i, j, near;
      if (!rows.length || py > rows[rows.length - 1].y + DOWN * cap) return text.length;
      r = rows[0]; rows.forEach(function (q) { if (py > q.y - UP * cap) r = q; });
      var s = text.slice(r.a, r.b), at = r.one.at, u = (px - r.x) / cap;
      for (i = 0; i < s.length && at[i + 1] < u; i++);
      if (i >= s.length) return r.a + (r.last ? s.length : s.replace(/\s+$/, '').length);
      if (/\s/.test(s[i])) return r.a + i;
      for (j = i; j > 0 && !/\s/.test(s[j - 1]); j--);
      for (near = i; near < s.length && !/\s/.test(s[near]); near++);
      return r.a + (u - at[j] < at[near] - u ? j : near);
    }
    function start(x, y) {
      var i = x == null ? field.value.length : indexAt(x, y);
      try { field.focus({ preventScroll: true }); } catch (e) { field.focus(); }
      field.setSelectionRange(i, i);
      point(); follow();
    }

    function fit() {      // the paper has a new size, on the screen or its own
      var s = hooks.size(), w = paper.clientWidth;
      if (!w || !s.width) return;
      var was = k;
      W = s.width; H = s.height; share = s.share || Math.min(W, H); near = !!s.share; held = !!s.held; k = w / W;
      if (k !== was) Object.keys(tiles).forEach(function (j) { tiles[j].remove(); delete tiles[j]; });
      if (face) draw('fit'); else refresh('fit');
    }

    /* ---- The words writing themselves ---- */
    var job = null;
    function stop() {
      if (!job) return;
      cancelAnimationFrame(job.raf); job = null; paper.classList.remove('bl-writing');
      Object.keys(tiles).forEach(function (j) { tiles[j]._had = null; }); paint(true); point();
      if (hooks.played) hooks.played(false);
    }
    // `rate`: how fast it is watched, 1 being as it is written.
    function play(rate) {
      if (!face || !field.value.trim()) return;
      stop();
      var j = job = { r: 0, s: 0, p: 0, t: 0, from: 0 };
      field.blur(); view.scrollTop = 0; paint(true); paper.classList.add('bl-writing');
      Object.keys(tiles).forEach(function (q) { var c = tiles[q].getContext('2d'); c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, tiles[q].width, tiles[q].height); });
      if (hooks.played) hooks.played(true);
      rows.forEach(function (r) { strokesOf(r.one); r.at = j.t; j.t += r.one.ms + (r.one.ms ? 320 : 0); });
      function on(r, paintIt) {
        var d = Math.min(3, window.devicePixelRatio || 1), th = TILE / k;
        Object.keys(tiles).forEach(function (q) {
          var y = q * th; if (r.y + cap < y || r.y - 1.6 * cap > y + th) return;
          var c = tiles[q].getContext('2d'); c.setTransform(d * k, 0, 0, d * k, r.x * d * k, (r.y - y) * d * k); c.lineCap = c.lineJoin = 'round'; paintIt(c);
        });
      }
      j.raf = requestAnimationFrame(function tick(at) {
        if (job !== j) return;
        j.from = j.from || at;
        var t = (at - j.from) * (rate || 1);
        while (j.r < rows.length) {
          var r = rows[j.r], list = r.one.strokes, u = t - r.at;
          if (u < 0) break;
          if (!r.typed && r.one.type.length) { r.typed = true; on(r, function (c) { r.one.type.forEach(function (q) { c.font = '400 ' + cap / CAP + 'px ' + FACE.slice(2); c.fillStyle = inkNow(); c.fillText(q.s, q.x * cap, 0); }); }); }
          while (j.s < list.length) {
            var pts = list[j.s], e = j.p;
            while (e < pts.length && pts[e].t <= u) e++;
            if (e > j.p) { (function (a, b) { on(r, function (c) { stroke(c, pts, a, b); }); })(j.p, e - 1); j.p = e; }
            if (j.p < pts.length) break;
            j.s++; j.p = 0;
          }
          if (j.s < list.length) break;
          delete r.typed; j.r++; j.s = 0; j.p = 0;
        }
        if (j.r >= rows.length) return stop();
        j.raf = requestAnimationFrame(tick);
      });
    }

    /* ---- What a post keeps of them ----
     * THE LETTERS THEY WERE WRITTEN WITH, ONCE EACH, AND WHERE AND WHEN EACH OF THEM STANDS, so whoever watches needs no lettering file, a look never
     * changes under a post, and of somebody's own hand only the letters they wrote with are in it. (The strokes written out are five to eight
     * megabytes for a song: measured, Dec 27.) lib/bloobwatch.js writes them out again; skribl/bloobs.py checks them.
     *   { page: [w, h]      the paper, in the drawing's own units, which cap, x, y and a pen's widths are in (posted, below: how tall it is)
     *     cap, pace         a capital's height; how many times the hand's own pace they are written at (all times here are at one time)
     *     pens              [[color, wide, more], ...]: a line is `wide` by the hand's pressure, and `more` wider whatever that was (an outline)
     *     letters           [letter, ...], a letter its lines, a line [pen, x, y, t, w, dx, dy, dt, dw, ...]: thousandths of a capital, y up from the
     *                       baseline, ms from the letter's start, and the pressure in hundredths; each point after the first said from the one before
     *     lines             [{ at: [a, b], x, y, put, over, type }, ...]: which of the text it is; where it stands, y its baseline; [letter, x, t, ...],
     *                       x in thousandths of a capital from the line's start; when each is written in the outline first, where there is one
     *                       (pens[1]); and [[characters, x, wide], ...] no style has a letter for } */
    /* A PAPER AS TALL AS ITS WORDS IS POSTED AS TALL AS THEY ARE, AND ITS FOOT, up to 9:16, and never at the height the window it was written in had room for (where
     * they scroll from there on): `tall`, and how much further down each line stands on it. Any other is the paper it is (`foot`: as it is seen, its foot left free). */
    function posted(foot) {
      var own = hooks.tall && hooks.tall(), to = H;
      if (own && own.as) { foot = true; to = Math.ceil(Math.max(own.as > 1 ? own.as : own.least, Math.min(W * 16 / 9, needs(true)))); }
      return { tall: to, down: over(to, foot) - padTop };
    }
    function writing() {
      if (!face || !field.value.trim()) return null;
      var stands = posted(), pens = [], letters = [], had = {}, P = T.PACE, dress = { pen: { color: inkNow(), size: look.weight }, paper: hooks.paper && hooks.paper() };
      var own = face.font.own ? face.font.own(dress, cap) : null, rim = !own && hooks.rim ? hooks.rim() : null;
      function near(v, by) { return Math.round(v * by); }
      function pen(color, wide, more) {
        var p = [color, near(wide, 100) / 100, near(more || 0, 100) / 100], s = p.join(), i = pens.map(function (q) { return q.join(); }).indexOf(s);
        return i < 0 ? pens.push(p) - 1 : i;
      }
      if (!own) { pen(dress.pen.color, look.weight); if (rim) pens.push([rim.color, near(look.weight, 100) / 100, near(2 * rim.wide, 100) / 100]); }
      function letter(c, n) {
        var k = c + n, m = had[k];
        if (m) return m;
        var end = 0, lines = [];
        face.letters[c].tries[n].forEach(function (g, i) {
          var one = T.timed(g, i ? end + P.next : 0);
          end = one.end;
          one.lines.forEach(function (l) {
            var as = own && l.as ? own(l) : null, out = [as ? pen(as.color, as.size) : 0], was = [0, 0, 0, 0];
            l.forEach(function (p) { [near(p[0], 1000), near(p[1], 1000), Math.round(p[2]), near(p[3], 100)].forEach(function (v, j) { out.push(v - was[j]); was[j] = v; }); });
            lines.push(out);
          });
        });
        return (had[k] = { id: letters.push(lines) - 1, took: end });
      }
      var lines = rows.map(function (r) {
        var s = field.value.slice(r.a, r.b), at = r.one.at, seen = {}, t = 0, word = 0, put = [], marks = [], i, c, l, n, m, wide;
        for (i = 0; i < s.length; i++) {
          c = s[i]; l = face.letters[c];
          if (!l) continue;
          if (!l.tries) { t += P.word - P.next; word++; continue; }
          n = seen[c] || 0; seen[c] = n + 1; m = letter(c, n % 2);
          wide = face.bare ? at[i + 1] - at[i] : l.wide;
          put.push([m.id, near(at[i] + (wide - l.wide) / 2, 1000), t]);
          marks.push([{ x: 0, y: 0, t: t, w: 1 }, { x: 0, y: 0, t: t + m.took, w: 1 }]); marks[marks.length - 1].word = word;
          t += m.took + P.next;
        }
        var out = { at: [r.a, r.b], x: near(r.x, 100) / 100, y: near(r.y + stands.down, 100) / 100, put: [] };
        if (rim && put.length) {      // (which letter is written when is the outline's own to say: lib/textlook.js lay)
          out.over = []; n = 0;
          var laid = rim.lay(marks, look.weight, dress.pen.color);
          for (i = 0; i < put.length;) {
            for (m = i; m < put.length && marks[m].word === marks[i].word; m++);
            for (c = i; c < m; c++) out.over.push(Math.round(laid[n++][0].t));
            for (; i < m; i++) put[i][2] = laid[n++][0].t;
          }
        }
        put.forEach(function (p) { out.put.push(p[0], p[1], Math.round(p[2])); });
        if (r.one.type.length) out.type = r.one.type.map(function (q) { return [q.s, near(q.x, 1000), near(at[q.b] - at[q.b - q.s.length], 1000)]; });
        return out;
      });
      return { page: [W, stands.tall], cap: near(cap, 100) / 100, pace: T.SPEEDS[look.speed] || 1, pens: pens, letters: letters, lines: lines };
    }
    // How long the words take to write themselves, in ms: each line its own time, and a breath between two.
    function length() {
      if (!face) return 0;
      return rows.reduce(function (t, r) { strokesOf(r.one); return t + r.one.ms + (r.one.ms ? 320 : 0); }, 0);
    }
    return {
      field: field, view: view, fit: fit, play: play, stop: stop, start: start, isPlaying: function () { return !!job; }, length: length, ink: inkNow,
      get: function () { return { text: field.value, look: JSON.parse(JSON.stringify(look)) }; }, writing: writing,
      put: function (b) {
        var text = b && b.text || '';
        stop(); wear(b && b.look);
        if (field.value !== text) field.value = text;      // (the same words are left as they are: a finger may be in them)
        past = []; ahead = []; lastWhy = ''; last = state(); if (view.scrollTop) view.scrollTop = 0;
        if (!text) say();
        return refresh('put');
      },
      look: function (more, run) { if (!more) return look; var was = state(); Object.assign(look, more); return looked(was, run); },
      // The same for a change made on the look itself (an outline's colour or its width: lib/textlook.js).
      touched: function (run) { return looked(last || state(), run); }, refresh: refresh, state: state,
      // ...and for the paper under them: `change` is another height, `was` what was before it where that was a moment ago.
      sized: function (change, was, run) { was = was || state(); change(); return looked(was, run); },
      undo: function () { if (lastWhy && last) { lastWhy = ''; } back(past, ahead); if (hooks.changed) hooks.changed('words'); },
      redo: function () { back(ahead, past); if (hooks.changed) hooks.changed('words'); },
      can: function () { return { undo: past.length > 0, redo: ahead.length > 0 }; },
      seen: seen, high: high,
      // The least a paper of its own can be and hold every word of it, in its units.
      needs: function () { return needs(); },
      // The top of the paper as it is posted, its foot left free, on somebody's own canvas (a draft's small picture, where nothing is drawn; a post's, where they are in front).
      picture: function (x) { var P = posted(true); if (face) { x.save(); x.translate(0, P.down); x.lineCap = x.lineJoin = 'round'; rows.forEach(function (r) { if (r.y + P.down - 1.6 * cap < P.tall) row(x, r); }); x.restore(); } return rows.length ? rows[rows.length - 1].y + P.down + DOWN * cap : 0; },
      posted: posted,
      now: function () { return { rows: rows.map(function (r) { return { a: r.a, b: r.b, x: r.x, y: r.y, at: r.one.at, type: r.one.type.length }; }), cap: cap, k: k, f: f, tall: tall, padTop: padTop, inner: inner, bare: !!(face && face.bare), caret: now, tiles: Object.keys(tiles).length }; }
    };
  }

  /* ---- Writing on a phone ----
   * THE BAR STAYS WHILE THE KEYBOARD IS UP: it has the pill in it, which is the way back to the drawing (Dec 28; it had slipped away since Dec 27, when the way
   * back was on the paper). The paper stands right under it, and the tools sit on the keys. ONLY WHERE THERE WOULD BE NO ROOM TO WRITE IN (a phone on its side) does
   * it slip away still, until the keyboard goes. Nothing is laid out again for it: the three only move, from where they rest, so a page that comes and goes
   * with a keyboard is the same page. A tall paper goes on under the tools, and its words keep the line being written over them.
   * A phone does not say how tall its keyboard is until it is up, so the last one is remembered and gone along with; a keyboard of
   * its own (a tablet's cover) takes no room, and then everything stays where it is.
   * AND A DRAWER IN THE KEYBOARD'S PLACE (the same yes: "Aa puts the styles in the keyboard's place"): the tools stand on it as they do on the
   * keys, and the bar stays, since there is room for it. A paper that fits between the two stands in the middle of the room there is; a
   * taller one goes on under the tools (.bl-under). ONE THAT GROWS AS IT IS WRITTEN ON SAYS SO (lib/bloobside.js taller), or its sixth line went in
   * among the tools, and its seventh under them (Apple's own iPhone, Dec 31).
   * IN A FRAME OVER A PAGE (a post's editor) the keyboard is the page's to say, and a frame is told nothing of it: so it is asked of the outermost
   * window there is, and read in this one's own px (lib/textwrite.js outer).
   *   o: { bar, stage, dock }  what moves (the stage holds the paper);  bloob  the one written on;  note(words)  for a report;
   *      tray()  a phone's open drawer, or null */
  function room(o) {
    var out = T.outer ? T.outer() : { w: window, off: 0 }, W = out.w, framed = W !== window;
    var KEY = 'skribl.keys', AIR = 8, LEAST = 120, up = false, tray = null, keys = 0, tall = 0, wide = 0, late = 0, v = W.visualViewport, sheet = o.bloob.view.parentNode, field = o.bloob.field;
    try { var kept = JSON.parse(localStorage.getItem(KEY) || 'null'); if (kept && kept.w === W.innerWidth) keys = kept.h; } catch (e) {}
    function seen() {
      if (!v) return { top: 0, foot: window.innerHeight, keys: 0 };
      if (framed) out = T.outer();
      return { top: v.offsetTop - out.off, foot: v.offsetTop - out.off + v.height, keys: tall - v.height };
    }
    // Where a thing is LAID OUT, whatever is moving it and however far it has got (a box being moved is read half way).
    function laid(e) { var p = e.offsetParent || document.body; return p.getBoundingClientRect().top + p.clientTop - (p === document.body ? 0 : p.scrollTop) + e.offsetTop; }
    function within(e, into) { var y = 0; while (e && e !== into) { y += e.offsetTop; e = e.offsetParent; } return y; }
    function to(e, y, gone) { if (!e) return; e.style.transform = y ? 'translateY(' + y + 'px)' : ''; e.classList.toggle('bl-away', !!gone); }
    /* THE PAGE ITSELF HOLDS STILL: what a phone moves to show the field is put back before it is painted. IN A FRAME IT IS THE PAGE IT IS OVER THAT
       MOVES, though nothing on it can be scrolled (Apple's own iPhone, Dec 27: a few lines into a poem in a post, all of it had slid off the screen). */
    var home = 0;
    function hold() {
      if (!up) return;
      if (window.scrollY) window.scrollTo(0, 0);
      if (v && (v.offsetTop || framed && W.scrollY !== home)) W.scrollTo(0, home);
    }
    function set(foot, keys, top0) {      // (`top0`: where what can be seen begins, in a frame whose page a phone has moved)
      var c = document.body.classList, at = within(sheet, o.stage), h = o.bloob.high(), y = top0 || 0;
      var bar = laid(o.bar) + o.bar.offsetHeight, floor = foot - o.dock.offsetHeight - AIR, away = keys && floor - y - bar < LEAST;
      c.toggle('bl-typing', keys); c.toggle('bl-tray', !keys);
      if (away) to(o.bar, -(bar + AIR), true); else to(o.bar, y);
      // (Right under the bar, as a tall paper rests: one that has the page's height stays where it is.)
      var lid = y + (away ? AIR : Math.min(bar + AIR, Math.max(bar, laid(o.stage) + at)));
      var top = keys || h > floor - lid ? lid : Math.round(lid + (floor - lid - h) / 2);
      to(o.stage, top - at - laid(o.stage)); to(o.dock, foot - laid(o.dock) - o.dock.offsetHeight);
      c.toggle('bl-under', top + h > floor + AIR); o.dock.style.setProperty('--bl-below', Math.max(0, tall - foot + o.dock.offsetHeight) + 'px'); o.dock.style.setProperty('--bl-out', -Math.round(o.dock.getBoundingClientRect().left) + 'px');
      o.bloob.seen(floor + AIR - top);
    }
    function rest() {
      document.body.classList.remove('bl-typing', 'bl-tray', 'bl-under');
      to(o.bar, 0); to(o.stage, 0); to(o.dock, 0); o.bloob.seen(null);
    }
    function go(why) {
      if (v && W.innerWidth !== wide) { wide = W.innerWidth; tall = 0; }
      if (v) tall = Math.max(tall, W.innerHeight, v.height);
      var s = seen(), on = document.activeElement === field, here = s.keys > 80;
      if (on && here) { if (Math.abs(keys - s.keys) > 1) { keys = s.keys; try { localStorage.setItem(KEY, JSON.stringify({ w: W.innerWidth, h: keys })); } catch (e) {} } }
      var was = up || tray;
      up = on && (here || (late && keys > 0));
      tray = !up && o.tray ? o.tray() : null;
      if (up) { set(!here ? tall - keys - out.off : framed ? s.foot : s.foot - (s.top || 0), true, framed ? Math.max(0, s.top) : 0); hold(); }
      else if (tray) set(laid(tray) - AIR, false);
      else if (was) rest();
      if (o.note) o.note(why + ' seen ' + Math.round(s.foot - s.top) + '@' + Math.round(s.top) + ' of ' + tall + ' page ' + Math.round(window.scrollY) + (on ? ' writing' : '') + (up ? ' up' : ''));
    }
    field.addEventListener('focus', function () {
      if (framed && !up) home = W.scrollY;
      clearTimeout(late); late = setTimeout(function () { late = 0; if (seen().keys < 80) keys = 0; go('no keys'); }, 2200); go('focus');
    });
    field.addEventListener('blur', function () { clearTimeout(late); late = 0; setTimeout(function () { go('blur'); }, 0); });
    function resized() { go('resize'); }
    function moved() { hold(); go('scroll'); }
    function hear(on) {
      var f = on ? 'addEventListener' : 'removeEventListener';
      v[f]('resize', resized); v[f]('scroll', moved);
      if (framed) W[f]('scroll', hold);
    }
    // (Another window's: let go as this page goes, so it never calls into a page that has gone.)
    if (v) { hear(true); if (framed) { window.addEventListener('pagehide', function () { try { hear(false); } catch (e) {} }); window.addEventListener('pageshow', function (e) { if (e.persisted) hear(true); }); } }
    window.addEventListener('scroll', hold, { passive: true });
    go('begin');
    return { isUp: function () { return up; }, go: go, rest: rest };
  }

  window.SkriblBloob = { mount: mount, room: room, widths: widths, MOST: MOST };
})();
