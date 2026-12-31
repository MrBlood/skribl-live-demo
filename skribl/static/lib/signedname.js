/* A MAKER'S NAME, WHERE A POST HAS ONE IN PLACE OF ITS PAPER'S TWO TABS (the signature: the owner's pick of twenty-one ways, Dec 28).
 *
 * It stands on the drawing, in its corner, the pen's own stroke under it (_skribl_inline_player.html skribl_name, signed.css). Touched, the drawing's own
 * lines become its words (lib/inklift.js); touched again they go back, and touched on the way they turn round where they are. The words, their player and
 * their line are lib/twosides.js's, which asks this for what its two tabs do otherwise. A host that gives no name has the tabs, and never loads this.
 *
 * THE NAME IS THE LAST THING THE PEN DOES: while a drawing draws itself nobody has signed it yet. As it ends it is signed, and where somebody stops it on
 * the way it is there too. A Flip goes round and has no end, so it is always signed. A wrapped one gives nothing away until it is opened.
 *
 * THAT THERE IS MORE IS SAID BY THE INK, once: a drawing watched to its end is signed, and the first of its lines lift a little and lie down again.
 *
 *   SkriblSignedName.on(o) -> { dress(), place(), ready(), turn(side, landed), flying(), watch() }
 *       o.el, o.me, o.name    the drawing's box, its player, the name
 *       o.side()              which side is up: 0 the drawing, 1 its words; o.busy(), whether it is being turned over
 *       o.box()               its paper's size and place as they are laid out, where that is not what is seen (lib/postname.js)
 *       o.words()             lib/twosides.js's own of the words, once they are laid: { box, view, laid, as }
 *       o.bring()             a promise of them laid, whoever asked first
 *   `skribl:name` to the name, { d, box, wide, high }: another in its place, as somebody signs it
 *   dress() -> [r, g, b], the paper's ground; place() puts it where it stands (data-place, "across down" of the room it has: 0 its own edge on the
 *                             paper's, 1 on the other; none, the bottom right), and free() -> [left, top, across, down], that room, in px; ready() a promise that the drawing's lines are here, or have had their time
 *   comes(words) -> a promise of them, once the way they come is here too; laid(L) writes them in its ink, and says which; both before they are laid
 *   small(way, as, wide) -> a promise of a canvas: the words `as` they are written coming that way, at the one moment that says it best
 *   turn(side, landed)        asks for a side, on the way or not; landed(side) once it is there
 */
(function (global) {
  'use strict';
  var doc = global.document, NS = 'http://www.w3.org/2000/svg';
  var still = global.matchMedia ? global.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  // (A still is the drawing's card, this wide in the units inlineplayer.js fitPoster says its corner in.)
  var CARD = 1200;
  // Its two inks: violet, and a pale one for what is dark. READS is WCAG's own measure for words, as painted.
  var VIOLET = [93, 60, 224], PALE = [217, 204, 255], READS = 4.5;
  // How wide a capital is of the paper, never too small to read nor big enough to shout; and at most how much of the paper a long name has.
  var CAP = 73.44, SHARE = 0.0445, LEAST = 14.5, MOST = 26, WIDE = 0.46;
  // The least that says how long a drawing took, and its margins ("7 min": inlineplayer.js fitSays); and how long a drawing's own lines are waited for.
  var PILL = 114, LINES_WAIT = 2600;

  function lum(c) { return [0.2126, 0.7152, 0.0722].reduce(function (t, w, i) { var v = c[i] / 255; return t + w * (v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4)); }, 0); }
  function ratio(a, b) { a = lum(a); b = lum(b); return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05); }
  function css(c) { return 'rgb(' + c.map(Math.round).join(', ') + ')'; }
  function rgb(s) {
    var h = /^#([\da-f]{2})([\da-f]{2})([\da-f]{2})$/i.exec(s || ''), m = !h && /(\d+)\D+(\d+)\D+(\d+)/.exec(s || '');
    return h ? [1, 2, 3].map(function (i) { return parseInt(h[i], 16); }) : m ? [+m[1], +m[2], +m[3]] : [246, 242, 234];
  }
  function mix(a, b, s) { return a.map(function (v, i) { return v + (b[i] - v) * s; }); }

  function on(o) {
    var el = o.el, me = o.me, name = o.name, I = global.SkriblInkLift, svg = name.querySelector('svg');
    var said = name.getAttribute('data-say') || '';
    var paper = null, away = false, room = -1, worded = 0, lies = null, lift = null, going = false, stirred = false, stage = null, stood = '', had = null, way = null;

    /* ---- Its ink ---- */
    function dress() { paper = rgb(name.getAttribute('data-ground') || global.getComputedStyle(el).backgroundColor); shade(); return paper; }
    /* VIOLET, OR A PALE ONE ON WHAT IS DARK, whichever is the plainer on what it stands on; and each of its lines lies on a wider one of that ground, taken
       only as far from its ink as it needs to read, so grass or a table's grain stops short of it, as it does of a painter's. On bare paper nobody sees it. */
    function shade() {
      if (!paper) return;      // (a wrapped one's still can come before anybody has opened it: dress asks again)
      // (On a photo as light as it is dark either would do: the one it has is the one it keeps, until the other is plainly the better.)
      var g = lies || under() || paper, dark = ratio(PALE, g) > ratio(VIOLET, g) * (lies || had === null ? 1 : had ? 0.84 : 1.19), ink = dark ? PALE : VIOLET, to = dark ? [18, 14, 32] : ratio(VIOLET, paper) > READS ? paper : [255, 255, 255], s = 0, c = g;
      while (s < 1 && ratio(ink, c) < READS) c = mix(g, to, s += 0.1);
      if (!lies) had = dark;
      name.style.setProperty('--name-ink', css(ink)); name.style.setProperty('--name-edge', css(c));
    }
    /* WHAT THERE IS TO SEE OF THE DRAWING NOW: its size, its picture and where in it the drawing is (the still it rests on, or the player's canvas), and
       its lines, `upto` as many of their points as have been drawn. The link page says its own (lib/linksides.js). */
    function now() {
      if (me.now) return me.now();
      var p = me.parts(), z = p.size, rest = p.rest && p.still, d = rest && rest._d, k = d ? rest.naturalWidth / CARD : 0, H = global.SkriblHold;
      return { size: z && [z.w, z.h], strokes: p.page && p.page.strokes || [],
               picture: rest ? k ? { of: rest, x: d[0] * k, y: d[1] * k, w: d[2] * k, h: d[3] * k } : null : z && { of: p.ink, x: 0, y: 0, w: p.ink.width, h: p.ink.height },
               upto: p.rest ? 1 / 0 : p.flip ? H && H.drawOf(p.page) ? H.dueCount(p.page, p.flip.progress) : 1 / 0 : p.next ? p.next.i : 1 / 0 };
    }
    // Where the pen left the drawing: the end of its last line, in px of the paper, and its ink.
    function tip() { var q = now(), all = q.size ? lines(q, el.clientWidth) : [], l = all[all.length - 1], p = l && l.pts[l.pts.length - 1]; return p ? { x: p.x, y: p.y, ink: l.color } : null; }
    // What is under it: the middle one of all it covers, by its light.
    function under() {
      var p = now().picture, f, a, k, c, d, i, all = [];
      if (!p) return null;
      try {
        f = el.getBoundingClientRect(); a = name.getBoundingClientRect(); k = p.w / f.width;
        c = doc.createElement('canvas'); c.width = 24; c.height = 12; c = c.getContext('2d', { willReadFrequently: true });
        c.fillStyle = css(paper); c.fillRect(0, 0, 24, 12);
        c.drawImage(p.of, p.x + (a.left - f.left) * k, p.y + (a.top - f.top) * k, a.width * k, a.height * k, 0, 0, 24, 12);
        d = c.getImageData(0, 0, 24, 12).data;
        for (i = 0; i < d.length; i += 4) all.push([d[i], d[i + 1], d[i + 2]]);
        return all.map(function (q) { return [lum(q), q]; }).sort(function (x, y) { return x[0] - y[0]; })[all.length >> 1][1];
      } catch (e) { return null; }
    }

    /* ---- Where it stands ---- */
    // Its paper; `o.box`, where whoever has it knows better than what is seen (lib/postname.js: a sheet still on its way up).
    function box() { return o.box ? o.box() : el.getBoundingClientRect(); }
    // The room it has on it: from where, and how far, a hair of it left at each edge.
    function free(f) { f = box(); return [3, 2, f.width - name.offsetWidth - 6, f.height - name.offsetHeight - 4]; }
    function place() {
      var by = name.offsetParent, f = box(), s = name.style;
      if (!by || !f.width) return;
      var cap = Math.max(LEAST, Math.min(MOST, f.width * SHARE)) / CAP, w = name.getAttribute('data-wide') * cap, h = name.getAttribute('data-high') * cap;
      if (w > f.width * WIDE) { h *= f.width * WIDE / w; w = f.width * WIDE; }
      s.width = w.toFixed(1) + 'px'; s.height = h.toFixed(1) + 'px';
      var W = name.offsetWidth, H = name.offsetHeight, at = (name.getAttribute('data-place') || '1 1').split(' '), R = free(), x = R[0] + at[0] * R[2], y = R[1] + at[1] * R[3], r = by.getBoundingClientRect();
      s.left = (f.left + x - r.left - by.clientLeft + by.scrollLeft).toFixed(2) + 'px'; s.top = (f.top + y - r.top - by.clientTop + by.scrollTop).toFixed(2) + 'px';
      // What says how long it took to draw stands on that foot too: it steps to the end the name is not at, or over it where there is no room beside (signed.css).
      var low = y + H > f.height - 58, left = x + W / 2 < f.width / 2, has = low ? left ? x + W - 4 : f.width - x - 4 : 0;
      el.classList.toggle('name-left', low && left);
      el.classList.toggle('name-crowds', low && f.width - has < PILL);
      if (room !== has) el.style.setProperty('--name-room', (room = has).toFixed(1) + 'px');
      el.style.setProperty('--name-high', H + 'px');
      clear(y + H);
      if (stood !== (stood = [x, y, W, f.width].map(Math.round).join())) shade();      // (what it stands on is known once it stands there)
    }
    /* IN FULL SCREEN THE CONTROLS STAND OVER THE DRAWING'S FOOT, and so would the name under them: while they are up it stands on their heads, and as they
       step back (lib/chromefade.js) it goes down to its corner again. */
    function clear(foot) {
      var st = full(), bar = st && st.querySelector('.player-bar'), up = 0;
      if (st && st !== stage) { stage = st; new global.MutationObserver(place).observe(st, { attributes: true, attributeFilter: ['class'] }); }
      if (bar && !st.classList.contains('chrome-asleep') && bar.getClientRects().length)
        up = Math.min(0, (bar.querySelector('.player-progress:not([hidden])') || bar).getBoundingClientRect().top - 6 - (el.getBoundingClientRect().top + foot));
      name.style.transform = up ? 'translateY(' + up.toFixed(1) + 'px)' : '';
    }

    // What it has the whole screen of: a post's stage, or the paper of the page a link opens, which is the screen itself there.
    function full() {
      var st = el.classList.contains('is-immersive') && el.closest('.skribl-post-stage');
      return st || (el.classList.contains('is-immersive-page') || doc.fullscreenElement === el ? el : null);
    }
    // (Its words up as it takes the whole screen, gives it back, or is turned on its side there: what is under them is made again for where they are.)
    var wide = '', sky = null;
    function sized(st) { return st ? [st.clientWidth, st.clientHeight, el.clientWidth].join() : ''; }
    function again() {
      var st = full(), B = o.words(), q;
      if (!way || !way.over(1) || !worded || lift || going || !B || !B.laid || wide === (wide = sized(st))) return;
      nights(0); q = now(); nights(1);      // (the drawing as it is by day)
      if (sky && sky !== st) way.beyond(sky, css(paper), 0);
      trace(B, q.picture, lifter(B, q));
    }
    if (global.ResizeObserver) new global.ResizeObserver(again).observe(el);
    // (A link's page reads what stands round its paper off the paper: lib/smartfade.js.)
    var plain = null;
    function nights(k) { if (!me.now || !el.style || !way.over(1)) return; if (plain === null) plain = el.style.backgroundColor; el.style.backgroundColor = k ? css(way.over(1)) : plain; if (!k) plain = null; }

    /* ---- Signed ---- */
    function watch() {
      var is = el.classList.contains('is-playing') && !o.side(), s;
      if (is && el.classList.contains('goes-on')) { global.clearTimeout(beat); el.classList.remove('goes-on'); }      // (played again. Taken away where it is not there, a class is a change all the same, and this is asked at every one)
      if (is === away || me.state().kind === 'flip' && !away) return;
      away = is;
      name.classList.toggle('is-away', is);
      if (is) return;
      s = me.state();
      shade();
      if (s.elapsedMs < s.totalMs) return void write(360);
      ended();
    }
    // Each of its lines as long as its share of it, one after another, as it was written. (Stopped and started and stopped again, it is written anew.)
    var pens = [];
    function write(ms) {
      pens.forEach(function (a) { a.onfinish = null; a.cancel(); }); pens = [];
      var all = [].slice.call(svg.children).filter(function (e) { return e.nodeName === 'path'; }), far = all.map(function (e) { return e.getTotalLength(); }), sum = far.reduce(function (a, b) { return a + b; }, 0) || 1, t = 0;
      if (still.matches || !svg.animate) return;
      if (way && way.signs && ms > 400) { t = way.signs.lead; way.signs({ name: name, el: el, all: all, far: far, sum: sum, ms: ms, from: tip(), stays: el.classList.contains('goes-on'), dark: ratio(PALE, paper) > ratio(VIOLET, paper) }); }
      svg.firstElementChild.animate([{ opacity: 0 }, { opacity: 1 }], { duration: ms, delay: t, fill: 'backwards', easing: 'ease-in' });
      all.forEach(function (e, i) {
        var l = far[i] + 1, d = ms * far[i] / sum;
        e.style.strokeDasharray = l + ' ' + (l + 20);
        var a = e.animate([{ strokeDashoffset: l + 8 }, { strokeDashoffset: 0 }], { duration: Math.max(1, d), delay: t, fill: 'backwards' });
        a.onfinish = function () { e.style.strokeDasharray = ''; };
        pens.push(a); t += d;
      });
    }
    // At its end it is signed: by the way its words come, where that has a hand of its own, so they are waited for a moment if they are still on their way.
    function ended() {
      var late = way ? null : o.bring(), done = false;
      function sign() {
        if (done || el.classList.contains('is-playing')) return;
        done = true;
        if (way && way.goes && way.goes()) el.classList.add('goes-on');      // (what a host would raise over a finished drawing waits: it is not finished)
        name.classList.remove('is-away');
        write(900);
        if (el.classList.contains('goes-on')) onward(); else stir();
      }
      if (!late) return sign();
      name.classList.add('is-away');      // (it is written once it is known by what)
      late.then(sign, sign); global.setTimeout(sign, 700);
    }
    // ONE PERFORMANCE: the pen that signed it goes on to its words, once the finished drawing has been looked at.
    var beat = 0;
    function onward() {
      global.clearTimeout(beat);
      beat = global.setTimeout(function () {
        el.classList.remove('goes-on');
        if (!way || o.side() || o.busy() || away || el.classList.contains('is-playing') || !seen() || still.matches) return;
        o.go();
      }, (way.signs ? way.signs.lead : 0) + 900 + way.beat);
    }
    var stirring = null;
    function stir() {
      if (stirred || still.matches || !I) return;
      stirred = true;
      o.bring().then(function (B) {
        global.setTimeout(function () {
          if (!B || !B.laid || o.side() || o.busy() || away || el.classList.contains('is-playing') || !seen()) return;
          stirring = lifter(B, now());
          stirring.stir();
        }, 700);
      });
    }
    function seen() { var r = el.getBoundingClientRect(); return el.isConnected && r.bottom > 0 && r.top < global.innerHeight; }

    /* ---- One side becomes the other ---- */
    // The lines are the drawing's own: brought for the touch where it has not been watched, and not waited for for ever.
    function ready() { return !me.load ? Promise.resolve() : Promise.race([me.load(), new Promise(function (ok) { global.setTimeout(ok, LINES_WAIT); })]); }
    // Every line of ink, as big as its words' paper has it: no rubbing out, and no water, which has no edge to lift by.
    function lines(q, wide) {
      var out = [], s = null, n = Math.min(q.strokes.length, q.upto), k = q.size ? wide / q.size[0] : 1, i, p;
      for (i = 0; i < n; i++) {
        p = q.strokes[i];
        if (p.start || !i) { s = p.erase || p.pen === 'water' ? null : { color: p.color, grain: !!p.pen, pts: [] }; if (s) out.push(s); }
        if (s) s.pts.push(k === 1 ? p : { x: p.x * k, y: p.y * k, size: p.size * k });
      }
      return out;
    }
    // The name's own, where a drawing has none to give: the ink runs out of it.
    function own(size) {
      var f = el.getBoundingClientRect(), k = size[0] / f.width;
      return [].map.call(svg.querySelectorAll('svg > path'), function (e) {
        var m = e.getScreenCTM(), far = e.getTotalLength(), n = Math.max(2, Math.round(far / 6)), pts = [], i, p;
        for (i = 0; i <= n; i++) { p = e.getPointAtLength(far * i / n).matrixTransform(m); pts.push({ x: (p.x - f.left) * k, y: (p.y - f.top) * k, size: e.getAttribute('stroke-width') * m.a * k }); }
        return { color: css(ratio(PALE, paper) > ratio(VIOLET, paper) ? PALE : VIOLET), pts: pts };      // (as it is on bare paper, whatever it wore on a photo)
      });
    }
    /* HOW THE WORDS COME, where their maker picked another way than their own ink (skribl/bloobs.py COMES): its file is named on the name's own button, and
       comes with the words. One that does not come, on a weak signal, is nothing lost: they come as ink. */
    function find(which) {
      var src = which && (name.getAttribute('data-ways') || '').split(' ').reduce(function (m, s) { return m || s.indexOf('/' + which + '.js') > 0 && s; }, null), W = function () { return global.SkriblWays && global.SkriblWays[which] || null; };
      if (!src || W()) return Promise.resolve(src ? W() : null);
      return new Promise(function (ok) {
        function then() { ok(W()); }
        var e = doc.createElement('script');
        e.src = src; e.onload = e.onerror = then; doc.head.appendChild(e);
        global.setTimeout(then, LINES_WAIT);
      });
    }
    function comes(d) { return find(d && d.comes).then(function (w) { way = w; name.style.setProperty('--name-turns', w && w.turns ? w.turns + 'ms' : ''); return d; }); }
    // Written in its own ink, wherever they are drawn from here on; and what they lie on.
    function tint(w, L) { if (w && w.ink && L) { L.ink = w.ink; L.strokes.forEach(function (s) { s.color = w.ink; }); } return w && w.ink; }
    function laid(L) { return tint(way, L); }
    // A small picture of one of them at its own moment, `wide` px, to pick it by: this drawing, and these words.
    function small(which, as, wide) {
      return find(which).then(function (w) {
        var q = now(), L = global.SkriblBloobWatch.lay(as, 0.2);
        tint(w, L);
        return I.make({ way: w, wide: wide, size: L.page, ground: css(paper), picture: q.picture, lines: lines(q, L.page[0]), source: own, words: L, wrote: 1 / 0, pace: as.pace }).picture(w ? w.at : 0.5);
      });
    }
    // What a name lies on, once that is not the drawing: what their way has brought over it, or their paper.
    // (Asked at every frame, and where it stands is measured once for each.)
    var stands = [0, 1];
    function over(s) { var g = way && way.over(s, stands[0], stands[1], paper); return g === false ? null : way ? g || (s > 0.5 ? paper : null) : s > 0.14 ? paper : null; }
    function measured() { var f = (full() || el).getBoundingClientRect(), a = svg.getBoundingClientRect(); stands = [(a.top + a.bottom) / 2 - f.top, f.height]; }
    function lifter(B, q) {
      // (Held on their way to being written out, there are only so many words to fly, or to come back to.)
      var L = B.laid, page = B.view.firstElementChild, at = B.player.state();
      var st = full(), a = st && st.getBoundingClientRect(), b = st && (st === el ? B.box : el).getBoundingClientRect();
      if (way && st) sky = st;
      measured();
      return I.make({ way: way, beyond: way && st, span: st && [(a.top - b.top) / b.height, (a.bottom - b.top) / b.height], glass: st && [a.left - b.left, a.top - b.top, a.width, a.height], box: el, name: name, size: L.page, ground: css(paper), picture: q.picture, lines: lines(q, L.page[0]), source: own, words: L, wrote: at.elapsedMs > 0 && at.elapsedMs < at.totalMs ? at.elapsedMs : 1 / 0, top: page.clientWidth ? B.view.scrollTop * L.page[0] / page.clientWidth : 0, pace: B.as.pace,
        rate: way && way.paced && me.rate ? me.rate : null, on: function (s) { var g = over(s); if (g !== lies) { lies = g; shade(); } if (bar) bar(s); } });
    }
    // THE DRAWING STAYS UNDER ITS WORDS, a breath of itself; none is kept once it is back.
    function trace(B, picture, L) {
      var was = B.box.querySelector('.skribl-words-trace'), c;
      if (was) { was.remove(); was.width = was.height = 0; }
      if (!(picture || L) || !I || !B.laid) return;
      c = L ? L.rest() : I.breath(picture, B.laid.page, css(paper), el.clientWidth * Math.min(2, global.devicePixelRatio || 1));
      if (!c) return;
      c.className = 'skribl-words-trace'; if (c.alpha) c.style.opacity = c.alpha;
      B.box.insertBefore(c, B.box.firstChild);
    }
    /* ---- One bar for the drawing and its words (a way's own: lib/pen.js) ---- */
    var bar = null;
    function one(two, line) { if (bar || !way || !way.bar) return !!bar; bar = way.bar({ el: el, me: me, name: name, two: two, line: line, words: o.words().laid }); return !!bar; }
    // By hand: at a moment of the way between the two, and staying there; let go of, turn() goes on from it; and the drawing again, at once.
    function by(s, landed) {
      var B = o.words();
      if (!going) { going = true; el.classList.add('is-worded'); lift = lifter(B, now()); }
      turn.landed = landed;
      lift.hold(s);
    }
    function drop() { if (lift) lift.drop(); going = false; lift = null; worded = 0; lies = null; trace(o.words()); el.classList.remove('is-worded'); shade(); if (bar) bar(0); }
    function turn(k, landed) {
      var B = o.words(), q;
      function there(s) { if (way && s && lift) trace(B, null, lift); if (way) { wide = sized(full()); if (sky && (!s || !way.over(1))) { way.beyond(sky, css(paper), 0); sky = null; } nights(s); } going = false; lift = null; worded = s; lies = over(s); shade(); if (!s) { trace(B); el.classList.remove('is-worded'); } landed(s); }
      if (going) { if (lift) lift.to(k, there); return; }
      going = true;
      el.classList.add('is-worded');      // (what stands on the drawing alone, its play button, steps aside as they set out and is back once they are: signed.css)
      q = now();
      if (k && !way) trace(B, q.picture);      // (another way has something of its own under them, made of what it has come to)
      if (I && B.laid && !still.matches) {
        lift = stirring && stirring.flying() ? stirring : lifter(B, q);
        return lift.to(k, there);
      }
      // No motion wanted, or words whose writing was not kept: one gives way to the other where it stands.
      if (k && way && I && B.laid) trace(B, null, lifter(B, q));
      worded = k; lies = over(k); shade();
      if (!B.box.animate) return there(k);
      var a = B.box.animate([{ opacity: 1 - k }, { opacity: k }], { duration: 260, easing: 'ease', fill: 'forwards' });
      a.onfinish = function () { there(k); a.cancel(); };
    }

    // Each of its lines on a wider one of its own ground.
    function edged() {
      var edge = doc.createElementNS(NS, 'g');
      edge.setAttribute('class', 'edge');
      [].forEach.call(svg.children, function (e) { e = e.cloneNode(); e.setAttribute('stroke-width', +e.getAttribute('stroke-width') + 13); edge.appendChild(e); });
      svg.insertBefore(edge, svg.firstChild);
    }
    edged();
    // SIGNED WHILE ITS PAGE IS UP (a host says so: `skribl:name`, with what skribl_inline's `signed` is): it is this one from now on.
    name.addEventListener('skribl:name', function (e) {
      var m = e.detail;
      svg.textContent = ''; svg.setAttribute('viewBox', m.box);
      m.d.forEach(function (d) { var p = doc.createElementNS(NS, 'path'); p.setAttribute('d', d[0]); p.setAttribute('stroke-width', d[1]); svg.appendChild(p); });
      name.setAttribute('data-wide', m.wide); name.setAttribute('data-high', m.high);
      edged(); place(); shade();
    });
    if (me.load) name.addEventListener('pointerdown', function () { me.load(); }, { passive: true });
    var pic = el.querySelector('.skribl-inline-poster');
    if (pic) pic.addEventListener('load', shade);      // (a still that comes late is what it stands on, all the same)
    me.onphoto = shade;      // (...and so is the drawing's own photo, which is painted under it once it is unpacked, a drawing at its end by then or not)
    name.addEventListener('transitionend', function (e) { if (e.propertyName === 'transform') shade(); });      // (...and so is what is over the controls)

    // The drawing's side at once, and nothing flies: it is another drawing, or somebody has come back to it.
    function reset() { if (going) return; worded = 0; lies = null; if (o.words()) trace(o.words()); el.classList.remove('is-worded'); shade(); }
    // The ground of what is up, for whatever stands round it (lib/fullbar.js): the night's, from when it is one, on the way to it too.
    function ground(was) { return function () { var g = way && way.over(1); return g && lies === g ? css(g) : was.call(me); }; }
    return { goes: function () { return !!(way && way.goes && way.goes()); }, one: one, by: by, drop: drop, dress: dress, place: place, free: free, ground: ground, ready: ready, comes: comes, laid: laid, small: small, shade: shade, reset: reset, turn: turn, watch: watch, flying: function () { return !!lift; },
             say: function (k) { name.setAttribute('aria-label', k ? 'Back to the drawing' : 'Read what ' + (said || 'its maker') + ' wrote'); } };
  }

  global.SkriblSignedName = { on: on };
})(window);
