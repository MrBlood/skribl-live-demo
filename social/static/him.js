/* BLOOBY, WHERE HE TURNS UP AND STAYS A WHILE (the owner's yeses, Dec 30, to "Where Blooby turns up"; leap.js is the one that only passes through). A place of
 * his is an element that says which: <span data-him="home" data-him-from="brand/him.webp">. He comes to it when it is near, and is alive while it is in sight and
 * the page is; out of sight he rests, and nothing of him runs.
 *
 * HE IS HIS OWN STROKES, IN PIECES (brand/him.webp, harness/tools/blooby.py parts, which writes PARTS below too): his body, an arm at his side and the other in
 * three moments of a wave, his eyes, his smile, his shoes, the line he stands on and his round hand, laid on one canvas as they were drawn. So he can look about,
 * blink and wave and still be drawn by hand. Never fingers, never legs, and nothing in his shoes.
 *
 * WHAT HE DOES IN A PLACE IS A LIST (PLACES): a number waits that long, a name is a thing he does, and { ... } is how he is from then on. With no motion wanted
 * he stands there as he is and does nothing. In the dark there is a soft light behind him (backlight.js; --him-lit, social.css).
 *
 * BEHIND SOMETHING (a place that says what he is `over`): what is under its edge isn't seen, and a press goes through him to it. His round hands are on it only
 * where it is a thing that can be held on to, and only while all of his face is over it: a hand at each side of a little of him, or at each end of a line, is a
 * small car on two wheels. A finger near him, or a mouse, and he ducks.
 *
 * HE HOLDS A DRAWING UP (data-him-holds, its sharp picture; data-him-size, how big it is in his hands) by its top corners, as he holds his card on the Home
 * Screen's icon, the drawing whole whatever its shape, and comes up from the foot of his box with it.
 *
 *   BloobyHim.look(root)     every place of his in `root` that has not been met yet (a page's own are met as it comes; Home's feed is watched) */
(function () {
  'use strict';
  var PARTS = {body: [0, 0, 494, 574, 249, 186], wave0: [494, 0, 320, 312, 453, 157], wave1: [0, 574, 208, 386, 452, 120], wave2: [208, 574, 176, 372, 439, 126], rest: [384, 574, 142, 308, 218, 287], smile: [526, 574, 118, 58, 331, 322], hm: [644, 574, 82, 20, 335, 330], eyes: [726, 574, 132, 70, 332, 265], shut: [0, 960, 138, 30, 329, 280], glad: [138, 960, 138, 42, 330, 275], shoeL: [276, 960, 110, 72, 300, 462], shoeR: [386, 960, 104, 70, 394, 463], hand: [490, 960, 112, 116, 344, 294], line: [0, 1076, 566, 50, 228, 492]};
  var doc = document, DOTS = 2, MID = 372, STANDS = 496;      // (dots to a px of his own canvas; his middle on it; the foot of his shoes)
  var LOW = 180, FACE = 1.26, HANDS = [296, 448], GROUND = 504;      // (behind an edge: just over the top of him; how far up all of his face is; where his hands take hold; the middle of his line)
  var still = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var WAVE = [1, 0, 1, 2], ABOUT = [420, { look: -8 }, 560, { look: 8 }, 520, 'blink', 240, { look: 0 }, 700, 'blink'];

  var PLACES = {
    /* THE END OF HOME ("You're caught up with the people you follow"), NOW AND THEN (turn(), below): he stands on his own line, as on his card, waves, has a look
       about, and taps his feet. */
    home: { k: 0.38, now: 'blooby.met', seen: [200, 108, 424, 410], light: 34, is: { eyes: 'eyes', arm: 2 },
      does: [700, { eyes: 'glad' }, 'wave', 'wave', 400, { eyes: 'eyes' }, 1200, 'blink', 900, { look: -7 }, 1100, { look: 6 }, 900, { look: 0 }, 400, { eyes: 'glad' }, 1700, { eyes: 'eyes' }, 2600],
      feet: [900, 'tapL', 130, 'tapR', 130, 'tapL', 130, 'tapR', 2400] },
    /* AN EMPTY PLACE (nothing in Activity, no letters yet), AND HE IS WAITING TOO (the owner, Dec 30: "ho hum nothing here rather than Blooby saying hey what's up. Not
       sad but a little expectant"; and of three ways to, "Tapping the button. That's good"): he looks over the button for what there might be, comes up with his hands on
       it and his mouth level, and taps it, looks aside and back, blinks once ("Maybe blink once"), looks up to where the first one would be, and sighs. */
    button: { k: 0.42, seen: [128, 78, 496, 276], over: 322, holds: true, mouth: 'hm', stands: 1.33, light: 34, first: [450],
      comes: ['light', 250, 'peek', 350, { ms: 260, look: -8 }, 560, { ms: 300, look: 8 }, 480, { ms: 220, look: 0 }, 400, { mouth: 'hm' }, 'lean', 700],
      does: ['pat', 130, 'pat', 130, 'pat', 650, { ms: 320, look: 8, low: -2 }, 1000, { ms: 300, look: 0, low: 0 }, 260, { eyes: 'shut' }, 200, { eyes: 'eyes' }, 500, { ms: 380, look: -5, low: -8 }, 1200, { ms: 320, look: 0, low: 0 }, 300,
        { ms: 650, up: 1.25 }, 260, { ms: 900, up: 1.33 }, 450] }
  };
  /* THE FIRST TIME SOMEBODY DRAWS BACK ON YOU: he comes up holding theirs, still, and blinks with happy eyes, twice and then a long one. */
  PLACES.holding = { k: 0.68, light: 20, first: [250, 'light', 250, 'come', 650, 'beam', 170, 'beam', 1500, { eyes: 'glad' }, 1300, { eyes: 'eyes' }, 1400],
    does: ['beam', 2300, 'blink', 2100, { eyes: 'glad' }, 1300, { eyes: 'eyes' }, 1700] };
  /* OUT OF THE STUDIO (cloth.js, which has the cloth): he looks over the top of a covered piece, takes hold, has a look down at it, and pulls, and is gone behind it with
     the cloth; or, where he is between the cloth and the paper (curtain), holds on and goes down with it. */
  PLACES.cloth = { k: 0.5, seen: [128, 78, 496, 276], over: 322, holds: true, light: true, shy: false, does: [1e6],
    first: [250, 'light', 200, 'peek', 240, 'lean', 180, { ms: 220, low: 9 }, 440, { ms: 220, low: 0 }, 240, 'blink', 220, 'pull'] };
  PLACES.curtain = Object.assign({}, PLACES.cloth, { k: 0.8, light: false, stays: true });
  /* ...and where there is no button (a new Studio, no letters and nobody yet to write one to) it is his own line he looks over, drawn first, and taps with the one hand (one
     at each end of a line is a small car on two wheels). */
  PLACES.line = Object.assign({}, PLACES.button, { line: true, seen: [128, 78, 496, 288], holds: 'one', light: 16, first: [300, 'line', 250] });

  function load(url) { return new Promise(function (ok, no) { var i = new Image(); i.onload = function () { ok(i); }; i.onerror = no; i.src = url; }); }
  /* His one picture, asked for once, by the first place of his that comes near. */
  var asked = null;
  function picture(url) { return asked || (asked = load(url)); }
  function out(q) { return 1 - Math.pow(1 - q, 3); }
  function tell(box, what) { box.dispatchEvent(new CustomEvent('him', { detail: what })); }
  function part(t, from, ms) { return Math.max(0, Math.min(1, (t - from) / ms)); }      // (how far into a piece of a movement it is)

  function Him(box, place, img, theirs) {
    var k = place.k, seen = place.seen, edge = place.over, size = theirs && box.getAttribute('data-him-size').split(' ').map(function (v) { return v / k; }), PAPER = 330;
    if (theirs) seen = [MID - Math.max(size[0] + 64, 260) / 2, PAPER + size[1] + 18 / k - box.offsetHeight / k, Math.max(size[0] + 64, 260), box.offsetHeight / k];      // (18px under the paper, whatever is over him)
    var dpr = Math.min(3, window.devicePixelRatio || 1), c = doc.createElement('canvas'), g = c.getContext('2d'), due = 0, run = 0, me = this;
    var DOWN = { eyes: 'eyes', mouth: 'smile', look: 0, low: 0, up: 0, holdL: 0, holdR: 0, pat: 0 };
    var now = edge ? Object.assign({ line: 0 }, DOWN) : { eyes: 'eyes', arm: 2, look: 0, L: 0, R: 0, up: 0 };
    c.width = Math.round(seen[2] * k * dpr); c.height = Math.round(seen[3] * k * dpr); c.className = 'him';
    c.style.width = seen[2] * k + 'px'; c.style.height = seen[3] * k + 'px'; c.style.marginLeft = (seen[0] - MID) * k + 'px';
    if (edge) c.style.bottom = (edge - seen[1] - seen[3]) * k + 'px';      // (its edge is the foot of its box, and his hands lie over that)
    if (window.BloobyLight && place.light) {
      var low = edge ? (place.light === true ? 0 : place.light) : theirs ? 120 - size[1] * k : 26;      // (how far its foot is under his box's: round his face and his hands, where he holds something up)
      var l = theirs ? window.BloobyLight(k * 290, { fade: size[1] * k + 154, under: low, wide: 1.7, mid: size[1] * k + 30 }) : edge ? window.BloobyLight(k * 290, { fade: 295 * k, under: low, wide: 2, mid: 38 * k }) : window.BloobyLight(k * 412, { fade: (STANDS - seen[1]) * k + 14, under: place.light, wide: 1.5 });
      l.className = 'him-light'; l.style.bottom = -low + 'px'; box.appendChild(l);
    }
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
      if (edge) return behind();
      if (theirs) return holding();
      put('line'); put('body'); put('smile'); put(now.eyes, now.look); put('rest'); put('wave' + now.arm);
      put('shoeL', 0, now.L, 338, 468); put('shoeR', 0, now.R, 408, 468);
    }
    /* Theirs, whole, on a paper with his own ink round it, and a hand at each of its top corners. */
    function holding() {
      var w = size[0], h = size[1], x = MID - w / 2, r = 12 / k, line = 3 / k;
      function sheet(by) { var a = x - by, b = PAPER - by, c = x + w + by, d = PAPER + h + by, q = r + by; g.beginPath(); g.moveTo(a + q, b); g.arcTo(c, b, c, d, q); g.arcTo(c, d, a, d, q); g.arcTo(a, d, a, b, q); g.arcTo(a, b, c, b, q); g.closePath(); }
      g.translate(0, (1 - now.up) * seen[3]);
      put('body'); put(now.eyes, now.look);
      g.save(); sheet(line); g.fillStyle = '#1f1b2e'; g.fill(); sheet(0); g.clip(); g.fillStyle = '#f6f2ea'; g.fill(); g.drawImage(theirs, x, PAPER, w, h); g.restore();
      [x, x + w].forEach(function (at) { g.save(); g.translate(at - MID, PAPER + 4 - 323); put('hand'); g.restore(); });
    }
    function top(x) { return edge - (place.line ? 7 * Math.sin((x - 232) / 276 * 2 * Math.PI) : 0); }      // (his line has the lie blooby.py drew it with)
    function hand(x, s, off) { if (s > 0.2) { g.save(); g.translate(x, top(x) + 1 - 13 * (off || 0)); g.scale(s, s); g.translate(-MID, -edge - 1); put('hand'); g.restore(); } }
    function behind() {
      var x = seen[0], end = x + seen[2];
      g.save(); g.beginPath(); g.moveTo(x, seen[1]);
      for (; x <= end; x += 8) g.lineTo(x, top(x));
      g.lineTo(end, seen[1]); g.clip();
      g.translate(0, (1 - now.up) * (edge - LOW));
      put('body'); put(now.mouth); g.save(); g.translate(0, now.low); put(now.eyes, now.look); g.restore();
      g.restore();
      if (place.line) { var p = PARTS.line; g.save(); g.beginPath(); g.rect(p[4], edge - 40, p[2] / DOTS * now.line, 80); g.clip(); g.translate(0, edge - GROUND); put('line'); g.restore(); }
      hand(HANDS[0], now.holdL); hand(HANDS[1], now.holdR, now.pat);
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
    function rise(to, ms, mine, then) {      // (from wherever he is: past where he will be, and back; right up, and his hands take hold, one and then the other)
      var was = now.up, l = now.holdL, r = now.holdR;
      glide(ms, function (q) {
        var o = { up: was + (to - was) * (q < 1 ? 1 - Math.exp(-6.2 * q) * Math.cos(q * 9.4) : 1) };
        if (to > 1 && place.holds) { if (place.holds === true) o.holdL = Math.max(l, out(part(q * ms, 110, 130))); o.holdR = Math.max(r, out(part(q * ms, 240, 130))); }
        set(o);
      }, mine, then);
    }
    function duck(ms, mine, then) {      // (his head first, and then his hands let go)
      var was = now.up, l = now.holdL, r = now.holdR, all = ms + 110;
      set({ eyes: 'eyes', pat: 0 });
      glide(all, function (q) { var h = 1 - part(q * all, ms, 110); set({ up: was * (1 - Math.pow(part(q * all, 0, ms), 3)), holdL: l * h, holdR: r * h }); }, mine, function () { set(DOWN); box.classList.remove('is-lit'); then(); });
    }
    /* What he does is told to whoever has the rest of it: 'peek' and 'pull' as they begin, 'here' once he is made and 'none' where he isn't coming (cloth.js). */
    function pull(mine, then) {      // (a little up, and away behind it, his hands letting go as it passes)
      var was = now.up, held = now.holdL;
      tell(box, 'pull');
      if (place.stays) return then();
      glide(710, function (q) {
        var t = q * 710, h = held * (1 - part(t, 150, 60));
        set({ up: t < 150 ? was + 0.05 * q * q * 22 : (was + 0.05) * (1 - part(t, 150, 215)), holdL: h, holdR: h });
      }, mine, function () { set(DOWN); box.classList.remove('is-lit'); then(); });
    }
    function go(list, i, mine, then) {
      if (mine !== run) return;
      if (then && i === list.length) return then();
      var a = list[i % list.length], next = function () { go(list, i + 1, mine, then); };
      if (typeof a === 'number') return after(a, mine, next);
      if (a === 'come') { var low = now.up; return glide(780, function (q) { set({ up: low + (1 - low) * out(q) }); }, mine, next); }
      if (a === 'beam') { set({ eyes: 'glad' }); return after(230, mine, function () { set({ eyes: 'eyes' }); next(); }); }
      if (a === 'blink') { set({ eyes: 'shut' }); return after(110, mine, function () { set({ eyes: 'eyes' }); next(); }); }
      if (a === 'wave') { (function one(n) { if (n === WAVE.length) return next(); set({ arm: WAVE[n] }); after(120, mine, function () { one(n + 1); }); })(0); return; }
      if (a === 'tapL' || a === 'tapR') return tap(a.charAt(3), mine, next);
      if (a === 'light') { box.classList.add('is-lit'); return next(); }
      if (a === 'line') return now.line === 1 ? next() : glide(420, function (q) { set({ line: q * q * (3 - 2 * q) }); }, mine, next);
      if (a === 'peek') { tell(box, 'peek'); return rise(1, 600, mine, next); }
      if (a === 'pull') return pull(mine, next);
      if (a === 'lean') return rise(place.stands || FACE, 560, mine, next);
      if (a === 'pat') return glide(170, function (q) { set({ pat: Math.sin(Math.PI * q) }); }, mine, next);      // (his hand up off it, and down)
      if (a === 'duck') return duck(180, mine, next);
      if (a.ms) {      // (how he is, glided to: as many of them at once as are said)
        var from = {}, n; for (n in a) if (n !== 'ms') from[n] = now[n];
        return glide(a.ms, function (q) { var o = {}, e = q * q * (3 - 2 * q); for (n in from) o[n] = from[n] + (a[n] - from[n]) * e; set(o); }, mine, next);
      }
      if (a.look !== undefined && a.look !== now.look) { var was = now.look; return glide(180, function (q) { set({ look: was + (a.look - was) * q * q * (3 - 2 * q) }); }, mine, next); }
      set(a); next();
    }

    /* NEAR HIM, AND HE DUCKS, and comes up again once it has gone: a finger put down by him, or a mouse, for as long as it stays there. */
    var alive = false, hid = false, by = false;
    function near(e) { var r = c.getBoundingClientRect(), x = e.clientX - r.left - (MID - seen[0]) * k, y = e.clientY - r.top - (edge - seen[1]) * k; return Math.abs(x) < 96 && y > -110 && y < 60; }
    function startled() {
      if (!alive || hid || (place.line && now.line < 1)) return;
      var mine = ++run;
      hid = true;
      duck(120, mine, function wait() { after(by ? 400 : 1900, mine, function () { if (by) return wait(); hid = false; come([], mine); }); });
    }
    if (edge && !still && place.shy !== false) {
      doc.addEventListener('pointerdown', function (e) { if (near(e)) startled(); }, { passive: true });
      doc.addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse' && alive) { by = near(e); if (by) startled(); } }, { passive: true });
      doc.documentElement.addEventListener('mouseleave', function () { by = false; });
    }

    box.addEventListener('him-hurry', function () { if (alive && !still) { var mine = ++run; go(['pull'], 0, mine, function () { go(place.does, 0, mine); }); } });
    /* He comes (`before`: what is only the first time's), and then does what he does there. */
    function come(before, mine) { go(before.concat(place.comes || []), 0, mine, function () { go(place.does, 0, mine); }); }

    me.rest = function (gone) {      // (gone: nobody can see him at all, so he goes down as he is)
      run++; alive = false;
      if (gone && edge && !still) { Object.assign(now, DOWN); box.classList.remove('is-lit'); paint(); }
    };
    me.live = function () {
      var mine = ++run;
      if (edge) {
        alive = true; hid = false;
        if (still) { box.classList.add('is-lit'); return set({ up: place.stands || FACE, holdL: place.holds === true ? 1 : 0, holdR: place.holds ? 1 : 0, mouth: place.mouth || 'smile', line: 1 }); }
        if (now.up > 0.02) return rise(place.stands || FACE, 300, mine, function () { set({ mouth: place.mouth || 'smile', look: 0, low: 0, pat: 0 }); go(place.does, 0, mine); });      // (part of him was in sight all along)
        return come(place.first, mine);
      }
      if (theirs) {
        if (still) { box.classList.add('is-lit'); return set({ up: 1, eyes: 'glad' }); }
        return go(now.up === 1 ? place.does : place.first, 0, mine, function () { go(place.does, 0, mine); });
      }
      if (place.now) after(1500, mine, function () { try { window.localStorage.setItem(place.now, String(Date.now())); } catch (e) { /* (turn() asked the same: he isn't here) */ } });
      set({ look: 0, L: 0, R: 0, eyes: place.is.eyes, arm: place.is.arm }); if (still) return; go(place.does, 0, mine); if (place.feet) go(place.feet, 0, mine);
    };
    set(place.is || {});
  }

  /* HE IS RARE (the owner, Dec 30: "things that we do a lot we don't want Blooby showing up repeatedly.  He should be sparse, but well placed at unique moments").
   * The end of Home is come to every day, so he is there a week or more after he was last met there, on this device, and between the line is as it was before
   * him. Where nothing can be kept he never is. And it doesn't change under anybody's eyes: with that line on the screen as it comes, it stays as it is. */
  var WEEK = 6048e5;
  function turn(box, place) {
    var last;
    try { last = +window.localStorage.getItem(place.now) || 0; window.localStorage.setItem(place.now, String(last)); } catch (e) { return; }
    if (Date.now() - last >= WEEK && box.parentNode.getBoundingClientRect().top > window.innerHeight) box.parentNode.classList.add('is-his');
  }
  function meet(box) {
    if (box._him) return;
    var place = PLACES[box.getAttribute('data-him')], him = null, seen = false, gone = true;
    box._him = true;
    if (place && place.now) turn(box, place);
    if (!place || !window.IntersectionObserver) { box.hidden = true; return; }
    function told() { if (him) { if (seen && !doc.hidden) him.live(); else him.rest(gone || doc.hidden); } }
    var near = new IntersectionObserver(function (e) {
      if (!e[e.length - 1].isIntersecting) return;
      near.disconnect();
      // (Not come, he is no gap in the page either.)
      var holds = box.getAttribute('data-him-holds');
      Promise.all([picture(box.getAttribute('data-him-from')), holds && load(holds)]).then(function (got) { him = new Him(box, place, got[0], got[1]); tell(box, 'here'); told(); }, function () { box.hidden = true; tell(box, 'none'); });
    }, { rootMargin: '700px 0px' });
    near.observe(box);
    new IntersectionObserver(function (e) {
      var r = e[e.length - 1].intersectionRatio, on = r >= 0.5, off = r === 0;
      if (on !== seen || off !== gone) { var was = seen; seen = on; gone = off; if (on !== was || off) told(); }
    }, { threshold: [0, 0.5] }).observe(box);
    doc.addEventListener('visibilitychange', told);
  }
  function look(root) { [].forEach.call((root || doc).querySelectorAll('[data-him]'), meet); }
  window.BloobyHim = { look: look };
  look(doc);
  var feed = doc.querySelector('[data-feed]');
  if (feed && window.MutationObserver) new MutationObserver(function () { look(feed); }).observe(feed, { childList: true });
})();
