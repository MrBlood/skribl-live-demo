/* TEXT'S LOOK: what Text's drawer needs once it is open (lib/textwrite.js is
 * the tool, and asks for this when the page is up). Both editors.
 *
 * IN A FILE OF ITS OWN, NOT IN THE FIRST OPEN (Dec 26; FUTURE.md 6af, "drawing
 * first"): nobody opens Text before they can draw, and with Blooby's letters
 * in it the Pad's first open stood over its line. So the tiles' pictures came
 * out of textwrite.js with them.
 *
 *   SkriblTextLook(T) -> { paint(again), font(doc), sync(), peek(words), hold(px), lean() }
 *     paint   the tiles' pictures (THE TILES' PICTURES, below)
 *     font    a lettering of the kind `drawn` (Blooby's), as the tool uses one
 *     sync    the tile that is Thickness, or his Outline with its colours
 *     peek    the words kept in sight while a tile is open; true if they moved
 *     hold    the same for a drag that took them there; false once they are home
 *     lean    how far they stand from their own place for that, in screen px
 *   T is the tool's own: its state, its styles, its editor's hooks; and `id`, what the ids of its outline's row begin with
 *   ('tx' where it says none): a Bloob's drawer paints its own from here too (lib/bloobside.js), and an id is on a page once.
 */
(function () {
  'use strict';
  var SVGNS = 'http://www.w3.org/2000/svg';
  window.SkriblTextLook = function (T) {
  var state = T.state, files = T.files, ID = T.id || 'tx';
  /* ---- The tiles' pictures ----
   * EACH TILE DRAWS WHAT IT HOLDS, as the pen drawer's tiles do
   * (lib/drawtiles.js), in the pen's ink. The owner, of the first pictures
   * (fixed marks: an Aa, three bars and a dial): "Size thickness speed icons
   * aren't great. Thickness is okay, but speed is not great", then "All yes"
   * to the second round's picks:
   *   Size       three A's in the words' own style: a small and a large at
   *              the ends, faint, and the words' own between them, as tall as
   *              the Size, as the pen drawer's Size shows its dots.
   *   Thickness  a line as thick as the words' own line.
   *   Speed      a snail and a rabbit with a little slider between them, its
   *              dot at the speed: a quarter by the snail, 16x by the rabbit
   *              (Apple puts a tortoise and a hare at the ends of the
   *              iPhone's speaking-speed slider; Skribl's slow one is a snail).
   * The snail, the rabbit and the slider's track are the tile's own grey;
   * what holds a value is the ink, at full strength (a see-through ink drawn
   * in short pieces would bead where they meet). An ink too near the tile's
   * ground to see is drawn over a soft edge, as the pen drawer draws a pale
   * one. A closed drawer's canvases have no size and are painted when it
   * opens (open() refreshes once it is shown). */
  /*! The snail and the rabbit below are Lucide icons, SCALED (paths otherwise
   *  unaltered; the snail's circle written as a path): lucide-static 1.37.0,
   *  ISC (c) 2026 Lucide Icons and Contributors,
   *  https://github.com/lucide-icons/lucide */
  var LUCIDE = {
    snail: ['M2 13a6 6 0 1 0 12 0 4 4 0 1 0-8 0 2 2 0 0 0 4 0', 'M18 13a8 8 0 1 1-16 0 8 8 0 1 1 16 0',
            'M2 21h12c4.4 0 8-3.6 8-8V7a2 2 0 1 0-4 0v6', 'M18 3 19.1 5.2', 'M22 3 20.9 5.2'],
    rabbit: ['M13 16a3 3 0 0 1 2.24 5', 'M18 12h.01',
             'M18 21h-8a4 4 0 0 1-4-4 7 7 0 0 1 7-7h.2L9.6 6.4a1 1 0 1 1 2.8-2.8L15.8 7h.2c3.3 0 6 2.7 6 6v1a2 2 0 0 1-2 2h-1a3 3 0 0 0-3 3',
             'M20 8.54V4a2 2 0 1 0-4 0v3', 'M7.612 12.524a3 3 0 1 0-1.6 4.3']
  };
  function rgbOf(s) {
    s = (s || '').trim();
    var m = /^#([0-9a-f]{6})$/i.exec(s);
    if (m) return [parseInt(m[1].slice(0, 2), 16), parseInt(m[1].slice(2, 4), 16), parseInt(m[1].slice(4, 6), 16)];
    m = /rgba?\(([^)]+)\)/.exec(s);
    return m ? m[1].split(',').slice(0, 3).map(function (v) { return parseFloat(v) || 0; }) : null;
  }
  function lum(c) {
    var f = function (v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]);
  }
  function css(c) { return 'rgb(' + c.map(Math.round).join(',') + ')'; }
  // `c` laid over `g` at `k`, as one opaque colour.
  function over(c, g, k) { return c.map(function (v, i) { return v * k + g[i] * (1 - k); }); }
  // The ground a tile's picture sits on: the nearest box with a solid fill.
  function groundOf(el) {
    for (; el && el.nodeType === 1; el = el.parentElement) {
      var bg = getComputedStyle(el).backgroundColor, a = /rgba\([^)]*,\s*([\d.]+)\)/.exec(bg);
      if (rgbOf(bg) && !(a && parseFloat(a[1]) < 0.5)) return rgbOf(bg);
    }
    return [255, 255, 255];
  }
  // The words' letters, as the words are written: the style's own strokes
  // and pressure, `width` the line at full pressure, `cap` a capital's
  // height, the ink's middle at x and its foot at `foot`.
  function inkOf(plan) {
    var b = { x0: Infinity, x1: -Infinity, y1: -Infinity };
    plan.strokes.forEach(function (s) { s.forEach(function (p) { b.x0 = Math.min(b.x0, p.x); b.x1 = Math.max(b.x1, p.x); b.y1 = Math.max(b.y1, p.y); }); });
    return b;
  }
  function letters(x, plan, b, cx, foot, cap, width, col, edge, faint) {
    var k = cap / plan.cap, ox = cx - (b.x0 + b.x1) / 2 * k, oy = foot - b.y1 * k;
    if (plan.own) {     // Blooby's: his own inks at his own widths; the small and the large as faint as the others' are
      plan.strokes.forEach(function (pts) {
        x.strokeStyle = faint ? css(over(rgbOf(pts[0].color), faint, 0.4)) : pts[0].color;
        for (var i = 1; i < pts.length; i++) {
          x.lineWidth = Math.max(0.5, pts[i].size * k);
          x.beginPath(); x.moveTo(ox + pts[i - 1].x * k, oy + pts[i - 1].y * k); x.lineTo(ox + pts[i].x * k, oy + pts[i].y * k); x.stroke();
        }
      });
      return;
    }
    [edge, col].forEach(function (c, pass) {
      if (!c) return;
      x.strokeStyle = c;
      plan.strokes.forEach(function (pts) {
        for (var i = 1; i < pts.length; i++) {
          x.lineWidth = Math.max(0.9, width * (pts[i].size || 1)) + (pass ? 0 : 2);
          x.beginPath(); x.moveTo(ox + pts[i - 1].x * k, oy + pts[i - 1].y * k); x.lineTo(ox + pts[i].x * k, oy + pts[i].y * k); x.stroke();
        }
      });
    });
  }
  function lucide(x, name, ox, oy, size, col) {
    var k = size / 24;
    x.save();
    x.translate(ox, oy); x.scale(k, k);
    x.strokeStyle = col; x.lineWidth = 1.5 / k;
    LUCIDE[name].forEach(function (d) { x.stroke(new Path2D(d)); });
    x.restore();
  }
  var tilesKey = '';
  function paintTiles(again) {
    var els = T.els(), editor = T.editor();
    if (!els || !els.tiles || !editor) return;
    var arts = els.tiles.querySelectorAll('canvas.tx-art');
    var st = T.styleNow(), font = st === 'yours' ? T.readHand() : files[st];
    var pen = editor.pen(), ink = rgbOf(pen && pen.color) || [124, 92, 255];
    var d = Math.min(3, window.devicePixelRatio || 1), sizes = [];
    for (var i = 0; i < arts.length; i++) sizes.push(arts[i].clientWidth + 'x' + arts[i].clientHeight);
    var grey0 = arts.length ? getComputedStyle(arts[0]).color : '';
    var key = [st, !!font, !!files.print, state.size, T.thickness(), state.his.edge, state.rim.edge, state.rim.line, state.speed, ink.join(','), grey0,
               css(arts.length ? groundOf(arts[0]) : [0, 0, 0]), sizes.join(','), d].join('|');
    if (key === tilesKey && !again) return;
    tilesKey = key;
    var per = 100 / tall(), rm = rim(per);       // (an A a tenth of a thousand tall; with an outline, its line and its outline to the same scale)
    var A = font ? T.makePlan({ text: 'A', font: font, print: files.print, size: 0.1, speed: 4, canvas: { width: 1000, height: 1000 },
                                pen: rm ? { color: css(ink), size: T.thickness() * per } : { color: font.own ? pen && pen.color : '#000', size: 1 },
                                paper: css(arts.length ? groundOf(arts[0]) : [255, 255, 255]), rim: rm }) : null;
    Array.prototype.forEach.call(arts, function (c) {
      var w = c.clientWidth, h = c.clientHeight;
      if (!w || !h) { tilesKey = ''; return; }   // closed: painted when it opens
      c.width = Math.round(w * d); c.height = Math.round(h * d);
      var x = c.getContext('2d');
      x.setTransform(d, 0, 0, d, 0, 0);
      x.clearRect(0, 0, w, h);
      x.lineCap = 'round'; x.lineJoin = 'round';
      var ground = groundOf(c), grey = rgbOf(getComputedStyle(c).color) || [90, 90, 100];
      var la = lum(ink), lb = lum(ground);
      var pale = (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05) < 1.6;
      var col = css(ink), edge = pale ? css(over(grey, ground, 0.35)) : null;
      var kind = c.getAttribute('data-art');
      if (kind === 'size') {
        if (!A || !A.strokes.length) return;
        var f = Math.pow(Math.max(0, (state.size - T.SIZE_MIN) / (T.SIZE_MAX - T.SIZE_MIN)), 0.6);
        var cap = Math.min(h - 8, 9 + 19 * f);
        var faint = css(over(ink, ground, 0.35)), foot = h / 2 + 14;
        // Where they sit: a fifth, a half and four fifths of the way, as the
        // pen's dots; where a wide hand (Script's A) would run one into the
        // next, close together as a group, smaller only if they must be.
        var b = inkOf(A), r = (b.x1 - b.x0) / A.cap + 0.08, gap = 4;
        var caps = [9, cap, 27], at = [w * 0.2, w * 0.5, w * 0.8];
        var span = function (i) { return r * caps[i] / 2; };
        if (at[1] - span(1) - at[0] - span(0) < gap || at[2] - span(2) - at[1] - span(1) < gap) {
          var all = r * (caps[0] + caps[1] + caps[2]) + 2 * gap, fit = Math.min(1, (w - 4) / all);
          caps = caps.map(function (v) { return v * fit; });
          var left = (w - (r * (caps[0] + caps[1] + caps[2]) + 2 * gap)) / 2;
          at = [left + span(0), left + 2 * span(0) + gap + span(1), left + 2 * span(0) + 2 * span(1) + 2 * gap + span(2)];
        }
        letters(x, A, b, at[0], foot, caps[0], 1.4, faint, edge, ground);
        letters(x, A, b, at[2], foot, caps[2], 2.2, faint, edge, ground);
        letters(x, A, b, at[1], foot, caps[1], Math.max(1.2, Math.min(caps[1] * 0.2, T.thickness() / tall() * caps[1])), col, edge);
      } else if (kind === 'weight') {
        // (With an outline, that round it, as thick and in the colour it is: Blooby's marker and his, or the line and its own.)
        var lw = 1.5 + 0.5 * Math.min(T.thickness(), 30), him = font && font.own ? inksOf(pen && pen.color, css(ground)) : null, broad = him || rm;
        if (broad) lw = him ? 8 : Math.min(lw + 1, 13);
        [him ? him.k : rm ? rm.color : edge, him ? him.f : col].forEach(function (cc, pass) {
          if (!cc) return;
          x.strokeStyle = cc; x.lineWidth = lw + (pass ? 0 : broad ? 2.4 + 1.1 * Math.min(him ? T.thickness() : rimWide(), him ? 14 : 9) : 2);
          x.beginPath();
          for (var j = 0; j <= 64; j++) {
            var t = j / 64, in_ = broad ? 13 : 10, px = in_ + t * (w - 2 * in_), py = h / 2 + Math.sin(t * Math.PI * 2) * h * 0.16;
            if (j) x.lineTo(px, py); else x.moveTo(px, py);
          }
          x.stroke();
        });
      } else if (kind === 'speed') {
        var S = 18, gap = 5, run = Math.min(52, w - 2 * S - 2 * gap - 8);
        var left = w / 2 - (2 * S + 2 * gap + run) / 2;
        lucide(x, 'snail', left, h / 2 - S / 2 - 0.5, S, css(grey));
        lucide(x, 'rabbit', left + S + gap + run + gap, h / 2 - S / 2 - 1, S, css(grey));
        var t0 = left + S + gap + 2, t1 = t0 + run - 4, ty = h / 2 + 1;
        var dot = t0 + (t1 - t0) * state.speed / (T.SPEEDS.length - 1);
        x.lineWidth = 2.4;
        x.strokeStyle = css(over(grey, ground, 0.45));
        x.beginPath(); x.moveTo(t0, ty); x.lineTo(t1, ty); x.stroke();
        x.strokeStyle = col;
        x.beginPath(); x.moveTo(t0, ty); x.lineTo(dot, ty); x.stroke();
        if (edge) { x.fillStyle = edge; x.beginPath(); x.arc(dot, ty, 5.3, 0, Math.PI * 2); x.fill(); }
        x.fillStyle = col; x.beginPath(); x.arc(dot, ty, 4.3, 0, Math.PI * 2); x.fill();
      }
    });
  }

  /* ---- BLOOBY'S LETTERS ----
   * The owner, Dec 26: "I want it to BE blooby. It will be blooby", then "I
   * love the letters ... For now can they be a font in the text tool". Each is
   * drawn the way he is: broad marker that does not quite reach the edge, then
   * ink down one side and down the other; every o is him, in one of three
   * moods; the dots are pink, inked round like his hands. A letter there is
   * several lines, each with its own ink ('f' the marker, 'k' his outline, 'p'
   * his pink) and its own width, a share of a capital's height.
   * THE MARKER IS THE PEN'S COLOUR, so he is purple until another is picked.
   * HIS OUTLINE is what the Thickness tile holds with his letters, and it says
   * so (the owner: "Is there a way to pick the outline color?"): how thick, his
   * own until it is moved and kept apart from the other styles'; and its
   * colour, one from the pen's palette, or AUTO: dark, or light where the paper
   * or the marker is too dark for it. His pink pales on a pink marker. A
   * character he has no letter for comes in Print, inked and filled as he is.
   * skribl/static/fonts/text-blooby.json; harness/tools/make_blooby_letters.py
   * draws them, through the real Pad. */
  var DARK = '#1f1b2e', LIGHT = '#d8ceff', PURPLE = '#7c5cff', PINK = '#ff6f91', PALE = '#ffd3de', WIDE = 0.062;   // (his outline's own width, in cap heights)
  /* His outline has to show on the marker first (his face and every joint are
     on it), and on the paper round it. */
  function inksOf(pen, paper) {
    var f = rgbOf(pen) || rgbOf(PURPLE), g = rgbOf(paper) || [246, 242, 234], p = rgbOf(PINK);
    function apart(a, b) { var x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
    function shows(k) { return apart(rgbOf(k), f) * (apart(rgbOf(k), g) > 1.6 ? 1 : 0.6); }
    var near = Math.abs(f[0] - p[0]) + Math.abs(f[1] - p[1]) + Math.abs(f[2] - p[2]) < 110;
    return { f: rgbOf(pen) ? pen : PURPLE, k: state.his.edge || (shows(DARK) >= shows(LIGHT) ? DARK : LIGHT), p: near ? PALE : PINK };
  }
  function tall() { var e = T.editor(), lg = e ? e.logical() : null; return state.size * (lg ? Math.min(lg.width, lg.height) : 540); }   // a capital, in px
  function own() { return T.weightOf(WIDE * tall()); }      // his outline's own width for letters this tall
  function font(doc) {
    var u = doc.u, g = {};
    Object.keys(doc.g).forEach(function (ch) {
      g[ch] = doc.g[ch].map(function (one) {
        return { adv: one[0] / u, timed: true, lines: one.slice(1).map(function (l) {
          return inked(T.undelta(l[2], 4).map(function (p) { return [p[0] / u, p[1] / u, p[2], p[3] / 100]; }), l[0], l[1] / u);
        }) };
      });
    });
    var me = {
      kind: 'drawn', name: doc.name, g: g,
      // His letters stand by their own widths; one come again is another of its tries, so no word looks stamped.
      lay: function (text, print) {
        var x = 0, out = [], seen = {}, skipped = 0;
        for (var i = 0; i < text.length; i++) {
          var ch = text[i], t = g[ch], n = seen[ch] || 0;
          if (ch === ' ') { x += doc.adv / u; out.push({ space: true }); continue; }
          seen[ch] = n + 1;
          var one = t ? t[n % t.length] : dressed(print && T.printed(print, ch));
          if (!one) { skipped++; continue; }
          out.push({ ch: ch, lines: moved(one.lines, t ? x : x + 0.08), timed: one.timed });
          x += one.adv;
        }
        return { glyphs: out, width: x, skipped: skipped };
      },
      // What each line is written in, on this paper with this pen. (The marker is broad: its points stand further apart.)
      own: function (o, cap) {
        var ink = inksOf(o.pen && o.pen.color, o.paper), lean = state.his.line ? me.weight() / own() : 1;
        return function (l) {
          return { color: ink[l.as.ink], size: l.as.wide * cap * (l.as.ink === 'k' && l.as.wide < 0.2 ? lean : 1), step: Math.max(1.2, cap * (l.as.ink === 'f' ? 0.1 : 0.055)) };
        };
      },
      weight: function (v) {
        if (v) state.his.line = v;
        return state.his.line ? Math.min(state.his.line, me.most()) : own();
      },
      most: function () { return Math.max(4, 3 * own()); },      // (any more, and his letters fill in)
      // His name in his own letters, in his own purple (a line's swell is lost at this size).
      label: function (r) {
        var svg = document.createElementNS(SVGNS, 'svg'), was = state.his.edge, ink;
        state.his.edge = null; ink = inksOf(PURPLE, css(groundOf(T.els().styles))); state.his.edge = was;
        svg.setAttribute('viewBox', '-0.02 -1.1 ' + (r.width + 0.04).toFixed(3) + ' 1.52');
        svg.setAttribute('aria-hidden', 'true');
        svg.setAttribute('focusable', 'false');
        r.glyphs.forEach(function (one) {
          (one.lines || []).forEach(function (l) {
            var path = document.createElementNS(SVGNS, 'path');
            path.setAttribute('d', l.map(function (p, i) { return (i ? 'L' : 'M') + p[0].toFixed(2) + ' ' + (-p[1]).toFixed(2); }).join(''));
            path.setAttribute('fill', 'none');
            path.setAttribute('stroke', ink[l.as.ink]);
            path.setAttribute('stroke-width', (l.as.wide * (l.as.ink === 'k' ? 1.1 : 1)).toFixed(3));
            path.setAttribute('stroke-linecap', 'round');
            path.setAttribute('stroke-linejoin', 'round');
            svg.appendChild(path);
          });
        });
        return svg;
      }
    };
    return me;
  }
  /* ---- AN OUTLINE FOR EVERY STYLE ----
   * The owner, Dec 26, of Blooby's: "will the outline be available for all
   * fonts?", and "Yes" to the picture of it. Under Thickness, where his is:
   * None first, where everybody starts, then the pen's own colours and picker;
   * and, once there is a colour, a thickness of its own.
   * A WORD IS WRITTEN TWICE: in the outline's colour, as wide as its line and
   * the outline on both sides of it, and then in the pen's over that. A word at
   * a time, so letters that join or touch have one outline round them all and
   * none across; and a replay shows the sign painter at it. */
  function rimWide() {      // its own width until it is moved: with the line's, and never so wide that small letters fill in
    return state.rim.line ? Math.min(20, state.rim.line) : Math.max(1, Math.round(Math.min(1.5 + T.thickness() * 0.3, 0.08 * tall())));
  }
  function rim(per) {       // what makePlan is handed, or null (Blooby's have their own, and it lets this be): `per`, the same for letters drawn at another height
    if (!state.rim.edge) return null;
    var wide = rimWide() * (per || 1);
    return { color: state.rim.edge, wide: wide, lay: function (strokes, size, color) {
      var out = [], later = 0, i = 0, j, k, run, took;
      function put(s, c, broad, more) {
        var l = s.map(function (p) { return { x: p.x, y: p.y, t: p.t + later, w: (size * p.w + more) / broad }; });
        l.own = { color: c, size: broad };
        out.push(l);
      }
      for (; i < strokes.length; i = j) {
        for (j = i; j < strokes.length && strokes[j].word === strokes[i].word; j++);
        run = strokes.slice(i, j);
        took = 160 - run[0][0].t;                                    // (a breath, and over it again)
        for (k = 0; k < run.length; k++) took = Math.max(took, 160 - run[0][0].t + run[k][run[k].length - 1].t);
        run.forEach(function (s) { put(s, state.rim.edge, size + 2 * wide, 2 * wide); });
        later += took;
        run.forEach(function (s) { put(s, color, size, 0); });
      }
      return out;
    } };
  }
  function inked(line, ink, wide) { line.as = { ink: ink, wide: wide }; return line; }
  function moved(lines, dx) {
    return lines.map(function (l) { return inked(l.map(function (p) { return [p[0] + dx, p[1], p[2], p[3]]; }), l.as.ink, l.as.wide); });
  }
  // Print's letter, dressed as his are: his ink laid broad, and the marker over it.
  function dressed(gl) {
    if (!gl) return null;
    var out = ['k', 'f'].map(function (ink) { return gl.lines.map(function (l) { return inked(l.slice(), ink, ink === 'k' ? 0.27 : 0.165); }); });
    return { lines: out[0].concat(out[1]), adv: gl.adv + 0.16, timed: false };
  }

  /* ---- The outline's place: the Thickness tile ----
   * With Blooby's letters the tile is his Outline's, and says so: the slider,
   * and under it the colour, Auto first and then the pen's own palette and
   * picker (lib/palette.js), as they stand in the pen's drawer. With any other
   * style it is the line's Thickness, and under it the same colours for an
   * outline, None first; a colour picked, the outline's own thickness. */
  var row = null;
  function mine() { return T.styleNow() === 'blooby' && files.blooby ? state.his : state.rim; }
  /* Its slider comes with a colour and goes with None, as a tile's comes and
     goes: it unfolds, and the page glides to show it; it folds, and the page is
     held and glides back (lib/drawerdetent.js). With the tile shut, at once. */
  function unfold(r, on) {
    var els = T.els(), D = window.SkriblDrawerDetent, seen = T.tile() === 'weight' && row.getClientRects().length > 0, moves = seen && !T.still() && !!r.animate;
    if (!!r._on === on) return;
    r._on = on;
    clearTimeout(r._t);
    if (r.getAnimations) r.getAnimations().forEach(function (a) { a.cancel(); });
    if (on) {
      r.hidden = false;
      if (moves) r.animate([{ opacity: 0, transform: 'scaleY(.92)' }, { opacity: 1, transform: 'none' }], { duration: 220, easing: 'cubic-bezier(.2, .8, .2, 1)' });
      if (seen) els.sheet.dispatchEvent(new CustomEvent('drawtile', { detail: { open: 'weight', el: row.parentNode, keep: els.place.hidden ? null : els.place } }));
      return;
    }
    if (!moves) { r.hidden = true; return; }
    var a = r.animate([{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'scaleY(.94)' }], { duration: 180, easing: 'ease-in', fill: 'forwards' });
    var gone = function () { r.hidden = true; a.cancel(); };
    r._t = setTimeout(function () { if (D && D.shrinkGently) D.shrinkGently(els.sheet, gone); else gone(); }, 200);
  }
  function sync() {
    var els = T.els(), panel = els && els.tiles && els.tiles.querySelector('.dp-panel[data-dp="weight"]');
    if (!panel) return;
    var his = T.styleNow() === 'blooby' && !!files.blooby, name = els.tiles.querySelector('.dp-tile[data-dp="weight"] .dp-k');
    if (name) name.textContent = his ? 'Outline' : 'Thickness';
    if (!row) {
      row = document.createElement('div');
      row.className = 'tx-outline';
      row.id = ID + 'Outline';
      row.setAttribute('role', 'group');
      row.setAttribute('aria-labelledby', ID + 'OutlineLabel');
      row.innerHTML = '<div class="tx-row"><span class="tx-k" id="' + ID + 'OutlineLabel">Outline color</span><button type="button" class="tx-auto" id="' + ID + 'Auto">Auto</button></div>'
        + '<div class="color-group tx-inks" id="' + ID + 'Inks"><span class="color-custom-wrap" title="Custom color"><span class="color-dot color-custom" id="' + ID + 'InkDot"></span>'
        + '<input type="color" id="' + ID + 'Ink" value="#1f1b2e" aria-label="Custom outline color"></span></div>'
        + '<div class="tx-dials" id="' + ID + 'RimRow" hidden><div class="tx-row"><span class="tx-k tx-k2"><label for="' + ID + 'Rim">Thickness</label><span class="tx-hint" id="' + ID + 'RimHint">of the outline</span></span>'
        + '<span class="tx-ctl"><input type="range" class="slider" id="' + ID + 'Rim" min="1" max="20" step="1" value="4" aria-describedby="' + ID + 'RimHint"></span><output class="tx-val" id="' + ID + 'RimOut" for="' + ID + 'Rim"></output></div></div>';
      panel.appendChild(row);
      var pick = function (hex) { mine().edge = hex; T.keepPrefs(); T.refresh(); };
      row.querySelector('#' + ID + 'Rim').addEventListener('input', function () { state.rim.line = parseInt(this.value, 10); T.keepPrefs(); T.refresh(); });
      if (window.addSliderNudgers) window.addSliderNudgers(row.querySelector('#' + ID + 'Rim'), { step: 1 });
      row.querySelector('#' + ID + 'Auto').addEventListener('click', function () { pick(null); });
      row.querySelector('#' + ID + 'Ink').addEventListener('input', function () { pick(this.value); });
      if (window.SkriblPalette) window.SkriblPalette.mount(row.querySelector('#' + ID + 'Inks'), { onPick: pick });
      if (window.SkriblFlower) window.SkriblFlower.dress(row.parentNode);
    }
    var edge = (mine().edge || '').toLowerCase(), known = false, r = row.querySelector('#' + ID + 'Rim');
    row.querySelector('#' + ID + 'Auto').textContent = his ? 'Auto' : 'None';
    row.querySelector('#' + ID + 'Auto').setAttribute('aria-pressed', String(!edge));
    r.value = String(rimWide());
    r.setAttribute('aria-valuetext', rimWide() + ' pixels');
    row.querySelector('#' + ID + 'RimOut').textContent = rimWide() + 'px';
    unfold(row.querySelector('#' + ID + 'RimRow'), !his && !!edge);
    Array.prototype.forEach.call(row.querySelectorAll('.color-dot[data-color]'), function (b) {
      var on = b.dataset.color.toLowerCase() === edge;
      known = known || on;
      b.classList.toggle('active', on);
      b.setAttribute('aria-pressed', String(on));
    });
    row.querySelector('#' + ID + 'InkDot').classList.toggle('active', !!edge && !known);
    row.querySelector('#' + ID + 'Ink').value = edge || DARK;        // (the picker opens on the colour he has)
  }

  /* ---- The words kept in sight ----
   * An open tile makes the drawer taller, and the page slides up to show it:
   * big words went up over the header, and his outline's colour was chosen on
   * a word nobody could see. While a tile is open they stand below the header
   * and above the tools, as far as there is room, gliding there and back; where
   * they will be WRITTEN is where they were put, and does not change. Off the
   * drawing's foot (on Flip, over its pages) they bring a piece of its paper
   * with them; over the drawing they are seen on it, as ever. */
  var leaning = 0;
  function peek(words) {
    var e = T.editor(), els = T.els(), to = 0;
    if (words && T.tile() && e && e.dock && !els.sheet.classList.contains('typing')) {
      var D = window.SkriblDrawerDetent, lid = (D && D.stuckBottom ? D.stuckBottom() : 0) + 34;    // (room for "Drag to move")
      to = Math.min(Math.max(0, lid - words.top), Math.max(0, e.dock().getBoundingClientRect().top - 10 - words.bottom));
    }
    if (to === leaning) return false;
    leaning = T.still() || !words || Math.abs(to - leaning) < 0.5 ? to : leaning + (to - leaning) * 0.24;
    els.place.style.background = leaning && to && words && words.bottom + to > words.foot + 8 ? e.paper() : '';
    return true;
  }

  function hold(px) {
    leaning = Math.abs(px) < 1 ? 0 : px;
    if (leaning < 8) T.els().place.style.background = '';
    return !!leaning;
  }

  return { paint: paintTiles, font: font, sync: sync, peek: peek, hold: hold, rim: rim, lean: function () { return leaning; } };
  };
})();
