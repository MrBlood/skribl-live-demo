/* THEIR NAME ON THE POST SHEET'S PICTURE, in the corner it will have on the post, and touched, the drawing becomes its words there and goes back: what whoever
 * meets it will see, before it goes (FUTURE.md 6az; the signature). In place of the picture's two tabs, where a host gives the name of whoever is posting
 * (skribl/models.py signed_for). AND HOW THE WORDS COME, picked there: each way a small picture of this drawing and these words, and the one that is
 * pressed is shown on the big one. AND WHERE THE NAME STANDS (the owner's "All yes", Dec 29): it starts at the bottom right, or, where something is drawn
 * or written there, in the quietest corner; a finger slides it anywhere on the paper, and it stands there on the post.
 *
 * AND WHICH SIDE IS IN FRONT, where there are both (the owner's yes to its picture, Dec 31): a round button beside the picture turns the paper over, and the side
 * that is up then is the one people will meet first. It begins as the side that was begun first (the keeper's front). The words' side is the picture a post
 * rests on, where it is in front: what is under them, and they, as they will be.
 *
 *   SkriblPostName.on(o) -> { show(on), again(), said(), front(w), laid() }
 *       o.frame, o.img   the picture's frame, and it;  o.name   the name's own button (_skribl_post.html postNameTpl)
 *       o.keep()    the page's keeper of the words (_skribl_bloob_keep.html);  o.page()   the drawing as a post has it, its first page the one in the picture
 *       o.field     the row that asks how they come (#postComes);  o.over   the round button (#postOver), or none;  o.turned()  it has been pressed
 *   show(on)       the sheet is open, or something on it has changed: with words, and its picture there to put a name on
 *   again()        another side is in front now (who the words are for has changed): the paper turns to it;  said()  whether that can be asked has changed
 *   front(w)       the words as they stand in front, a canvas w px wide; null where they are not, or not here yet;  laid()  a promise of that, where they are
 */
(function (global) {
  'use strict';
  var doc = global.document;
  function on(o) {
    var frame = o.frame, img = o.img, name = o.name, field = o.field, box = doc.createElement('div'), W = global.SkriblBloobWatch, up = 0, want = 0, going = false, again = false, B = null, page = null, is = '', tiles = field ? [].slice.call(field.querySelectorAll('[data-comes]')) : [];
    box.className = 'post-words'; box.hidden = true; frame.appendChild(box);
    frame.parentNode.insertBefore(name, frame);
    frame.classList.add('is-signed');
    var me = {
      state: function () { return { state: 'idle', kind: 'flip', elapsedMs: 0, totalMs: 1 }; },
      now: function () {
        page = page || o.page();
        var s = page.canvasSize || {}, f = (page.frames || [])[0] || {};
        return { size: s.cssWidth ? [s.cssWidth, s.cssHeight] : null, strokes: f.strokes || [], upto: 1 / 0, picture: img.naturalWidth ? { of: img, x: 0, y: 0, w: img.naturalWidth, h: img.naturalHeight } : null };
      }
    };
    /* THE PICTURE AS IT IS LAID OUT, not as it is seen on its way: a desk's sheet comes up from 0.97 of its size (styles.css), and a name that measured itself
       by what was seen then was a little small and stood a little off, and stayed so (Dec 29): nothing watched changes its size as a scale goes. */
    function sizeNow() {
      var f = frame.getBoundingClientRect(), w = frame.offsetWidth, k = w ? f.width / w : 1, by = name.offsetParent, r = by ? by.getBoundingClientRect() : f;
      if (Math.abs(k - 1) < 0.006) return f;      // (a frame's own part of a px, or nothing)
      return { left: r.left + (f.left - r.left) / k, top: r.top + (f.top - r.top) / k, width: f.width / k, height: f.height / k };
    }
    var N = global.SkriblSignedName.on({ el: frame, box: sizeNow, me: me, name: name, side: function () { return up; }, busy: function () { return going; }, words: function () { return B; } });

    // The words as they will go, laid on the picture: again wherever they, or how they come, have changed.
    function lay() {
      var K = o.keep(), d = K.kept(), k = fronts(), of = JSON.stringify([d.text, d.look, K.comes(), k]);
      return K.ready().then(function () { return N.comes({ comes: K.comes() }); }).then(function () {
        if (B && B.of === of) return B;
        var as = K.written();
        if (as && W && k) as = W.front(as);
        var L = as && W ? W.lay(as, 0.11) : null, hue = N.laid(L), paper = N.dress();
        if (B && B.on) B.on.off();
        box.hidden = false; box.textContent = ''; box.style.background = 'rgb(' + (hue ? global.SkriblWays[K.comes()].over(1) : paper).join() + ')';
        B = { of: of, box: box, laid: L, as: as, text: d.text, player: { state: me.state }, on: W ? W.on(box, { text: d.text, as: as }, { ink: paper[0] * 0.3 + paper[1] * 0.59 + paper[2] * 0.11 < 110 ? '#f6f2ea' : '#1f1b2e', wears: hue }) : null };
        B.view = box.querySelector('.bw-view');
        if (!W) { box.textContent = d.text; }
        box.hidden = !up;
        return B;
      });
    }
    function turn(k) {
      want = k;
      if (N.flying()) return N.turn(k, landed);
      if (going || up === k) return;
      going = true;
      var slow = global.setTimeout(function () { name.setAttribute('aria-busy', 'true'); }, 200);
      (k ? lay() : Promise.resolve()).then(function () {
        global.clearTimeout(slow); name.removeAttribute('aria-busy');
        if (want !== k || !frame.isConnected) { going = false; return next(); }
        box.hidden = false;
        if (k && B.view) B.view.scrollTop = 0;
        N.turn(k, landed);
      });
    }
    function landed(k) { going = false; up = k; N.say(k, fronts()); box.hidden = !k; next(); }
    // (Another way was picked while one was being shown: back at the drawing, it has its turn.)
    function next() { if (want !== up) turn(want); else if (!up && again) { again = false; if (!name.hidden) turn(1); } }
    // Back to the drawing at once: it is another, or the sheet has been opened again.
    function reset() { want = 0; page = null; again = false; if (going) return; up = 0; box.hidden = true; N.say(0); N.reset(); }

    /* ---- Which side is in front ---- */
    var over = o.over, still = global.matchMedia('(prefers-reduced-motion: reduce)');
    function fronts() { var K = o.keep(); return K.front && K.front() === 'bloob' ? 1 : 0; }      // (a page opened before an update asks nothing of it)
    // (Just for their maker they are in front of nobody, so nothing asks: but its place is kept, and the picture and the name on it do not move.)
    function said() {
      var K = o.keep(), on = !!over && !!K.kept() && !K.alone(), k = fronts();
      if (!over) return;
      over.hidden = !on; over.parentNode.classList.toggle('has-over', on); over.classList.toggle('is-off', on && K.who() !== 'all');
      if (!on) return;
      over.querySelector('b').textContent = over.getAttribute(k ? 'data-words' : 'data-drawing');
      over.setAttribute('aria-label', over.getAttribute(k ? 'data-say-words' : 'data-say-drawing'));
    }
    // That side is up, and nothing is seen to go.
    function face(k) {
      up = want = k; going = false;
      box.hidden = !k;
      if (k && B.view) B.view.scrollTop = 0;
      N.put(k); N.say(k, fronts()); N.place();
    }
    // (As the sheet opens on words in front, their picture is the drawing's for as long as they take to be laid: a moment, and they fade in over it.)
    function begin() {
      if (!fronts() || up || going) return;
      going = true;
      lay().then(function () {
        if (name.hidden || !fronts() || !frame.isConnected) { going = false; return; }
        face(1);
        if (!still.matches && box.animate) box.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 180, easing: 'ease-out' });
      });
    }
    /* THE PAPER TURNED OVER: round to its edge, where the other side is laid on it, and round again. Nothing on it is ever seen from behind. */
    function turnOver() {
      var k = fronts(), half = function (a, b, ms, ease, then) { var m = frame.animate([{ transform: 'perspective(1100px) rotateY(' + a + 'deg)' }, { transform: 'perspective(1100px) rotateY(' + b + 'deg)' }], { duration: ms, easing: ease, fill: 'forwards' }); m.onfinish = function () { then(); m.cancel(); }; };
      if (going || up === k) return;
      going = true; want = k;
      over.setAttribute('aria-busy', 'true');
      (k ? lay() : Promise.resolve()).then(function () {
        over.removeAttribute('aria-busy');
        if (still.matches || !frame.animate) { face(k); return next(); }
        name.classList.add('is-away');
        half(0, 90, 170, 'cubic-bezier(.5, 0, .9, .6)', function () {
          face(k); going = true;
          half(-90, 0, 260, 'cubic-bezier(.1, .6, .3, 1)', function () { going = false; name.classList.remove('is-away'); if (fronts() !== up) turnOver(); });
        });
      });
    }
    function anew() { said(); pressed(); if (o.turned) o.turned(); turnOver(); }
    if (over) over.addEventListener('click', function () { o.keep().face(fronts() ? 'skribl' : 'bloob'); anew(); });
    function front(w) {
      var L = B && B.laid, c, x, t;
      if (!L || !W || !fronts()) return null;
      c = doc.createElement('canvas'); c.width = w; c.height = Math.round(w * L.page[1] / L.page[0]); x = c.getContext('2d');
      x.fillStyle = box.style.backgroundColor; x.fillRect(0, 0, c.width, c.height);
      t = N.rest(w);
      if (t) { x.globalAlpha = t.alpha || 1; x.drawImage(t, 0, 0, c.width, c.height); x.globalAlpha = 1; }
      x.drawImage(W.picture(L.page, w, function (y) { var last = L.lines[L.lines.length - 1]; W.paint(y, L, 0, Infinity, 0, L.page[1]); return last.y + .77 * L.cap; }), 0, 0);
      return c;
    }
    // (A touch is answered as the finger comes up, below: a tap that follows a slide by less than a quarter of a second is one a browser keeps to itself, as
    //  the stopping of a scroll, and there is no click. One that does come after is the same touch's, whatever it was; a key's has no pointer: `detail` 0.)
    var answered = -1e9;
    name.addEventListener('click', function (e) { if (!e.detail || e.timeStamp - answered > 700) turn(want ? 0 : 1); });

    /* ---- Where it stands ---- */
    /* SLID, by whatever has hold of it: a few px on, a press is a slide and no touch of the name; it goes where the finger goes, its own hold on it kept, and
       no further than the paper. The sheet under it neither scrolls nor goes down (its touch is its own), and while a flight is on, the name stays. */
    var hold = null, slid = false, SLOP = 5;
    function put(at) { if (at) name.setAttribute('data-place', at.join(' ')); else name.removeAttribute('data-place'); N.place(); }
    function at(e) { var R = N.free(), f = frame.getBoundingClientRect(); return [[e.clientX - hold.dx - f.left, R[0], R[2]], [e.clientY - hold.dy - f.top, R[1], R[3]]].map(function (q) { return q[2] ? Math.round(Math.max(0, Math.min(1, (q[0] - q[1]) / q[2])) * 1e4) / 1e4 : 1; }); }
    name.addEventListener('pointerdown', function (e) {
      if (e.button > 0 || hold || N.flying()) return;
      var r = name.getBoundingClientRect();
      slid = false; hold = { id: e.pointerId, x: e.clientX, y: e.clientY, dx: e.clientX - r.left, dy: e.clientY - r.top };
      try { name.setPointerCapture(hold.id); } catch (x) { /* (it has been lifted already) */ }
    });
    name.addEventListener('pointermove', function (e) {
      if (!hold || e.pointerId !== hold.id) return;
      if (!slid && Math.hypot(e.clientX - hold.x, e.clientY - hold.y) <= SLOP) return;
      if (!slid) { slid = true; name.classList.add('is-held'); }
      put(hold.at = at(e));
    });
    function lifted(e) {
      if (!hold || e.pointerId !== hold.id) return;
      var p = hold.at;
      hold = null; slid = false; name.classList.remove('is-held');
      if (p) { o.keep().put(p); N.shade(); }
      if (e.type === 'pointercancel') return;
      answered = e.timeStamp;
      if (!p) turn(want ? 0 : 1);
    }
    name.addEventListener('pointerup', lifted); name.addEventListener('pointercancel', lifted);
    name.addEventListener('touchstart', function (e) { e.stopPropagation(); }, { passive: true });
    // (A mouse that goes along over a picture is a browser's way of carrying the picture off, and it would take the name's hold with it.)
    frame.addEventListener('dragstart', function (e) { if (hold) e.preventDefault(); });
    // And by the arrow keys, a little at a time.
    name.addEventListener('keydown', function (e) {
      var d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key], p;
      if (!d || N.flying()) return;
      e.preventDefault();
      p = (name.getAttribute('data-place') || '1 1').split(' ').map(function (v, i) { return Math.round(Math.max(0, Math.min(1, +v + d[i] * 0.04)) * 1e4) / 1e4; });
      put(p); o.keep().put(p); N.shade();
    });

    /* THE QUIETEST CORNER: how much there is in each, of the drawing and of its words, in the name's own size. The bottom right is where a name is looked for,
       so it has it until there is something in it; then the one with the least, the foot of the paper before its head. OF THE FINISHED DRAWING, which is
       what it stands on: where the picture here is of an earlier moment, or of a wrapping paper, the drawing's own lines are laid on it, or on its ground. */
    var CORNERS = [[1, 1], [0, 1], [1, 0], [0, 0]], WIDE = 220;
    function busy(d, w, x0, y0, x1, y1) {
      var lights = [], x, y, i, mid, n = 0;
      for (y = y0; y < y1; y++) for (x = x0; x < x1; x++) { i = (y * w + x) * 4; lights.push(d[i] * 0.3 + d[i + 1] * 0.59 + d[i + 2] * 0.11); }
      mid = lights.slice().sort(function (a, b) { return a - b; })[lights.length >> 1];
      lights.forEach(function (l) { if (Math.abs(l - mid) > 26) n++; });
      return n / Math.max(1, lights.length);
    }
    function quietest() {
      var f = frame.getBoundingClientRect(), q = me.now(), as = o.keep().written(), w = WIDE, h = Math.round(WIDE * f.height / f.width), c = doc.createElement('canvas'), g, d, L, R = N.free(), W = name.offsetWidth, H = name.offsetHeight, k = w / sizeNow().width, best = 0, all, part = page.wrap, s;
      if (!q.picture || !f.width || !h) return null;
      c.width = w; c.height = h; g = c.getContext('2d', { willReadFrequently: true });
      try {
        g.fillStyle = 'rgb(' + N.dress().join() + ')';
        if (part && part.paper) g.fillRect(0, 0, w, h); else g.drawImage(q.picture.of, 0, 0, w, h);
        if (part && q.size) {
          s = w / q.size[0]; g.lineCap = g.lineJoin = 'round';
          q.strokes.forEach(function (p, i) {
            var from = p.start || !i ? p : q.strokes[i - 1];
            g.strokeStyle = p.erase ? g.fillStyle : p.color; g.lineWidth = Math.max(1, p.size * s);
            g.beginPath(); g.moveTo(from.x * s, from.y * s); g.lineTo(p.x * s, p.y * s + .01); g.stroke();
          });
        }
        if (as && global.SkriblBloobWatch) {      // (its words lie on it too, once they are up: as dark as they are, over the drawing)
          L = global.SkriblBloobWatch.lay(as, 0.11);
          if (L) { g.setTransform(w / L.page[0], 0, 0, w / L.page[0], 0, 0); global.SkriblBloobWatch.paint(g, L, 0, Infinity); }
        }
        d = g.getImageData(0, 0, w, h).data;
      } catch (e) { return null; }
      all = CORNERS.map(function (p) { var x = (R[0] + p[0] * R[2]) * k, y = (R[1] + p[1] * R[3]) * k; return busy(d, w, Math.max(0, Math.round(x)), Math.max(0, Math.round(y)), Math.min(w, Math.round(x + W * k)), Math.min(h, Math.round(y + H * k))); });
      if (all[0] > 0.012) all.forEach(function (v, i) { if (v < all[best] - 0.01) best = i; });
      return best ? CORNERS[best] : null;
    }
    // Looked for once, as the sheet opens (`sought`): whatever is pressed there after, another moment to show before Play, who the words are for, the name
    // stays where it stands. And it stands where it stood the last time until it is known where it goes now (`leant`).
    var sought = false, leant = null;
    function stand() {
      var K = o.keep(), by = K.place();
      put(by || leant);
      K.lean(by ? null : leant);
      if (by || sought) return;
      sought = true;
      K.ready().then(function () {
        var to;
        if (name.hidden || hold || K.place()) return;
        to = quietest();
        if (String(to) === String(leant)) return tell();
        K.lean(leant = to);
        name.classList.add('is-going'); put(to); N.shade();      // (it is seen to go there)
        global.setTimeout(function () { name.classList.remove('is-going'); tell(); }, 420);
      });
    }
    // THAT IT SLIDES IS SAID ONCE, EVER (lib/hints.js), its arrow on the name, when the sheet has stopped rising: and the name slides a little and back, to
    // show what is meant. Whatever is pressed next, it has been read. (Stopped is asked of the sheet itself: on a machine held up as it rose, two frames
    // found the name in one place half way, and the arrow stayed up to 11px off it.)
    var TIP = 'name-slides';
    function untell() { if (global.SkriblHints) global.SkriblHints.hide(TIP); }
    function tell() {
      var last = null, H = global.SkriblHints, sheet = name.closest('.menu-sheet');
      function rising() { return !!(sheet && sheet.getAnimations && sheet.getAnimations().some(function (a) { return a.playState !== 'finished'; })); }
      if (H) (function look() {
        var r = name.getBoundingClientRect(), at = r.left + ' ' + r.top;
        if (name.hidden || !r.width || hold || want || N.flying()) return;
        if (at !== last || rising()) { last = at; return void global.requestAnimationFrame(look); }
        if (!H.show(TIP, 'Slide your name anywhere on it.', { under: name, into: sheet })) return;
        doc.addEventListener('pointerdown', untell, { capture: true, once: true });
        var f = frame.getBoundingClientRect(), by = (r.left + r.width / 2 > f.left + f.width / 2 ? -22 : 22) + 'px ' + (r.top + r.height / 2 > f.top + f.height / 2 ? -7 : 7) + 'px';
        if (name.animate && !global.matchMedia('(prefers-reduced-motion: reduce)').matches) name.animate({ translate: ['0 0', by, by, '0 0'], offset: [0, .4, .55, 1] }, { duration: 1100, delay: 350, easing: 'ease-in-out' });
      })();
    }

    /* ---- How they come ---- */
    function pressed() { var c = o.keep().comes(), back = fronts() ? 'data-back-' : 'data-', label = field && field.querySelector('[data-back]'); if (label) label.textContent = label.getAttribute(fronts() ? 'data-back' : 'data-words'); tiles.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-comes') === c)); }); if (field) { var h = field.querySelector('[data-hint]'); h.textContent = h.getAttribute(back + c) || h.getAttribute('data-' + c); reach(true); } }
    /* AS MANY AS THERE ARE, IN ONE ROW THAT GOES SIDEWAYS: all of them whole where there is room for that, and else as many as there is room for and a good part
       of the next, so it is plain that it goes on. The one that is picked is in the middle of it, or as near as the row goes: at once as the row comes up,
       and gliding there where it is pressed. */
    var along = field && field.querySelector('.post-comes-row'), GAP = 10, WIDEST = 104, LEAST = 90, shown = 0;
    function size() {
      var room = field.parentNode.parentNode.clientWidth, whole = Math.floor((room + GAP) / (LEAST + GAP)), n = tiles.length, w = n <= whole ? (room - GAP * (n - 1)) / n : (room - GAP * whole) / (whole + 0.4);
      w = room ? Math.floor(Math.min(WIDEST, w)) : WIDEST;
      along.style.setProperty('--post-comes-wide', w + 'px');
      return w;
    }
    function reach(glide) {
      var b = along && along.querySelector('[aria-pressed="true"]'), to;
      if (!b || !along.clientWidth) return;
      to = Math.max(0, Math.min(along.scrollWidth - along.clientWidth, b.offsetLeft - along.offsetLeft + b.offsetWidth / 2 - along.clientWidth / 2));
      if (Math.abs(to - along.scrollLeft) < 1) return;
      if (glide && !global.matchMedia('(prefers-reduced-motion: reduce)').matches) along.scrollTo({ left: to, behavior: 'smooth' }); else along.scrollLeft = to;
    }
    if (along && global.ResizeObserver) new global.ResizeObserver(function () { var w = along.clientWidth; if (w && !shown) reach(); shown = w; ends(); }).observe(along);
    /* FOR A MOUSE, WHICH HAS NO FINGER TO SLIDE THE ROW WITH: an arrow at whichever end there is more of it, over the middle of the pictures, and its wheel. (Not for
       the keys: they go from picture to picture, and the row goes with them, below.) Glided to: as many pictures on as are whole in it, less one, so one is always seen twice. */
    var goes = along ? [-1, 1].map(function (d) {
      var b = doc.createElement('button');
      b.type = 'button'; b.className = 'post-wrap-nudge post-comes-go'; b.hidden = true; b.tabIndex = -1; b.setAttribute('aria-hidden', 'true'); b.setAttribute('data-go', d);
      b.innerHTML = '<svg aria-hidden="true" viewBox="0 0 16 16"><path d="' + (d < 0 ? 'M10 3 5 8l5 5' : 'M6 3l5 5-5 5') + '"/></svg>';
      b.addEventListener('click', function () { var w = tiles[0].offsetWidth + GAP; along.scrollBy({ left: d * Math.max(1, Math.floor(along.clientWidth / w) - 1) * w, behavior: still.matches ? 'auto' : 'smooth' }); });
      along.parentNode.insertBefore(b, d < 0 ? along : along.nextSibling);
      return b;
    }) : [];
    function ends() {
      if (!along) return;
      var x = along.scrollLeft, far = along.scrollWidth - along.clientWidth, pic = tiles[0].firstElementChild;
      goes.forEach(function (b, i) { b.hidden = !(far > 1) || (i ? x > far - 2 : x < 2); b.style.top = pic.offsetTop + pic.offsetHeight / 2 + 'px'; });
    }
    if (along) {
      along.addEventListener('scroll', ends, { passive: true });
      along.addEventListener('focusin', function (e) {      // (a frame on: the iPhone's engine looks for itself at what has the focus, and that stops a glide begun before it)
        var b = e.target;
        global.requestAnimationFrame(function () {
          var l = b.offsetLeft - along.offsetLeft, x = along.scrollLeft;
          if (b.matches(':focus-visible') && (l < x || l + b.offsetWidth > x + along.clientWidth)) along.scrollTo({ left: l < x ? l - GAP : l + b.offsetWidth + GAP - along.clientWidth, behavior: still.matches ? 'auto' : 'smooth' });
        });
      });
      along.addEventListener('wheel', function (e) {      // (what goes sideways by itself is left to; and at its end the wheel is the sheet's again)
        var by = e.deltaY * (e.deltaMode ? 16 : 1), far = along.scrollWidth - along.clientWidth;
        if (Math.abs(e.deltaX) > Math.abs(e.deltaY) || e.ctrlKey || (by < 0 ? along.scrollLeft < 1 : along.scrollLeft > far - 1)) return;
        e.preventDefault(); along.scrollLeft += by;
      }, { passive: false });
    }
    function pictures() {
      var K = o.keep(), d = K.kept(), of = JSON.stringify([d.text, d.look, img.src.length, img.src.slice(-60)]);
      if (is === of) return;
      is = of;
      K.ready().then(function () {
        var as = K.written(), wide = size();
        if (!as || !W) { field.hidden = true; return; }      // (without how they are written there is nothing to come any way at all)
        N.dress();
        tiles.reduce(function (then, b) {
          return then.then(function () { return N.small(b.getAttribute('data-comes'), as, wide); }).then(function (c) { if (is !== of) return; var at = b.querySelector('.post-comes-pic'); at.textContent = ''; at.appendChild(c); });
        }, Promise.resolve());
      });
    }
    tiles.forEach(function (b) { b.addEventListener('click', function () {
      o.keep().come(b.getAttribute('data-comes')); pressed();
      if (going) { again = true; want = 0; if (N.flying()) N.turn(0, landed); return; }
      // (Shown as it is picked, from the drawing: up already, the paper is the drawing's again first.)
      if (up) { up = 0; want = 0; box.hidden = true; }
      if (!name.hidden) turn(1);
    }); });

    function show(open) {
      var K = o.keep(), any = open && !!(K && K.kept());
      reset();
      if (name.hidden || !any) sought = false;
      name.hidden = !any;
      said();
      if (!any) untell();
      if (field) field.hidden = !any;
      if (!any) return;
      N.dress(); N.place(); N.shade();
      if (img.complete) { stand(); begin(); }
      if (field) { pressed(); if (img.complete) pictures(); }
    }
    img.addEventListener('load', function () { page = null; if (!name.hidden) { stand(); begin(); N.shade(); if (field) pictures(); } });
    if (global.ResizeObserver) new global.ResizeObserver(function () { if (!name.hidden) N.place(); }).observe(frame);
    // (And to the last px once the sheet has risen: the end of a scale is no size of anything's.)
    var up_ = frame.closest('.menu-sheet');
    if (up_) up_.addEventListener('transitionend', function (e) { if (e.target === up_ && !name.hidden) N.place(); });
    return { show: show, again: anew, said: said, front: front, laid: function () { return fronts() && !name.hidden ? lay().catch(function () {}) : Promise.resolve(); } };
  }
  global.SkriblPostName = { on: on };
})(window);
