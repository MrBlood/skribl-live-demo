/* BLOOBY, WHERE HE TURNS UP AND STAYS A WHILE (the owner's yeses, Dec 30, to "Where Blooby turns up"; leap.js is the one that only passes through). A place of
 * his is an element that says which: <span data-him="home" data-him-from="brand/him.webp">. He comes to it when it is near, and is alive while it is in sight and
 * the page is; out of sight he rests, and nothing of him runs.
 *
 * HE IS HIS OWN STROKES, IN PIECES (brand/him.webp, harness/tools/blooby.py parts, which writes PARTS below too): his body, an arm at his side and the other in
 * three moments of a wave, his eyes, his smile, his shoes and the line he stands on, laid on one canvas as they were drawn. So he can look about, blink and wave
 * and still be drawn by hand. Never fingers, never legs, and nothing in his shoes.
 *
 * WHAT HE DOES IN A PLACE IS A LIST (PLACES): a number waits that long, a name is a thing he does, and { ... } is how he is from then on. With no motion wanted
 * he stands there as he is and does nothing. In the dark there is a soft light behind him (backlight.js; --him-lit, social.css).
 *
 *   BloobyHim.look(root)     every place of his in `root` that has not been met yet (a page's own are met as it comes; Home's feed is watched) */
(function () {
  'use strict';
  var PARTS = {body: [0, 0, 494, 574, 249, 186], wave0: [494, 0, 320, 312, 453, 157], wave1: [0, 574, 208, 386, 452, 120], wave2: [208, 574, 176, 372, 439, 126], rest: [384, 574, 142, 308, 218, 287], smile: [526, 574, 118, 58, 331, 322], eyes: [644, 574, 132, 70, 332, 265], shut: [776, 574, 138, 30, 329, 280], glad: [0, 960, 138, 42, 330, 275], shoeL: [138, 960, 110, 72, 300, 462], shoeR: [248, 960, 104, 70, 394, 463], line: [352, 960, 566, 50, 228, 492]};
  var doc = document, DOTS = 2, MID = 372, STANDS = 496;      // (dots to a px of his own canvas; his middle on it; the foot of his shoes)
  var still = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var WAVE = [1, 0, 1, 2];

  var PLACES = {
    /* THE END OF HOME ("You're caught up with the people you follow"): he stands on his own line, as on his card, waves, has a look about, and taps his feet. */
    home: { k: 0.38, seen: [200, 108, 424, 410], light: 34, is: { eyes: 'eyes', arm: 2 },
      does: [700, { eyes: 'glad' }, 'wave', 'wave', 400, { eyes: 'eyes' }, 1200, 'blink', 900, { look: -7 }, 1100, { look: 6 }, 900, { look: 0 }, 400, { eyes: 'glad' }, 1700, { eyes: 'eyes' }, 2600],
      feet: [900, 'tapL', 130, 'tapR', 130, 'tapL', 130, 'tapR', 2400] }
  };

  /* His one picture, asked for once, by the first place of his that comes near. */
  var asked = null;
  function picture(url) {
    if (!asked) asked = new Promise(function (ok, no) { var i = new Image(); i.onload = function () { ok(i); }; i.onerror = no; i.src = url; });
    return asked;
  }

  function Him(box, place, img) {
    var k = place.k, seen = place.seen, dpr = Math.min(3, window.devicePixelRatio || 1), c = doc.createElement('canvas'), g = c.getContext('2d'), due = 0, run = 0, me = this;
    var now = { eyes: 'eyes', arm: 2, look: 0, L: 0, R: 0 };
    c.width = Math.round(seen[2] * k * dpr); c.height = Math.round(seen[3] * k * dpr); c.className = 'him';
    c.style.width = seen[2] * k + 'px'; c.style.height = seen[3] * k + 'px'; c.style.marginLeft = (seen[0] - MID) * k + 'px';
    if (window.BloobyLight && place.light) { var l = window.BloobyLight(k * 412, { fade: (STANDS - seen[1]) * k + 14, under: place.light, wide: 1.5 }); l.className = 'him-light'; box.appendChild(l); }
    box.appendChild(c);

    function put(name, dx, turn, x, y) {
      var p = PARTS[name];
      g.save();
      if (turn) { g.translate(x, y); g.rotate(turn * Math.PI / 180); g.translate(-x, -y); }
      g.drawImage(img, p[0], p[1], p[2], p[3], p[4] + (dx || 0), p[5], p[2] / DOTS, p[3] / DOTS);
      g.restore();
    }
    function paint() {
      due = 0;
      var s = k * dpr;
      g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, c.width, c.height);
      g.setTransform(s, 0, 0, s, -seen[0] * s, -seen[1] * s); g.imageSmoothingQuality = 'high';
      put('line'); put('body'); put('smile'); put(now.eyes, now.look); put('rest'); put('wave' + now.arm);
      put('shoeL', 0, now.L, 338, 468); put('shoeR', 0, now.R, 408, 468);
    }
    function set(more) { for (var n in more) now[n] = more[n]; if (!due) due = window.requestAnimationFrame(paint); }

    /* One thing after another, for as long as this turn of his lasts: rest() ends it, whatever was going. */
    function after(ms, mine, then) { window.setTimeout(function () { if (mine === run) then(); }, ms); }
    function glide(ms, f, mine, then) {
      var from = 0;
      window.requestAnimationFrame(function step(t) {
        if (mine !== run) return;
        from = from || t;
        var q = Math.min(1, (t - from) / ms);
        f(q);
        if (q < 1) window.requestAnimationFrame(step); else then();
      });
    }
    function tap(foot, mine, then) {      // (up from its heel, and down)
      var way = foot === 'L' ? 1 : -1;
      glide(270, function (q) { var o = {}; o[foot] = 17 * way * Math.sin(Math.PI * Math.min(1, q * 1.02)); set(o); }, mine, function () { var o = {}; o[foot] = 0; set(o); then(); });
    }
    function go(list, i, mine) {
      var a = list[i % list.length], next = function () { go(list, i + 1, mine); };
      if (mine !== run) return;
      if (typeof a === 'number') return after(a, mine, next);
      if (a === 'blink') { set({ eyes: 'shut' }); return after(110, mine, function () { set({ eyes: 'eyes' }); next(); }); }
      if (a === 'wave') { (function one(n) { if (n === WAVE.length) return next(); set({ arm: WAVE[n] }); after(120, mine, function () { one(n + 1); }); })(0); return; }
      if (a === 'tapL' || a === 'tapR') return tap(a.charAt(3), mine, next);
      if (a.look !== undefined && a.look !== now.look) { var was = now.look; return glide(180, function (q) { set({ look: was + (a.look - was) * q * q * (3 - 2 * q) }); }, mine, next); }
      set(a); next();
    }
    me.rest = function () { run++; };
    me.live = function () { var mine = ++run; set({ look: 0, L: 0, R: 0, eyes: place.is.eyes, arm: place.is.arm }); if (still) return; go(place.does, 0, mine); if (place.feet) go(place.feet, 0, mine); };
    set(place.is);
  }

  function meet(box) {
    if (box._him) return;
    var place = PLACES[box.getAttribute('data-him')], him = null, seen = false;
    box._him = true;
    if (!place || !window.IntersectionObserver) { box.hidden = true; return; }
    function told() { if (him) { if (seen && !doc.hidden) him.live(); else him.rest(); } }
    var near = new IntersectionObserver(function (e) {
      if (!e[e.length - 1].isIntersecting) return;
      near.disconnect();
      // (Not come, he is no gap in the page either.)
      picture(box.getAttribute('data-him-from')).then(function (img) { him = new Him(box, place, img); told(); }, function () { box.hidden = true; });
    }, { rootMargin: '700px 0px' });
    near.observe(box);
    new IntersectionObserver(function (e) { var on = e[e.length - 1].isIntersecting; if (on !== seen) { seen = on; told(); } }, { threshold: 0.5 }).observe(box);
    doc.addEventListener('visibilitychange', told);
  }
  function look(root) { [].forEach.call((root || doc).querySelectorAll('[data-him]'), meet); }
  window.BloobyHim = { look: look };
  look(doc);
  var feed = doc.querySelector('[data-feed]');
  if (feed && window.MutationObserver) new MutationObserver(function () { look(feed); }).observe(feed, { childList: true });
})();
