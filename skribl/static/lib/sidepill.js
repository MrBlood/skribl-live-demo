/* THE PILL: a slider in a groove, in the bar of the Pad and Flip, on the side of the paper that is up (FUTURE.md 6az; the owner's own idea and pick,
 * Dec 28). The markup is _skribl_side_pill.html, the look sidepill.css. This file moves the card, and says which side is wanted.
 *
 * TWO WAYS TO MOVE IT. A word pressed is where it goes. Or the card is pushed, and THE PAPER GOES WITH IT: a third of the way across, the drawing is a third
 * gone and the words a third there. Let go past the middle, or flicked, it goes on; short of it, it comes back, and nothing has happened. The word it is on,
 * pressed, moves it a little and it comes back: that is the way it goes.
 *
 * THE PAPER IS TURNED BY lib/bloobside.js, WHICH COMES AFTER THE PAGE (_skribl_sides.html), so the card answers a finger by itself, at once, and the paper
 * joins it when that file is there. It is asked for as a finger comes down, before it has been a press. Where it cannot come, the card goes back.
 *
 *   SkriblSidePill.to(k)            the card goes to side k (0 the drawing, 1 its words) from wherever it stands
 *   SkriblSidePill.glide(e, ms, f)  an element on the same clock and by the same path as the card: f(0..1) is what it looks like on the way
 *   SkriblSidePill.MS               how long a whole way takes
 *   SkriblSidePill.whole()          the paper on whole pixels now, by whoever has just given it another size (lib/drawers.js): not a moment after it has landed
 *
 * AND THE PAPER LIES ON WHOLE PIXELS (rests, below), where it can be turned over. */
(function (global) {
  'use strict';
  var doc = global.document, el = doc.getElementById('sidePill');
  if (!el) return;
  var card = el.querySelector('.sp-card'), said = el.querySelector('.sp-said'), sides = [].slice.call(el.querySelectorAll('.sp-side'));
  var still = global.matchMedia ? global.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  // (At its words already, on a paper that opens on them: the page says so, _skribl_side_pill.html.)
  var MS = 340, STEPS = 24, side = +(sides[1].getAttribute('aria-pressed') === 'true'), at = side, run = null;

  // As a thing let go on a smooth table comes to rest: off at once, a long soft landing, no bounce.
  function settle(x) { return (1 - (1 + 7.5 * x) * Math.exp(-7.5 * x)) / (1 - 8.5 * Math.exp(-7.5)); }
  function glide(e, ms, f) {
    var list = [];
    for (var i = 0; i <= STEPS; i++) list.push(f(settle(i / STEPS)));
    return e.animate(list, { duration: ms, easing: 'linear', fill: 'both' });
  }
  // Where the card stands, and the words on it: they stay where they are as it goes by.
  function card_(x) { return 'translateX(' + (100 * x).toFixed(3) + '%)'; }
  function said_(x) { return 'translateX(' + (-50 * x).toFixed(3) + '%)'; }
  function put(x) {
    if (run) { run.all.forEach(function (a) { a.cancel(); }); run = null; }
    at = x; card.style.transform = x ? card_(x) : ''; said.style.transform = x ? said_(x) : '';
  }
  function now() {      // (on its way: read off its own clock, not off its box)
    if (!run) return at;
    var t = run.all[0].currentTime;
    return run.way(settle(Math.max(0, Math.min(1, (t == null ? run.ms : t) / run.ms))));
  }
  function move(ms, way, then) {
    if (still.matches || !card.animate) { put(way(1)); if (then) then(); return; }
    put(now());
    var r = run = { ms: ms, way: way, all: [glide(card, ms, function (e) { return { transform: card_(way(e)) }; }), glide(said, ms, function (e) { return { transform: said_(way(e)) }; })] };
    r.all[1].onfinish = function () { if (run !== r) return; put(way(1)); if (then) then(); };
  }
  function to(k) {
    side = k;
    sides.forEach(function (b, i) { b.setAttribute('aria-pressed', String(i === k)); });
    if (run && run.to === k) return;      // (on its way there already: a press moves it, and the paper that goes with it asks again)
    var from = now();
    if (Math.abs(from - k) < .001) return put(k);
    move(MS * (.35 + .65 * Math.abs(k - from)), function (e) { return from + (k - from) * e; });
    if (run) run.to = k;
  }
  // Pressed where it already is, it shows which way it goes.
  function nudge() {
    if (run || still.matches) return;
    var k = side;
    move(MS, function (e) { var d = .13 * Math.sin(Math.PI * e) * (1 - .35 * e); return k ? 1 - d : d; });
  }

  /* ---- A finger ---- */
  var f = null, pushed = false;
  function sidesOf() { return global.SkriblSides; }
  function ask(k) {      // (a promise: whether the paper went)
    to(k);
    return Promise.resolve(global.skriblSide ? global.skriblSide(k ? 'bloob' : 'skribl') : false).then(function (went) {
      var S = sidesOf();
      if (went === false && side === k && !(S && S.moving())) to(S && S.side() === 'bloob' ? 1 : 0);
      return went;
    });
  }
  el.addEventListener('pointerdown', function (e) {
    if (e.button || !e.isPrimary) return;
    pushed = false;
    f = { id: e.pointerId, x0: e.clientX, x: e.clientX, t: e.timeStamp, v: 0, k: side ? 0 : 1, half: card.getBoundingClientRect().width || 1, far: 0, on: null };
    // (Asked for now, so it is on its way before the press has been one. What did not come is said by the press, not here.)
    if (!sidesOf() && global.skriblLoadSides) global.skriblLoadSides().catch(function () { /* asked for again by the press */ });
  });
  el.addEventListener('pointermove', function (e) {
    if (!f || e.pointerId !== f.id) return;
    var way = f.k ? 1 : -1, d = (e.clientX - f.x0) * way;
    if (!pushed) {
      if (Math.abs(e.clientX - f.x0) < 4 || run) return;
      pushed = true;
      f.x0 += (d < 0 ? -4 : 4) * way; d = (e.clientX - f.x0) * way;      // (it starts from where it stands, not four px on)
      try { el.setPointerCapture(e.pointerId); } catch (x) { /* the finger has gone */ }
    }
    if (e.timeStamp > f.t) f.v = .6 * (e.clientX - f.x) * way / (e.timeStamp - f.t) + .4 * f.v;
    f.x = e.clientX; f.t = e.timeStamp;
    f.far = Math.max(0, Math.min(1, d / f.half));
    put(f.k ? f.far : 1 - f.far);
    goes(f);
  });
  // The paper, as far as the card: as soon as there is something to turn it, and never where it may not be turned.
  function goes(p) {
    if (p.on) return p.on.at(p.far);
    if (p.on === false) return;
    var S = sidesOf();
    if (S) { p.on = S.push(p.k ? 'bloob' : 'skribl') || false; if (p.on) p.on.at(p.far); }
    else if (!p.asked && global.skriblLoadSides) { p.asked = true; global.skriblLoadSides().then(function () { if (f === p) goes(p); }, function () { /* the press says so */ }); }
  }
  function up(e, off) {
    if (!f || e.pointerId !== f.id) return;
    var p = f; f = null;
    if (!pushed) return;
    setTimeout(function () { pushed = false; }, 0);      // (after the click it ends with, which is not a press)
    var goesOn = !off && p.on !== false && (p.far > .5 || p.v > .25);
    if (!goesOn) { to(side); if (p.on) p.on.back(); return; }
    if (p.on) { to(p.k); p.on.go(); } else ask(p.k);
  }
  el.addEventListener('pointerup', function (e) { up(e, false); });
  el.addEventListener('pointercancel', function (e) { up(e, true); });
  // (Pressed while somebody writes: the field keeps its focus until the press has been a press.)
  el.addEventListener('mousedown', function (e) { e.preventDefault(); });
  el.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.sp-side'), k = sides.indexOf(b);
    if (k < 0 || pushed) return;
    var S = sidesOf();
    if (k === side && !(S && S.moving())) return nudge();
    ask(k);
  });

  /* THE PAPER LIES ON WHOLE PIXELS, where it can be turned over. In the middle of a phone it may come to lie on half of one (25.5 on an iPhone 17). At rest every
     engine draws it on the nearest; as one side fades over the other an iPhone's may draw them where they are, and the drawing hopped by a third of a pixel
     (Dec 27). ONLY ONCE IT RESTS, so a drawer that carries it is not followed frame by frame; and always the same way from where it would lie by itself, so it
     comes back to where it was. The early fit did it before the first frame (lib/chromefit.js whole). */
  var frame = doc.querySelector('.canvas-wrap, .flip-wrap'), host = frame && frame.parentNode, calm = 0;
  function whole() { return !!(frame && global.SkriblChromeFit) && !global.scrollY && global.getComputedStyle(host).transform === 'none' && global.SkriblChromeFit.whole(frame); }
  function rests() {
    clearTimeout(calm);
    calm = setTimeout(function () {
      if ([host, frame].some(function (e) { return e.getAnimations && e.getAnimations().length; })) rests(); else whole();
    }, 160);
  }
  if (frame && global.SkriblChromeFit && typeof global.ResizeObserver !== 'undefined') {
    var ro = new global.ResizeObserver(rests);
    ro.observe(frame); ro.observe(host); ro.observe(doc.querySelector('.header'));
    global.addEventListener('resize', rests);
    doc.addEventListener('transitionend', function (e) { if (/^(transform|left)$/.test(e.propertyName) && e.target.contains(frame)) rests(); });
  }

  global.SkriblSidePill = { to: to, glide: glide, MS: MS, now: now, el: el, whole: whole };
})(window);
