/* THE RAINBOW OPENS INTO A FLOWER OF INKS (the owner, Dec 31; DECISIONS.md, "A color picker that blooms").
 *
 * WHAT IT IS. Pressed, the rainbow in a drawer opens there into a dahlia of forty-two petals, where the drawer's own things were. Each is A DAB OF THE BRUSH, drawn on the real
 * Pad with a pen that presses and kept as it recorded them (DABS, twelve, used in turn): a real stroke, never a tracing. ROUND IT IS THE HUE; OUT IS STRONGER, from white
 * at its heart; and one stroke beside it, thin to thick, goes FROM LIGHT, through the ink, TO BLACK. So every colour a screen has is in it, and sliding between two petals has
 * what is between. The pen in the bar changes under the finger, and a drop stands above it, since a finger hides what it is on.
 * WHAT A PETAL SHOWS IS WHAT IT GIVES. The whole flower goes with the stroke, and never quite out. It opens in its own light whatever the pen is: a black pen's flower would be black.
 *
 * AND WHAT WAS THERE BEFORE IS ONE PRESS AWAY IN IT ("I like the versatility of what we have now.  Can we have both?"): More, at its corner, is the rainbow again, and opens the
 * phone's or the browser's own colours, which is a colour input and all the rainbow used to be. The flower goes to whatever is picked there.
 *
 * BOTH EDITORS, one file: it asks nothing of either. It hands a colour to the rainbow's own input as the phone's sheet does, `input` for each on the way and one `change` when it
 * folds, so Recent has the one you left with and not each you tried. IT COMES ONCE THE PAGE IS UP (_skribl_vendor.html), its look with it (flower.css); until both are here, or where
 * either never comes, the rainbow is what it was.
 *
 * Done folds it, or its heart, or Escape, or the drawer closing. A line drawn doesn't: a colour is tried, and another picked. And the ink changed by something else while it is up
 * (Undo on the words' side, a colour picked off the canvas) is the ink it is on. */
(function () {
  'use strict';
  var W = window, doc = document, root = doc.documentElement, V = W.SKRIBL_VENDOR || {}, TAU = Math.PI * 2, MOVES = ['scroll', 'wheel', 'touchmove'];
  var still = W.matchMedia ? W.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function mix(a, b, t) { return a + (b - a) * t; }
  function ease(v) { return v * v * (3 - 2 * v); }

  /* ---- Colour, in OKLab, where an even step looks like one ---- */
  function lin(c) { return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }
  function gam(c) { return c <= 0.0031308 ? 12.92 * c : 1.055 * Math.pow(c, 1 / 2.4) - 0.055; }
  function lab(c) {
    var r = lin(c[0]), g = lin(c[1]), b = lin(c[2]);
    var l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b), m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b), s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
    return [0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s, 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s];
  }
  function hexOf(L, a, b) {
    var l = Math.pow(L + 0.3963377774 * a + 0.2158037573 * b, 3), m = Math.pow(L - 0.1055613458 * a - 0.0638541728 * b, 3), s = Math.pow(L - 0.0894841775 * a - 1.291485548 * b, 3);
    return '#' + [4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s]
      .map(function (v) { return Math.round(255 * clamp(gam(Math.max(0, v)), 0, 1)).toString(16).padStart(2, '0'); }).join('');
  }
  function rgbOf(h) { return [1, 3, 5].map(function (i) { return parseInt(h.slice(i, i + 2), 16) / 255; }); }
  function shine(h) { var v = rgbOf(h).map(lin); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; }
  function round(h) { return ((h % TAU) + TAU) % TAU; }
  /* The purest of every hue a screen has: round the edge of its cube, by OKLab's own angle. */
  var PURE = null;
  function pure(h) {
    var i, a, b, p, q, t;
    if (!PURE) {
      PURE = [];
      for (i = 0; i < 540; i++) {
        t = i / 90; a = Math.floor(t); b = t - a;
        p = lab([[1, b, 0], [1 - b, 1, 0], [0, 1, b], [0, 1 - b, 1], [b, 0, 1], [1, 0, 1 - b]][a]);
        PURE.push([round(Math.atan2(p[2], p[1])), p[0], Math.sqrt(p[1] * p[1] + p[2] * p[2])]);
      }
      PURE.sort(function (x, y) { return x[0] - y[0]; });
      p = PURE[0]; q = PURE[PURE.length - 1];
      PURE.unshift([q[0] - TAU, q[1], q[2]]); PURE.push([p[0] + TAU, p[1], p[2]]);
    }
    h = round(h); a = 0; b = PURE.length - 1;
    while (b - a > 1) { i = (a + b) >> 1; if (PURE[i][0] <= h) a = i; else b = i; }
    p = PURE[a]; q = PURE[b]; t = (h - p[0]) / (q[0] - p[0] || 1);
    return [mix(p[1], q[1], t), mix(p[2], q[2], t)];
  }
  /* AN INK IS NOT A LAMP: a screen's own greens and blue-greens glare beside the rest, so at rest they are a little deeper than it can go. (Degrees round, and how much of its light.) */
  var INK = [[0, 0.97], [29, 0.95], [50, 0.98], [70, 1], [100, 1], [116, 0.97], [130, 0.86], [146, 0.76], [165, 0.76], [185, 0.77], [205, 0.84], [230, 0.95], [255, 1], [295, 1], [328, 0.93], [345, 0.96], [360, 0.97]];
  function ink(h) {
    var d = round(h) * 360 / TAU, i = 1;
    while (d > INK[i][0] && i < INK.length - 1) i++;
    return mix(INK[i - 1][1], INK[i][1], ease((d - INK[i - 1][0]) / (INK[i][0] - INK[i - 1][0])));
  }
  /* `h` its hue, `s` how strong (0 is white, 1 the strongest there is, but for a few deep blues that go a hair further), `tone` 1 white, 0 as ink, -1 black. Up from the ink it has
     its own light first, and then it pales. */
  function part(h, s) { var a = (1 - ink(h)) * s; return a / (a + (1 - pure(h)[0]) * s + 0.02); }
  function colour(h, s, tone) {
    var p = pure(h), k = 1 - (1 - ink(h)) * s, q = part(h, s), v = tone < 0 ? k * (1 + tone) : tone < q ? mix(k, 1, tone / q) : 1, w = tone > q ? (tone - q) / (1 - q) : 0;
    var L = mix(v * (1 - (1 - p[0]) * s), 1, w), C = v * p[1] * s * (1 - w);
    return hexOf(L, C * Math.cos(h), C * Math.sin(h));
  }
  function read(hex) {
    var c = lab(rgbOf(hex)), C = Math.sqrt(c[1] * c[1] + c[2] * c[2]), h = round(Math.atan2(c[2], c[1])), p, s, v, k;
    if (C < 0.012) return { h: 5.1, s: 0, tone: clamp(c[0] - 1, -1, 0) };
    p = pure(h); s = Math.min(1.05, C / (c[0] * p[1] + C * (1 - p[0]))); v = C / (p[1] * s); k = 1 - (1 - ink(h)) * s;
    return { h: h, s: s, tone: clamp(v >= k ? k > 0.999 ? 0 : part(h, s) * (v - k) / (1 - k) : v / k - 1, -1, 1) };
  }
  /* Said, for somebody who can't see it. */
  var SAID = [[12, 'pink'], [42, 'red'], [72, 'orange'], [112, 'yellow'], [130, 'lime green'], [165, 'green'], [215, 'teal'], [245, 'light blue'], [275, 'blue'], [312, 'purple'], [342, 'magenta'], [361, 'pink']];
  function said(st) {
    var i = 0, d = st.h * 360 / TAU, t = st.tone;
    if (t < -0.93) return 'black';
    if (t > 0.94 || st.s < 0.04 && t > -0.06) return 'white';
    if (st.s < 0.04) return t < -0.6 ? 'dark grey' : t < -0.25 ? 'grey' : 'light grey';
    while (d > SAID[i][0]) i++;
    return (t < -0.6 ? 'very dark ' : t < -0.22 ? 'dark ' : t > 0.3 || st.s < 0.42 ? 'pale ' : '') + SAID[i][1];
  }

  /* ---- The petals ---- */
  /* Twelve dabs: how far a dab's left side and then its right stand from its middle, at fifteen places from where the pen came down (AT) to where it was lifted, in four hundredths
     of its length. EVENED (the owner, Dec 31: "Are the petals supposed to be uniform size?"): each leaned its own way, so one hid more of its neighbour than the next did. Each stands
     straight on its middle now, and halfway to the shape of the twelve together; its edges are the hand's. */
  var AT = [0.004, 0.03, 0.08, 0.16, 0.26, 0.37, 0.48, 0.58, 0.68, 0.77, 0.85, 0.91, 0.955, 0.985, 0.997], DABS = [
    [-9,-22,-27,-31,-36,-43,-52,-61,-68,-70,-68,-60,-47,-30,-16,9,22,27,30,34,40,48,56,63,65,62,55,42,25,11],
    [-9,-22,-27,-31,-36,-42,-50,-58,-66,-68,-66,-59,-46,-28,-14,9,22,27,30,35,42,49,58,65,67,66,59,46,28,14],
    [-8,-22,-27,-30,-35,-42,-49,-57,-64,-66,-62,-54,-41,-24,-10,8,22,27,30,34,40,48,57,65,69,68,60,47,30,17],
    [-9,-22,-27,-30,-34,-41,-48,-56,-63,-65,-62,-54,-41,-24,-10,9,22,27,31,36,43,52,60,68,71,69,61,48,31,17],
    [-9,-22,-28,-31,-36,-42,-50,-58,-65,-67,-64,-56,-44,-26,-12,9,22,27,30,34,41,49,57,65,68,66,59,46,29,15],
    [-9,-22,-27,-31,-35,-42,-50,-58,-65,-67,-64,-57,-44,-27,-14,9,22,27,30,35,42,50,59,66,68,65,58,45,28,14],
    [-9,-22,-28,-31,-35,-42,-50,-58,-66,-69,-66,-60,-46,-29,-15,9,22,28,30,35,42,49,57,65,66,64,57,43,26,12],
    [-9,-22,-27,-31,-36,-42,-50,-58,-66,-68,-65,-57,-44,-27,-13,9,22,27,30,34,41,49,58,65,68,65,58,45,28,14],
    [-9,-22,-27,-30,-34,-39,-47,-55,-63,-66,-65,-57,-44,-27,-13,9,22,27,31,37,44,52,60,68,70,67,58,45,28,14],
    [-9,-22,-27,-31,-36,-43,-51,-59,-66,-68,-65,-58,-44,-27,-14,9,22,27,30,35,41,48,56,64,67,65,58,45,28,14],
    [-9,-22,-26,-30,-34,-41,-49,-58,-66,-69,-67,-59,-46,-30,-16,9,22,27,30,35,42,50,58,64,66,63,55,42,25,12],
    [-9,-22,-28,-31,-35,-42,-49,-57,-65,-67,-65,-58,-45,-28,-13,9,22,27,31,35,42,50,58,66,68,66,59,46,28,14]], SHAPES = null;
  function shapes() {
    return SHAPES = SHAPES || DABS.map(function (d) {
      var n = AT.length, pts = AT.map(function (y, i) { return [d[i] / 4, -100 * y]; }).concat(AT.map(function (y, i) { return [d[n + i] / 4, -100 * y]; }).reverse()), m = pts.length, p = new Path2D(), wide = 0;
      function at(i) { return pts[(i + m) % m]; }
      p.moveTo(pts[0][0], pts[0][1]);
      pts.forEach(function (b, i) {
        var a = at(i - 1), c = at(i + 1), e = at(i + 2);
        p.bezierCurveTo(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6, c[0], c[1]);
      });
      p.closePath();
      AT.forEach(function (y, i) { wide = Math.max(wide, (d[n + i] - d[i]) / 4); });
      return { path: p, wide: wide };
    });
  }
  /* Three rings, from the outside in: how many, where a petal begins and ends (of the flower's own reach), how strong its ink, and how much of its place it takes. */
  var RINGS = [{ n: 18, a: 0.3, z: 1, s: 0.97, w: 1.12 }, { n: 14, a: 0.2, z: 0.735, s: 0.62, w: 1.06 }, { n: 10, a: 0.1, z: 0.47, s: 0.27, w: 1.04 }];
  var TURN = -Math.PI / 2 - 1.92;      // (yellow at the top)
  /* How strong it is at `d`, the heart 0 and the flower's own edge 1: each ring's own strength at its petals' middles, and what is between, between. */
  var OUT = [[0.12, 0]].concat(RINGS.slice().reverse().map(function (r) { return [(r.a + r.z) / 2 + (r.z - r.a) * 0.2, r.s]; }), [[1, 1]]);
  function strong(d) {
    var i = 1;
    if (d <= OUT[0][0]) return 0;
    while (d > OUT[i][0] && i < OUT.length - 1) i++;
    return d > 1 ? Math.min(1.05, 0.8 + d / 5) : clamp(mix(OUT[i - 1][1], OUT[i][1], (d - OUT[i - 1][0]) / (OUT[i][0] - OUT[i - 1][0])), 0, 1);
  }
  function seen(tone) { return clamp(tone, -0.62, 0.56); }      // (as far as the petals go: they never go out, nor quite to white)

  /* ---- One, open in a drawer ---- */
  var up = null;
  function el(tag, cls) { var e = doc.createElement(tag); e.className = cls; return e; }
  function open(wrap, byKey) {
    var input = wrap.querySelector('input[type="color"]'), panel = wrap.closest('.tab-panel, .paper-tray'), tray = panel.classList.contains('paper-tray'), door = wrap.querySelector('.fl-door'), box = el('div', 'fl'), cv = doc.createElement('canvas'), g = cv.getContext('2d');
    var hex = ownColour(wrap, input), st = read(hex), geo, petals = [], from, dark, ground;
    var born = 0, going = 0, raf = 0, last = 0, press = 0, lit = 0, shown = 0, knob = st.tone, at = null, over = null, owed = false, picked = false, watch, heed, soon = 0, handed = 0;
    if (up) up.end();
    box.setAttribute('role', 'group'); box.setAttribute('aria-label', 'Colors');
    box.innerHTML = '<input type="range" class="fl-way" min="0" max="359" aria-label="Color, all the way round"><input type="range" class="fl-way" min="0" max="100" aria-label="How strong">' +
      '<input type="range" class="fl-way" min="0" max="100" aria-label="Light to dark"><label class="fl-more"><span class="color-custom" aria-hidden="true"></span><span>More</span>' +
      '<input type="color" aria-label="More: this device’s own colors"></label><button type="button" class="fl-done">Done</button>';
    cv.setAttribute('aria-hidden', 'true'); box.insertBefore(cv, box.firstChild);
    var ways = box.querySelectorAll('.fl-way'), more = box.querySelector('.fl-more input'), dot = box.querySelector('.fl-more .color-custom');
    RINGS.forEach(function (r, i) { for (var j = 0; j < r.n; j++) petals.push({ i: i, j: j, r: r, h: (j + (i % 2 ? 0.5 : 0)) / r.n * TAU, k: (j * 5 + i * 3) % DABS.length, lean: Math.sin(j * 12.9 + i * 78.2) * 0.012, up: 0 }); });

    /* Where it is: from under the drawer's grip to its foot, or as much of that as the screen shows over a phone's own bar. A drawer too low for it grows while it is up.
       AND THE DRAWER MAY STILL BE ON ITS WAY UP THE PAGE (the rainbow pressed in its first fifth of a second), with other room once it is there: the flower goes with it, until a hand
       moves the page, which is that hand's from then on. */
    function fit(rising) {
      if (going) return;      // (folding, it wants no more room)
      var pr = panel.getBoundingClientRect(), grip = panel.querySelector('.drawer-detent-handle'), gr = grip && grip.getClientRects().length ? grip.getBoundingClientRect() : null, view = W.visualViewport ? W.visualViewport.height : W.innerHeight;
      var bar = parseFloat(getComputedStyle(box).paddingBottom) || 0, top = gr ? gr.bottom - pr.top - 2 : 6, w = pr.width, most = Math.min(118, (w - 146) / 2), h = Math.min(pr.height, view - bar - pr.top) - top - 6;
      if (rising !== true && h < 2 * most * 0.8 + 8 && !panel.style.minHeight) {
        panel.style.minHeight = Math.ceil(top + 2 * most + 16) + 'px';
        if (!tray && W.SkriblDrawerDetent) W.SkriblDrawerDetent.revealPanelEnd(panel, still.matches ? 'auto' : 'smooth');
        return fit();
      }
      h = Math.max(h, 2 * most * 0.8 + 8);
      var R = Math.min(most, (h - 8) / 2), z = Math.min(3, W.devicePixelRatio || 1), A = R + 32, dr = wrap.getBoundingClientRect();
      box.style.top = panel.scrollTop + top + 'px'; box.style.height = h + 'px';
      if (cv.width !== Math.round(w * z) || cv.height !== Math.round(h * z)) { cv.width = Math.round(w * z); cv.height = Math.round(h * z); }      // (said again, the same size would wipe it)
      cv.style.width = w + 'px'; cv.style.height = h + 'px';
      geo = { w: w, h: h, x: Math.max(8, (w - 2 * R - 146) / 2 + 24) + R, y: h / 2, R: R, z: cv.width / w, A: A, a: -Math.asin((R - 6) / A), b: Math.asin((R - 11) / A) };      // (its knob is whole at both ends)
      if (!tray) from = [dr.left + dr.width / 2 - pr.left, dr.top + dr.height / 2 - pr.top - top, dr.width / 2];
      [ways[0], ways[1]].forEach(function (e, i) { e.style.cssText = 'left:' + (geo.x - R) + 'px;top:' + (geo.y - R + i * R) + 'px;width:' + 2 * R + 'px;height:' + R + 'px'; });
      ways[2].style.cssText = 'left:' + (geo.x + R + 14) + 'px;top:' + (geo.y - R) + 'px;width:34px;height:' + 2 * R + 'px';
      dress();
    }
    var theirs = 0;
    function rise(e) { if (e.type !== 'scroll') theirs = 1; else if (!theirs && !at) fit(true); }
    function dress() { dark = root.getAttribute('data-theme') !== 'light'; ground = getComputedStyle(panel).backgroundColor; ask(); }
    /* An edge only where an ink would be lost in the ground: a very dark one in the dark, and by day the ink in hand and the light end of the stroke. */
    function edge(c, own) { var l = shine(c), a = dark ? clamp((0.05 - l) / 0.05, 0, 1) * 0.3 : own ? clamp((l - 0.7) / 0.2, 0, 1) * 0.3 : 0; return a > 0.01 ? 'rgba(' + (dark ? '255,255,255,' : '74,52,160,') + a.toFixed(3) + ')' : null; }
    function line(c, wide) { g.lineWidth = wide; g.strokeStyle = c; g.stroke(); }
    function ask() { if (!raf && geo) raf = W.requestAnimationFrame(paint); }

    function paint(t) {
      raf = 0;
      if (!last) last = t;
      if (!born) born = t;
      var e = going ? t - (going = going === 1 ? t : going) : t - born, quick = still.matches, busy = false, step = 1 - Math.exp(-clamp(t - last, 0, 80) / 45), tone = lit === null ? seen(st.tone) : lit, R = geo.R, S = shapes();
      last = t;
      function near(v, to) { v += (to - v) * (quick ? 1 : step); if (Math.abs(to - v) > 0.004) busy = true; else v = to; return v; }
      press = near(press, at ? 1 : 0); shown = near(shown, tone); knob = at && at.arc ? st.tone : near(knob, st.tone);
      var all = quick ? going ? 1 - clamp(e / 120, 0, 1) : clamp(e / 120, 0, 1) : 1, part_ = quick ? 1 : going ? 1 - clamp((e - 60) / 210, 0, 1) : clamp(e / 260, 0, 1), way = going ? ease(part_) : 1 - Math.pow(1 - part_, 3), x = mix(from[0], geo.x, way), y = mix(from[1], geo.y, way);
      if (going || e < 900) busy = true;
      g.setTransform(geo.z, 0, 0, geo.z, 0, 0); g.clearRect(0, 0, geo.w, geo.h); g.lineJoin = g.lineCap = 'round'; g.globalAlpha = all;
      /* Each petal lies over the one before it, all the way round: so the first of a ring is over the last of it, by the half of it that is toward it (`again`), and there is no
         first and no last. */
      function lay(p, again) {
        var k = quick ? 1 : going ? ease(1 - clamp((e - p.i * 26) / 170, 0, 1)) : clamp((e - 70 - (2 - p.i) * 62 - (p.j * 7 % p.r.n) / p.r.n * 70) / 330, 0, 1), sh = S[p.k], len = (p.r.z - p.r.a) * R, a, much, c, rim;
        if (!again) p.up = near(p.up, at && at.petal === p ? 1 : over === p ? 0.6 : 0);
        if (!going && !quick && k > 0) k = 1 + 2.2 * Math.pow(k - 1, 3) + 1.2 * (k - 1) * (k - 1);      // (a little past, and back)
        if (k <= 0.02) return;
        a = p.h + TURN + p.lean + (1 - k) * -0.7; much = 1 + p.up * 0.09; c = colour(p.h, p.r.s, shown); rim = edge(c);
        g.save(); g.translate(x, y);
        if (again) { g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, R * 1.3, a - Math.PI / 3, a); g.closePath(); g.clip(); }
        g.rotate(a + Math.PI / 2); g.translate(0, -p.r.a * R * k); g.scale(TAU * p.r.z * R / p.r.n * p.r.w / sh.wide * k * much, len / 100 * k * much);
        g.strokeStyle = ground; g.lineWidth = 260 / len; g.stroke(sh.path); g.fillStyle = c; g.fill(sh.path);
        if (rim) { g.strokeStyle = rim; g.lineWidth = 100 / len; g.stroke(sh.path); }
        g.restore();
      }
      petals.forEach(function (p, i) { lay(p); if (p.j === p.r.n - 1) lay(petals[i - p.j], true); });
      // Its heart: the ink in hand.
      var r = mix(from[2], R * 0.175, way) * (1 + press * 0.06), i, a, own = edge(hex, true);
      g.beginPath();
      for (i = 0; i <= 40; i++) { a = i / 40 * TAU; g.lineTo(x + Math.cos(a) * r * (1 + 0.028 * Math.sin(a * 2 + 1) + 0.02 * Math.sin(a * 3 + 2.4)), y + Math.sin(a) * r * (1 + 0.028 * Math.sin(a * 2 + 1) + 0.02 * Math.sin(a * 3 + 2.4))); }
      g.closePath(); line(ground, 5); g.fillStyle = hex; g.fill(); if (own) line(own, 1);
      // Light to dark: one stroke of the pen, pressed harder as it goes; and where the ink is on it.
      var q = quick ? 1 : going ? 1 : 1 - Math.pow(1 - clamp((e - 260) / 300, 0, 1), 3), n = 60, u, c2, j;
      g.globalAlpha = all * (going && !quick ? 1 - clamp(e / 130, 0, 1) : 1);
      function on(v) { var b = mix(geo.a, geo.b, v); return [geo.x + Math.cos(b) * geo.A, geo.y + Math.sin(b) * geo.A]; }
      if (q > 0) {
        for (j = 0; j < 2; j++) for (i = 0; i < n * q; i++) {      // (its edge first, all of it, and then its ink)
          c2 = colour(st.h, st.s, 1 - 2 * i / n); own = edge(c2, true);
          if (!j && !own) continue;
          g.beginPath(); g.moveTo.apply(g, on(i / n)); g.lineTo.apply(g, on(Math.min(q, (i + 1.6) / n)));
          line(j ? c2 : own, mix(5, 15, Math.pow(i / n, 0.8)) + (j ? 0 : 2));
        }
        u = (1 - knob) / 2;
        if (q >= u) {
          a = on(u); r = (11 + (at && at.arc ? press * 2.5 : 0)) * (q >= 1 ? 1 : clamp((q - u) * 6, 0, 1));
          g.beginPath(); g.arc(a[0], a[1], r, 0, TAU); g.fillStyle = hex; g.fill(); line('#fff', 3); g.beginPath(); g.arc(a[0], a[1], r + 2, 0, TAU); line(dark ? 'rgba(0,0,0,.5)' : 'rgba(40,24,110,.45)', 1);
        }
      }
      // The drop over a finger.
      if (at && at.finger && !at.arc && press > 0.05) {
        r = 17 * press; x = clamp(at.x, 20, geo.w - 20); y = Math.max(r + 3, at.y - 46 * press);
        g.beginPath(); g.moveTo(x, y + r * 1.75); g.bezierCurveTo(x - r * 0.5, y + r * 1.15, x - r, y + r * 0.6, x - r, y); g.arc(x, y, r, Math.PI, 0); g.bezierCurveTo(x + r, y + r * 0.6, x + r * 0.5, y + r * 1.15, x, y + r * 1.75); g.closePath();
        line(ground, 5); g.fillStyle = hex; g.fill(); own = edge(hex, true); if (own) line(own, 1);
      }
      give();
      if (going && e > 290) return end();
      if (busy) ask();
    }

    /* A colour, handed on once a frame, however many the hand went over. */
    function pick() { hex = colour(st.h, st.s, st.tone); owed = picked = true; tell(); ask(); }
    function give() {
      if (!owed) return;
      owed = false; hand('input'); wear();
    }
    function hand(kind) { handed = Date.now(); input.value = hex; input.dispatchEvent(new Event(kind, { bubbles: true })); }
    function wear() { more.value = hex; dot.classList.toggle('has-color', picked); dot.style.setProperty('--custom-color', hex); }
    function tell() { [st.h * 360 / TAU, st.s * 100, (1 - st.tone) * 50].forEach(function (v, i) { ways[i].value = v; ways[i].setAttribute('aria-valuetext', said(st)); }); }
    function where(e) { var b = cv.getBoundingClientRect(); return [(e.clientX - b.left) * geo.w / b.width, (e.clientY - b.top) * geo.h / b.height]; }
    function petalAt(x, y) {
      var best = null, far = 1e9;
      petals.forEach(function (p) { var d = mix(p.r.a, p.r.z, 0.72) * geo.R, a = p.h + TURN, q = Math.pow(geo.x + Math.cos(a) * d - x, 2) + Math.pow(geo.y + Math.sin(a) * d - y, 2); if (q < far) { far = q; best = p; } });
      return best;
    }
    function to(e, first) {
      var p = where(e), dx = p[0] - geo.x, dy = p[1] - geo.y, d = Math.sqrt(dx * dx + dy * dy), a = Math.atan2(dy, dx);
      if (first) {
        if (d < geo.R * 0.2) return fold();
        var arc = Math.abs(d - geo.A) < 26 && a > geo.a - 0.16 && a < geo.b + 0.16;
        if (!arc && d > geo.R * 1.1) return;
        at = { id: e.pointerId, arc: arc, finger: e.pointerType === 'touch' }; over = null;
        try { cv.setPointerCapture(e.pointerId); } catch (x) { /* gone already */ }
      }
      if (at.arc) { lit = null; st.tone = 1 - 2 * clamp((a - geo.a) / (geo.b - geo.a), 0, 1); if (Math.abs(st.tone) < 0.045) st.tone = 0; }
      else {
        st.tone = lit === null ? seen(st.tone) : lit; lit = null;
        at.petal = petalAt(p[0], p[1]); at.x = p[0]; at.y = p[1];
        if (first) { st.h = at.petal.h; st.s = at.petal.r.s; } else { if (d > 6) st.h = round(a - TURN); st.s = strong(d / geo.R); }
      }
      pick();
    }
    function lift(e) { if (at && e.pointerId === at.id) { at = null; ask(); } }
    cv.addEventListener('pointerdown', function (e) { if (!at && !e.button && !going) to(e, true); });
    cv.addEventListener('pointermove', function (e) {
      if (at) { if (e.pointerId === at.id) to(e); return; }
      if (e.pointerType !== 'mouse' || going) return;
      var p = where(e), d = Math.sqrt(Math.pow(p[0] - geo.x, 2) + Math.pow(p[1] - geo.y, 2)) / geo.R, o = d > 0.2 && d < 1.03 ? petalAt(p[0], p[1]) : null;
      if (o !== over) { over = o; ask(); }
    });
    cv.addEventListener('pointerleave', function () { if (over) { over = null; ask(); } });
    ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(function (k) { cv.addEventListener(k, lift); });
    /* By the keys, and for somebody who can't see it: three sliders, one for each way it goes. */
    ways.forEach(function (w, i) {
      w.addEventListener('input', function () {
        if (i < 2) { st.tone = lit === null ? seen(st.tone) : lit; if (i) st.s = w.value / 100; else st.h = w.value * TAU / 360; } else st.tone = 1 - w.value / 50;
        lit = null; pick();
      });
    });
    more.addEventListener('input', function () { hex = more.value; st = read(hex); lit = null; owed = picked = true; tell(); ask(); });
    box.querySelector('.fl-done').addEventListener('click', function (e) { fold(!e.detail); });      // (pressed by the keys, they go back to the rainbow)
    /* Escape, wherever the keys are: opened with a mouse, they are nowhere. A sheet over it has its own. */
    function escape_(e) {
      var t = e.target, b = cv.getBoundingClientRect();
      if (e.key !== 'Escape' || going || t.closest && t.closest('[aria-modal="true"]') || !box.contains(doc.elementFromPoint(b.left + geo.x, b.top + geo.y))) return;
      e.preventDefault(); e.stopPropagation(); fold(byKey || box.contains(doc.activeElement));
    }
    /* The ink is something else's doing. (Asked once all has settled: the words' side paints what it was handed a while after.) */
    function follow() {
      var now = ownColour(wrap, input);
      if (at || owed || Date.now() - handed < 700) { soon = setTimeout(follow, 200); return; }
      if (now === hex || going) return;
      hex = now; st = read(hex); lit = 0; picked = false; wear(); tell(); ask();
    }

    /* ---- Up, and folded ---- */
    var rest = [].filter.call(panel.children, function (e) { return !e.classList.contains('drawer-detent-handle'); });
    function fold(focus) {
      if (going) return;
      give(); if (picked) { hand('change'); picked = false; }
      // (A paper picked puts its tray away. Then the keys, if they were here, are the fan's again, and at once: what they were on has gone.)
      var out = tray && panel.matches('[hidden], .is-away');
      if (out && focus) doc.querySelector('[aria-controls="' + panel.id + '"]').focus();
      going = 1; at = over = null; box.classList.remove('is-up'); door.setAttribute('aria-expanded', 'false'); ask();
      setTimeout(function () { back(); if (focus && !out) door.focus(); }, still.matches ? 60 : out ? 220 : 150);
    }
    function back() {
      if (!panel.classList.contains('fl-on')) return;      // (once: said again as it ends, its tray would set out a second time)
      grow(function () { panel.classList.remove('fl-on'); panel.style.minHeight = ''; }); rest.forEach(function (e) { e.inert = false; });
    }
    /* THE PAPERS' TRAY is a third of a drawer: it grows to it, and back, its foot and its little V where they are (lib/paperpick.js sets it over the bar again as the window's own size changing has it do). */
    function grow(how) {
      if (!tray) return how();
      function now() { var r = panel.getBoundingClientRect(); return { width: r.width + 'px', minHeight: r.height + 'px', left: getComputedStyle(panel).left, '--from': getComputedStyle(panel).getPropertyValue('--from') }; }
      function set() { W.dispatchEvent(new Event('resize')); }
      var was = now();
      how(); set();
      if (!still.matches && !panel.hidden && panel.animate) panel.animate([was, now()], { duration: 260, easing: 'cubic-bezier(.2, .8, .2, 1)' }).onfinish = set;      // (and once more at its whole size: something may have set it by the size it had on the way)
    }
    function end() {
      if (up !== me) return;
      if (picked) { give(); hand('change'); }
      up = null; W.removeEventListener('resize', fit); MOVES.forEach(function (k) { W.removeEventListener(k, rise); }); W.removeEventListener('keydown', escape_, true); back(); door.setAttribute('aria-expanded', 'false'); watch.disconnect(); heed.disconnect(); clearTimeout(soon);
      W.cancelAnimationFrame(raf); raf = 1; box.remove(); cv.width = cv.height = 0;
    }
    var me = up = { end: end, fold: fold, panel: panel };
    if (getComputedStyle(panel).position === 'static') panel.style.position = 'relative';
    if (tray) { var pr0 = panel.getBoundingClientRect(), dr0 = wrap.querySelector('.paper-dot').getBoundingClientRect(); from = [dr0.left + dr0.width / 2 - pr0.left, dr0.top + dr0.height / 2 - pr0.top - 6, dr0.width / 2]; }      // (where the rainbow is before its tray grows)
    panel.appendChild(box); rest.forEach(function (e) { e.inert = true; }); door.setAttribute('aria-expanded', 'true');
    grow(function () { panel.classList.add('fl-on'); fit(); }); wear(); tell();
    setTimeout(function () { box.classList.add('is-up'); }, still.matches ? 0 : 240);
    // (Its drawer closed, by whatever closes one: it is gone, and the drawer is itself the next time. And the other light.)
    watch = new MutationObserver(function () { if (!panel.isConnected || !panel.getClientRects().length) end(); else if (tray && panel.matches('[hidden], .is-away')) setTimeout(end, 220); else dress(); });
    watch.observe(panel, { attributes: true, attributeFilter: ['hidden', 'class'] }); watch.observe(root, { attributes: true, attributeFilter: ['data-theme'] });
    heed = new MutationObserver(function () { clearTimeout(soon); soon = setTimeout(follow, 120); });
    heed.observe(wrap.parentNode, { attributes: true, subtree: true, attributeFilter: ['class', 'style', 'aria-pressed'] });
    W.addEventListener('resize', fit); MOVES.forEach(function (k) { W.addEventListener(k, rise, { passive: true }); }); W.addEventListener('keydown', escape_, true);
    if (byKey) ways[0].focus();
  }
  /* The colour a rainbow is on: its own once it has one; before that the one in hand beside it, which is what the pen (or the paper) is. */
  function ownColour(wrap, input) {
    var row = wrap.parentNode, on = row.querySelector('.active[data-color], .active[data-bg], [data-paper][aria-pressed="true"]'), c = on && (on.getAttribute('data-color') || on.getAttribute('data-bg') || on.getAttribute('data-paper'));
    return /^#[0-9a-f]{6}$/i.test(c || '') ? c.toLowerCase() : input.value;
  }

  /* ---- Its door ---- */
  /* A button of its own over the rainbow, and the colour input put by: an iPhone opens a colour input as it is touched, and asks nobody. */
  function dressAll(where) {
    [].forEach.call((where || doc).querySelectorAll('.tab-panel .color-custom-wrap, .tab-panel .bg-custom-wrap, .paper-any'), function (wrap) {
      var input = wrap.querySelector('input[type="color"]'), b;
      if (!input || wrap.querySelector('.fl-door')) return;
      b = el('button', 'fl-door'); b.type = 'button'; b.setAttribute('aria-label', input.getAttribute('aria-label')); b.setAttribute('aria-expanded', 'false');
      b.addEventListener('click', function (e) { open(wrap, !e.detail); });
      input.hidden = true; wrap.appendChild(b);
    });
  }
  var look = doc.createElement('link');
  look.rel = 'stylesheet'; look.href = V.flowercss;
  look.onload = function () { dressAll(); W.SkriblFlower = { dress: dressAll, colour: colour, read: read, up: function () { return !!up; } }; };
  look.onerror = function () { look.remove(); };      // (the rainbow is what it was)
  doc.head.appendChild(look);
})();
