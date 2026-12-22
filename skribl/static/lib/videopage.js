/* YOUR VIDEO: the page of the Export sheet a video is seen on before it is made.
 *
 * The owner's "all yes", Dec 22, about 3:00 PM, to the video's mock and its four
 * picks (DECISIONS.md, "The video, mocked"): FOUR SHAPES (as drawn, tall, wide,
 * square) with the drawing's own paper carried on round it, the drawing sized
 * and dragged in its frame; 1080 THE SHORT WAY EVERY TIME, drawn again at that
 * size; SEE IT FIRST, playing with its song, then Make the video; and ITS NAME
 * AT THE START, the song's and the artist's in their own hand, off until turned
 * on.
 *
 * WHAT IS HERE is what an editor's own frames do not change: the shapes and
 * where the drawing sits in one; the name, written; how it ends; and the page
 * itself. What paints a frame is the editor's (editor_video.js, the Pad's
 * film), and it paints the page and the file alike, so what is seen is what is
 * saved. Loaded when Video is first tapped (SKRIBL_VENDOR.video), never before.
 *
 *   SkriblVideo.sizeOf(shape, w, h)   the frame in dots for a w by h drawing:
 *                                     1080 the short way, 1920 the long way at
 *                                     the most (an H.264 encoder's level 4.0)
 *   SkriblVideo.place(w, h, W, H, look)  { k, x, y }: dots to a unit of the
 *                                     drawing, and its top left in the frame.
 *                                     look = { shape, size, x, y, name, plan }
 *   SkriblVideo.write(name, by, secs) a Promise of the two names as strokes
 *   SkriblVideo.title(ctx, W, H, plan, sec, inks)
 *   SkriblVideo.ending(ctx, W, H, ms, { credit, picture, paper, foot })
 *   SkriblVideo.page(hooks)           the page: { open, close, making }
 *
 * IN TALL THE NAME AND THE CREDIT SIT UNDER THE DRAWING, not at the frame's
 * foot, where the apps that show a tall video lay their own words and buttons.
 */
(function (global) {
  'use strict';

  var doc = global.document, SHORT = 1080, LONG = 1920;
  var SHAPES = { tall: [9, 16], wide: [16, 9], square: [1, 1] };
  function even(n) { return Math.max(2, Math.round(n / 2) * 2); }
  function sizeOf(shape, w, h) {
    var r = SHAPES[shape] || [w, h], k = Math.min(SHORT / Math.min(r[0], r[1]), LONG / Math.max(r[0], r[1]));
    return [even(r[0] * k), even(r[1] * k)];
  }
  function place(w, h, W, H, look) {
    var k = Math.min(W / w, H / h) * (look.size || 1);
    return { k: k, x: (W - w * k) / 2 + (look.x || 0) * W, y: (H - h * k) / 2 + (look.y || 0) * H };
  }
  // How far into Tall a frame is, 0 to 1 (between, while it glides there).
  function tallness(W, H) { return Math.max(0, Math.min(1, (H / W - 1.34) / 0.4)); }

  /* ---- its name, in the artist's hand (lib/textwrite.js: their own letters
   * where they have drawn them, Skribl's where they have not) ---- */
  function write(name, by, secs) {
    var T = global.SkriblText;
    if (!T) return Promise.resolve(null);
    return Promise.all([T.load('yours'), T.load('skribl'), T.load('print')]).then(function (f) {
      var font = f[0] || f[1] || f[2], out = [], ms = 0, wide = 0;
      if (!font) return null;
      function row(text, k, foot) {
        var p = text && T.makePlan({ text: text, size: 0.1, speed: 1, font: font, print: f[2], canvas: { width: 1e6, height: 1000 }, pen: { size: 4, color: '#000' } }), left = Infinity;
        if (!p || !p.strokes.length) return;
        p.strokes.forEach(function (l) { l.forEach(function (q) { left = Math.min(left, q.x); }); });
        p.strokes.forEach(function (l) {
          out.push(l.map(function (q) { wide = Math.max(wide, (q.x - left) / p.cap * k); return [(q.x - left) / p.cap * k, (q.y / p.cap - 0.34) * k - foot, ms + q.t, q.size / 4]; }));
        });
        ms += p.ms + 300;
      }
      row(name, 1, by ? 1.12 : 0);
      row(by, 0.62, 0);
      if (!out.length) return null;
      var pace = Math.max(1, ms - 300) / 1000 / secs;
      out.forEach(function (l) { l.forEach(function (q) { q[2] = q[2] / 1000 / pace; }); });
      return { lines: out, width: wide, from: 0.3, gone: 0.3 + 2.1 * secs };
    });
  }
  // Low on the left, for the first of it, as music videos have always done it.
  function title(x, W, H, plan, sec, inks) {
    var s = sec - plan.from, a = s < 0 ? 0 : s < plan.gone ? 1 : 1 - (s - plan.gone) / 0.5;
    if (a <= 0) return;
    var short = Math.min(W, H), m = 0.062 * short, cap = Math.min(0.068 * short, (W - 2 * m) / Math.max(1, plan.width)), i;
    x.save();
    x.globalAlpha = a;
    x.setTransform(cap, 0, 0, cap, m, H - m - tallness(W, H) * 0.155 * H);
    x.lineCap = x.lineJoin = 'round';
    // Twice: an edge of the paper first, so it reads over a line or a photo.
    [inks.paper, inks.ink].forEach(function (c, over) {
      x.strokeStyle = x.fillStyle = c;
      plan.lines.forEach(function (l) {
        if (l[0][2] > s) return;
        var w = 0.085 * l[0][3] + (over ? 0 : 0.13), p, q, u;
        x.lineWidth = w;
        x.beginPath(); x.arc(l[0][0], l[0][1], w * (over ? 0.6 : 0.5), 0, 7); x.fill();
        x.beginPath(); x.moveTo(l[0][0], l[0][1]);
        for (i = 1; i < l.length; i++) {
          p = l[i - 1]; q = l[i];
          if (q[2] > s) { u = (s - p[2]) / Math.max(1e-6, q[2] - p[2]); x.lineTo(p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u); break; }
          x.lineTo(q[0], q[1]);
        }
        x.stroke();
      });
    });
    x.restore();
  }

  /* ---- how it ends (lib/exportcredit.js): the drawing settles smaller and the
   * credit comes in under it. In Tall there is room under the drawing already,
   * so it stays as it is and the credit comes in there; where the drawing has
   * been put over that room it settles as ever, the credit clear of the foot. */
  var strip = null;
  function ending(x, W, H, ms, o) {
    var C = global.SkriblCredit;
    if (H / W < 1.5) { C.paint(x, W, H, ms, o); return; }
    var k = W / 816, h = Math.round(W * 0.75), cut = Math.round(62 * k), clear = o.foot <= 0.745 * H, y = Math.round((clear ? 0.775 : 0.8) * H);
    if (clear) { x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.drawImage(o.picture, 0, 0); }
    else C.paint(x, W, H, ms, { credit: null, picture: o.picture, paper: o.paper });
    strip = strip || doc.createElement('canvas');
    if (strip.width !== W || strip.height !== h) { strip.width = W; strip.height = h; }
    C.paint(strip.getContext('2d'), W, h, ms, { credit: o.credit, picture: null, paper: o.paper });
    if (ms > 200) x.drawImage(strip, 0, h - Math.round(56 * k) - cut / 2, W, cut, 0, y - cut / 2, W, cut);
  }

  /* ---- the page ---- */
  var KEEP = 'skribl.video';   // the shape, the name's switch and whose it is, for the next one; the words are the drawing's
  function kept() { try { return JSON.parse(localStorage.getItem(KEEP) || '{}') || {}; } catch (e) { return {}; } }
  function mmss(ms) { var s = Math.floor(ms / 1000 + 1e-3); return Math.floor(s / 60) + ':' + (s % 60 < 10 ? '0' : '') + s % 60; }
  function ease(u) { return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; }

  /* h: { drawing() its size, { width, height }; film(canvas, W, H, look) a
   *      Promise of what paints it, { total, show(ms), look(l), size(W, H),
   *      sharpen(), drop() }; play(ms, film) the sound from there, its clock
   *      handed back; hush(); names() [the song's, the artist's]; song() is
   *      there one; beat() a bar's seconds, or 0; make(look, W, H); sheet; back() } */
  function page(h) {
    var $ = function (i) { return doc.getElementById(i); };
    var root = $('videoPage'), stage = $('videoStage'), cv = $('videoCanvas'), seek = $('videoSeek'), size = $('videoSize');
    var look = null, film = null, box = [0, 0], glide = null, raf = 0, clock = null, t = 0, rest = true, held = false, turn = 0, busy = false, settle = 0;
    var shapes = Array.prototype.slice.call(root.querySelectorAll('[data-shape]')), w1 = $('videoWords'), w2 = $('videoBy'), sw = $('videoName');
    var still = global.matchMedia('(prefers-reduced-motion: reduce)');

    function frame() { var d = h.drawing(); return sizeOf(look.shape, d.width, d.height); }
    function boxOf() { var f = frame(), k = Math.min(stage.clientWidth / f[0], stage.clientHeight / f[1]); return [f[0] * k, f[1] * k]; }
    function dots(n) { return Math.max(2, Math.round(n * Math.min(3, global.devicePixelRatio || 1))); }
    function ask() { if (!raf) raf = global.requestAnimationFrame(tick); }
    function tick(now) {
      raf = 0;
      if (!film) return;
      if (clock) { t = clock(); if (t >= film.total) { stop(); rest = true; t = 0; } else ask(); }
      if (glide) {
        var u = Math.min(1, Math.max(0, (now - glide.at) / 420)), e = ease(u), b = boxOf(), mix = function (p, q) { return p + (q - p) * e; };
        box = [mix(glide.box[0], b[0]), mix(glide.box[1], b[1])];
        film.look(Object.assign({}, look, { size: mix(glide.look.size, look.size), x: mix(glide.look.x, look.x), y: mix(glide.look.y, look.y) }));
        if (u >= 1) { glide = null; film.look(look); sharp(); } else ask();
      }
      paint();
    }
    function paint() {
      cv.style.width = box[0] + 'px'; cv.style.height = box[1] + 'px';
      film.size(dots(box[0]), dots(box[1]));
      film.show(rest ? film.done : t);
      var v = rest ? 0 : t;
      if (!held) seek.value = v / film.total * 1000;
      seek.style.setProperty('--slider-fill', v / film.total * 100 + '%');
      seek.setAttribute('aria-valuetext', mmss(v) + ' of ' + mmss(film.total));
      $('videoNow').textContent = mmss(v);
    }
    // The drawing's own layer again at the size it is shown, once a change has settled.
    function sharp() { global.clearTimeout(settle); settle = global.setTimeout(function () { if (film) { film.sharpen(); ask(); } }, 90); }
    function play() { if (busy || !film) return; if (rest || t >= film.total - 100) t = 0; rest = false; clock = h.play(t, film); root.classList.add('is-playing'); cv.setAttribute('aria-label', 'Pause'); ask(); }
    function stop() { if (clock) t = Math.min(clock(), film ? film.total : 0); clock = null; h.hush(); root.classList.remove('is-playing'); cv.setAttribute('aria-label', 'Play your video'); ask(); }
    function says() {
      var f = frame(), z = Math.round(look.size * 100);
      shapes.forEach(function (b) { var on = b.getAttribute('data-shape') === look.shape; b.classList.toggle('active', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); });
      size.value = z; size.style.setProperty('--slider-fill', (z - 100) / 2 + '%'); $('videoSizeVal').textContent = z + '%';
      sw.classList.toggle('on', look.name); sw.setAttribute('aria-checked', look.name ? 'true' : 'false'); $('videoNames').hidden = !look.name;
      cv.classList.toggle('is-free', look.shape !== 'drawn' || z > 100);
      if (film) $('videoFoot').textContent = mmss(film.total) + ' \u00b7 ' + f[0] + ' \u00d7 ' + f[1] + (h.song() ? ' \u00b7 with its song' : '');
      if (film) $('videoAll').textContent = mmss(film.total);
    }
    function change(set) {
      var was = { box: box.slice(), look: { size: look.size, x: look.x, y: look.y }, at: global.performance.now() };
      set(); says();
      try { localStorage.setItem(KEEP, JSON.stringify({ shape: look.shape, name: look.name, by: w2.value })); } catch (e) {}
      if (still.matches || !box[0]) { glide = null; box = boxOf(); film.look(look); sharp(); } else glide = was;
      ask();
    }
    function sized(z) { look.size = Math.max(1, Math.min(3, z)); if (look.size === 1 && look.shape === 'drawn') look.x = look.y = 0; says(); if (film) film.look(look); sharp(); ask(); }
    // The two names as they stand, written: across two bars of its song, or four seconds.
    function words() {
      var bar = h.beat(), all = film ? film.total / 1000 : 20, secs = Math.min(bar ? bar * (bar > 2.6 ? 1 : 2) : 4, all * 0.22), mine = ++turn;
      return write(w1.value.trim(), w2.value.trim(), secs).then(function (p) { if (mine !== turn || !look) return; look.plan = p; if (film) film.look(look); ask(); });
    }

    shapes.forEach(function (b) { b.addEventListener('click', function () { if (b.getAttribute('data-shape') !== look.shape) change(function () { look.shape = b.getAttribute('data-shape'); look.x = look.y = 0; }); }); });
    size.addEventListener('input', function () { sized(size.value / 100); });
    sw.addEventListener('click', function () {
      look.name = !look.name; change(function () {});
      if (look.name) words().then(function () { if (look && look.name) { stop(); t = 0; rest = false; play(); } });   // it writes itself, there and then
    });
    [w1, w2].forEach(function (i) { i.addEventListener('input', function () { words().then(function () { if (!clock && look && look.plan) { rest = false; t = (look.plan.from + look.plan.gone * 0.6) * 1000; ask(); } }); try { localStorage.setItem(KEEP, JSON.stringify({ shape: look.shape, name: look.name, by: w2.value })); } catch (e) {} }); });
    var on = false;
    seek.addEventListener('input', function () { if (!held) { on = !!clock; held = true; if (on) stop(); } rest = false; if (film) t = Math.min(film.total - 1, seek.value / 1000 * film.total); ask(); });
    seek.addEventListener('change', function () { held = false; if (on) play(); on = false; });
    $('videoBack').addEventListener('click', function () { if (busy) h.cancel(); h.back(); });
    $('videoMake').addEventListener('click', function () { if (!film || busy) return; stop(); busy = true; root.classList.add('is-making'); h.make(look, frame()); });

    /* A tap plays it; a drag moves the drawing in its frame; two fingers size it. */
    var fingers = {}, n = 0, moved = false, pinch = null;
    function two() { var k = Object.keys(fingers), a = fingers[k[0]], b = fingers[k[1]]; return Math.hypot(a[0] - b[0], a[1] - b[1]) || 1; }
    cv.addEventListener('pointerdown', function (e) { if (busy) return; if (!fingers[e.pointerId]) n++; fingers[e.pointerId] = [e.clientX, e.clientY]; try { cv.setPointerCapture(e.pointerId); } catch (q) {} if (n === 1) moved = false; if (n === 2) { pinch = { d: two(), z: look.size }; moved = true; } });
    cv.addEventListener('pointermove', function (e) {
      var w = fingers[e.pointerId], dx, dy;
      if (!w) return;
      dx = e.clientX - w[0]; dy = e.clientY - w[1];
      if (pinch && n === 2) { fingers[e.pointerId] = [e.clientX, e.clientY]; sized(Math.round(pinch.z * two() / pinch.d * 100) / 100); return; }
      if (!moved && Math.hypot(dx, dy) < 6) return;
      moved = true;   // a drag is never a tap, with nowhere to go either
      if (!cv.classList.contains('is-free')) return;
      fingers[e.pointerId] = [e.clientX, e.clientY];
      nudge(dx / box[0], dy / box[1]);
    });
    function nudge(dx, dy) { look.x = Math.max(-0.5, Math.min(0.5, look.x + dx)); look.y = Math.max(-0.5, Math.min(0.5, look.y + dy)); if (film) film.look(look); ask(); }
    function up(e) { if (!fingers[e.pointerId]) return; delete fingers[e.pointerId]; n--; if (n < 2) pinch = null; }
    cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
    cv.addEventListener('click', function () { if (moved) { moved = false; return; } if (clock) stop(); else play(); });   // the click, not the lift: Safari lets sound begin from it
    // A drawing being placed is not the sheet being swiped away (lib/sheetswipe.js, which listens above).
    cv.addEventListener('touchstart', function (e) { if (cv.classList.contains('is-free') || e.touches.length > 1) e.stopPropagation(); }, { passive: true });
    cv.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); if (clock) stop(); else play(); return; }
      var k = { ArrowLeft: [-0.02, 0], ArrowRight: [0.02, 0], ArrowUp: [0, -0.02], ArrowDown: [0, 0.02] }[e.key];
      if (k && cv.classList.contains('is-free')) { e.preventDefault(); nudge(k[0], k[1]); }
    });
    if (global.addSliderNudgers) global.addSliderNudgers(size, { step: 5 });
    if (global.ResizeObserver) new global.ResizeObserver(function () { if (film && !glide) { box = boxOf(); sharp(); ask(); } }).observe(stage);

    return {
      open: function () {
        var k = kept(), said = h.names();
        look = { shape: SHAPES[k.shape] ? k.shape : 'drawn', size: 1, x: 0, y: 0, name: k.name === true, plan: null };
        w1.value = said[0] || ''; w2.value = k.by != null ? k.by : said[1] || '';
        busy = false; rest = true; t = 0; glide = null; root.hidden = false; root.classList.remove('is-playing', 'is-making'); h.sheet.classList.add('is-video');
        says(); box = boxOf(); cv.style.width = box[0] + 'px'; cv.style.height = box[1] + 'px';
        var mine = ++turn;
        return h.film(cv, dots(box[0]), dots(box[1]), look).then(function (f) {
          if (mine !== turn || !look) { if (f) f.drop(); return; }
          film = f; says(); ask(); return look.name ? words() : null;
        });
      },
      close: function () { turn++; if (look) stop(); global.clearTimeout(settle); if (raf) global.cancelAnimationFrame(raf); raf = 0; if (film) film.drop(); film = look = null; root.hidden = true; h.sheet.classList.remove('is-video'); },
      isOpen: function () { return !root.hidden; },
      hush: function () { if (look) stop(); },
      made: function () { busy = false; root.classList.remove('is-making'); }
    };
  }

  global.SkriblVideo = { sizeOf: sizeOf, place: place, write: write, title: title, ending: ending, page: page };
})(window);
