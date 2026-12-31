/* LET IT BLINK (Your face, _face.html; blink.py; moving profile pictures, Dec 31): your face, large, and your eyes drawn once more on it, closed.
 *
 * TWO LINES, AND THAT IS ALL OF IT. What is under a line goes as the line is drawn (Skribl's lib/faceframe.js under()), so nobody rubs anything out; an eye that
 * was painted where there is nothing under it takes the colour round it, as a lid does, and leaves no hole; and it is
 * whatever they draw: a wink, a smile, a tongue. The pen is in the inks the face was drawn in, as wide as its own lines are, and the slider says otherwise: with
 * a broad one a painted eye is painted over, and with the paper's own colour anything is. Undo gives back a line and what went for it.
 *
 * KEPT BESIDE THE FACE (blink.py), which is not touched and not posted again; then your page, where it draws itself and blinks as it does for everyone. Put away
 * by a slip, or gone with the page, the lines are there when the step comes up again; and so is what was stopped, to be used again.
 *
 * The sheet and its glide are profile.js's (wrap._faceSheet); what paints and what is sent, Skribl's (lib/faceblink.js). It says nothing of its own ([data-word]).
 */
(function () {
  'use strict';
  var doc = document, wrap = doc.getElementById('faceSheet'), S = wrap && wrap._faceSheet, F = window.SkriblFaceFrame, B = window.SkriblFaceBlink;
  var door = wrap && wrap.querySelector('[data-face-blink]'), step = wrap && wrap.querySelector('[data-step=blink]');
  if (!S || !door || !step || !F || !F.under || !B) return;
  function q(s) { return step.querySelector(s); }
  var stage = q('[data-blink-stage]'), art = q('[data-blink-face]'), cv = q('[data-blink-ink]'), inks = q('[data-blink-inks]'), slide = q('[data-blink-pen]'), use = q('[data-blink-use]'), stop = q('[data-blink-stop]'), back = q('[data-blink-back]');
  var still = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  var api = (wrap.getAttribute('data-skribl') || '').replace(/\/+$/, ''), face = wrap.getAttribute('data-face') || '';
  var drawing = null, W = 707, H = 707, k = 1, box = null, lines = [], cur = null, gone = [], ink = '', wide = 12, undo = null, sending = false, kept = door.getAttribute('data-kept') || '';

  /* NOT LOST WITH THE PAGE, which a phone lets go as it likes: lines not kept yet are noted on this device, for this face alone and over what is kept of it now
     (eyes kept since, from another device, are not drawn over by them), till they are kept or taken back. What was stopped is noted the same. */
  var NOTED = 'blooby.blink.v1';
  function note(on) { try { if (on && lines.length) window.localStorage.setItem(NOTED, JSON.stringify({ face: face, over: kept, blink: B.said(lines, gone) })); else window.localStorage.removeItem(NOTED); } catch (e) { /* this page alone, then */ } }
  function noted() { try { var n = JSON.parse(window.localStorage.getItem(NOTED)); return n && n.face === face && n.over === kept ? B.read(n.blink) : null; } catch (e) { return null; } }

  /* ---- The face, as its own page has it already ---- */
  function get() {
    var there = [].slice.call(doc.querySelectorAll('[data-skribl-face]')).filter(function (f) { return f._skriblDrawing && f.getAttribute('data-skribl-id') === face; })[0];
    if (there) return Promise.resolve(there._skriblDrawing);
    return fetch(api + '/' + encodeURIComponent(face), { credentials: 'same-origin' }).then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then(function (b) { return (b && (b.skribl || b.payload)) || b; });
  }
  S.regrow(function () { door.hidden = false; });
  door.addEventListener('click', function () {
    if (S.isSaving() || sending) return;
    S.say('doors', '');
    (drawing ? Promise.resolve(drawing) : get()).then(function (p) {
      if (!drawing) begin(p);
      S.go('blink'); size(); ready();
    }).catch(function () { S.say('doors', S.word('open_failed')); });
  });

  function begin(p) {
    var f = (p.frames || [])[0] || p, by = {}, kept_ = noted() || B.read(kept);
    drawing = p; W = +p.canvasSize.cssWidth; H = +p.canvasSize.cssHeight;
    // ITS OWN INKS, the ones most of it is drawn in; the pen begins in the darkest, as wide as that one's lines are.
    (f.strokes || []).forEach(function (q) { var c = plain(q.color); if (c && !q.erase) (by[c] = by[c] || []).push(+q.size || 1); });
    var all = Object.keys(by).sort(function (a, b) { return by[b].length - by[a].length; }).slice(0, 6), dark = all.slice().sort(function (a, b) { return light(a) - light(b); })[0] || '#1f1b2e';
    all.sort(function (a, b) { return (b === dark) - (a === dark); });
    if (!all.length) all = [dark];
    // AND THE PAPER, last: a face that is all one line (a snail) has nothing under a new one to go, so its horns are painted out with the paper it is on.
    var paper = plain((f.background || p.background || {}).color) || '#f6f2ea';
    if (all.indexOf(paper) < 0) all.push(paper);
    var of = (by[dark] || [12]).slice().sort(function (a, b) { return a - b; });
    wide = Math.max(3, Math.min(60, of[of.length >> 1]));
    inks.textContent = '';
    all.forEach(function (c) { var b = doc.createElement('button'); b.type = 'button'; b.className = 'blink-dot'; b.style.setProperty('--dot', c); b.setAttribute('data-ink', c); b.setAttribute('aria-label', c); inks.appendChild(b); });
    undo = doc.createElement('button'); undo.type = 'button'; undo.className = 'icon-btn blink-undo'; undo.setAttribute('aria-label', S.word('undo')); undo.innerHTML = '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M9 14 4.5 9.5 9 5"/><path d="M5 9.5h9a5.5 5.5 0 0 1 0 11h-1.5"/></svg>'; inks.appendChild(undo);
    undo.addEventListener('click', function () { if (sending) return; lines.pop(); change(); });
    pick(dark); slide.value = String(Math.round(1000 * Math.log(wide / 2) / Math.log(60)));
    if (kept_) { lines = kept_.lines; gone = kept_.gone; }
  }
  function plain(c) {      // #rrggbb of an ink, however see-through; '' of what is not one
    var m = /^#([0-9a-f]{6})/i.exec(c || '') || null, r = !m && /^rgba?\((\d+)[, ]+(\d+)[, ]+(\d+)/.exec(c || '');
    return m ? '#' + m[1].toLowerCase() : r ? '#' + [1, 2, 3].map(function (i) { return ('0' + (+r[i]).toString(16)).slice(-2); }).join('') : /^#[0-9a-f]{3}$/i.test(c || '') ? '#' + c.slice(1).replace(/./g, '$&$&').toLowerCase() : '';
  }
  function light(c) { return parseInt(c.slice(1, 3), 16) * 0.3 + parseInt(c.slice(3, 5), 16) * 0.59 + parseInt(c.slice(5, 7), 16) * 0.11; }
  function pick(c) { ink = c; [].forEach.call(inks.querySelectorAll('[data-ink]'), function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-ink') === c ? 'true' : 'false'); }); }
  inks.addEventListener('click', function (e) { var b = e.target.closest('[data-ink]'); if (b) pick(b.getAttribute('data-ink')); });
  slide.addEventListener('input', function () { wide = 2 * Math.pow(60, +slide.value / 1000); });

  /* ---- What is seen: the face with what went gone (and going), and the lines over it ---- */
  var was = null, now = null, t0 = 0, raf = 0, asked = 0, seen = Promise.resolve();
  function size() {
    var d = Math.min(3, window.devicePixelRatio || 1), n = Math.round(stage.clientWidth * d);
    if (!n || !drawing) return;
    box = box || doc.querySelector('[data-skribl-face-maker] .skribl-inline');
    if (cv.width !== n) { art.width = art.height = cv.width = cv.height = n; k = n / Math.min(W, H); now = null; look(); }
  }
  // The face without the lines that went, painted by its own player's engine; the one before it goes as this one comes.
  function look() {
    var mine = ++asked;
    if (!box) return;
    seen = new Promise(function (done) {
      function come(c) { if (mine === asked && c) { was = now; now = c; t0 = 0; if (!raf) raf = requestAnimationFrame(show); } done(); }
      B.painted(box, drawing, gone.map(num), [], Math.min(2, k), function (c) {
        if (mine !== asked || !c) return done();
        gone = lids(c, gone.map(num));
        if (gone.every(function (i) { return !i.length; })) come(c); else B.painted(box, drawing, gone, [], Math.min(2, k), come);
      });
    });
    draw();
  }
  function num(i) { return i.length ? i[0] : i; }
  /* A LID IS THE COLOUR OF THE FACE ROUND IT. Where the lines of an eye are gone from `c` and what shows there is not what is round it (a painted face has nothing
     under its eyes), they stay, in the colour that is. Asked of the picture: a ring of places round the eye, and some in it. */
  function lids(c, all) {
    var g = c.getContext('2d', { willReadFrequently: true }), s = c.width / W, eyes = [], old = [];
    ((drawing.frames || [])[0] || drawing).strokes.forEach(function (q, i) { if (q.start || !i) old.push([Infinity, Infinity, -Infinity, -Infinity]); var b = old[old.length - 1], r = (q.size || 0) / 2; b[0] = Math.min(b[0], q.x - r); b[1] = Math.min(b[1], q.y - r); b[2] = Math.max(b[2], q.x + r); b[3] = Math.max(b[3], q.y + r); });
    all.forEach(function (i) {
      var e = { at: old[i].slice(), of: [i] };
      eyes = eyes.filter(function (o) { if (o.at[0] > e.at[2] || o.at[2] < e.at[0] || o.at[1] > e.at[3] || o.at[3] < e.at[1]) return true; e.at = [Math.min(o.at[0], e.at[0]), Math.min(o.at[1], e.at[1]), Math.max(o.at[2], e.at[2]), Math.max(o.at[3], e.at[3])]; e.of = e.of.concat(o.of); return false; });
      eyes.push(e);
    });
    // How much of an oval round (or in) an eye is of which colour: `low`, the cheek's side of it counts twice, since over an eye there may be hair.
    function tell(e, far, low) {
      var n = {}, all = 0, cx = (e.at[0] + e.at[2]) / 2, cy = (e.at[1] + e.at[3]) / 2, rx = (e.at[2] - e.at[0]) / 2, ry = (e.at[3] - e.at[1]) / 2;
      far.forEach(function (f) { for (var a = 0; a < 6.28; a += 0.26) {
        var x = Math.round((cx + Math.cos(a) * (rx * f[0] + f[1])) * s), y = Math.round((cy + Math.sin(a) * (ry * f[0] + f[1])) * s), w = low && Math.sin(a) > -0.3 ? 2 : 1;
        if (x < 0 || y < 0 || x >= c.width || y >= c.height) continue;
        var d = g.getImageData(x, y, 1, 1).data, h = d[3] < 128 ? '' : '#' + [d[0], d[1], d[2]].map(function (v) { return ('0' + v.toString(16)).slice(-2); }).join('');
        n[h] = (n[h] || 0) + w; all += w;
      } });
      return { most: Object.keys(n).sort(function (p, q) { return n[q] - n[p]; })[0] || '', of: function (h) { return (n[h] || 0) / (all || 1); } };
    }
    var out = {};
    eyes.forEach(function (e) {
      var round = tell(e, [[1, 4], [1, 8]], true), here = tell(e, [[0.2, 0], [0.5, 0], [0.75, 0]]).most, hole = round.most && round.most !== here && round.of(here) < 0.25;      // (what shows there is about it too: no hole)
      e.of.forEach(function (i) { out[i] = hole ? [i, round.most] : i; });
    });
    return all.map(function (i) { return out[i]; });
  }
  function lay(g, c, a) { var m = Math.min(c.width, c.height); g.globalAlpha = a; g.drawImage(c, (c.width - m) / 2, (c.height - m) / 2, m, m, 0, 0, art.width, art.height); g.globalAlpha = 1; }
  function show(t) {
    raf = 0; t0 = t0 || t;
    var a = was && !still.matches ? 1 - Math.min(1, (t - t0) / 220) : 0, g = art.getContext('2d');
    g.clearRect(0, 0, art.width, art.height); g.imageSmoothingQuality = 'high'; lay(g, now, 1); if (a > 0) lay(g, was, a);
    if (a > 0) raf = requestAnimationFrame(show); else was = null;
  }
  function draw() {
    var g = cv.getContext('2d');
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); g.setTransform(k, 0, 0, k, -(W - Math.min(W, H)) / 2 * k, -(H - Math.min(W, H)) / 2 * k);
    lines.concat(cur ? [cur] : []).forEach(function (l) { B.pen(g, l); });
  }
  function change() {
    var g = drawing ? F.under(drawing, lines) : [];
    if (g.join() !== gone.map(num).join()) { gone = g; look(); } else draw();
    note(true); ready();
  }
  function ready() {
    var none = !lines.length;
    use.disabled = none || sending; if (undo) undo.disabled = none; stop.hidden = !kept;
  }

  /* ---- The pen: one finger at a time, and one whose lift never came is gone (sign.js says why) ---- */
  var id = null, touch = null, fresh = false;
  function at(e) { var r = cv.getBoundingClientRect(), m = Math.min(W, H); return [(e.clientX - r.left) / r.width * m + (W - m) / 2, (e.clientY - r.top) / r.height * m + (H - m) / 2]; }
  function to(e) {
    var p = at(e), l = cur.p, z = l[l.length - 1], press = e.pointerType === 'pen' && e.pressure > 0 ? 0.35 + 0.65 * e.pressure : 0;
    if (z && (Math.hypot(p[0] - z.x, p[1] - z.y) < 2 || count() > 2600)) return;      // (as many as the site keeps, blink.py)
    l.push({ x: p[0], y: p[1], w: press ? wide * press : z ? Math.min(wide, z.w + wide * 0.09) : wide * 0.68 });
  }
  function count() { return lines.reduce(function (n, l) { return n + l.p.length; }, cur ? cur.p.length : 0); }
  function down(e) {
    if (sending || e.button > 0 || id !== null || !drawing || lines.length >= 58) return;
    e.preventDefault(); id = e.pointerId; fresh = true; touch = null; S.say('blink', '');
    try { stage.setPointerCapture(id); } catch (x) { /* (one already up) */ }
    cur = { c: ink, p: [] }; to(e); draw();
  }
  function lifted() {
    var l = cur; id = touch = cur = null;
    if (!l || !l.p.length) return;
    for (var n = l.p.length, i = 0; n > 6 && i < 5; i++) l.p[n - 1 - i].w *= 0.62 + 0.076 * i;      // (it thins as it lifts)
    lines.push(l); change();
  }
  stage.addEventListener('pointerdown', down);
  stage.addEventListener('pointermove', function (e) {
    if (e.pointerId !== id || !cur) return;
    var all = e.getCoalescedEvents ? e.getCoalescedEvents() : [];
    (all.length ? all : [e]).forEach(to); draw();
  });
  ['pointerup', 'pointercancel'].forEach(function (n) { stage.addEventListener(n, function (e) { if (e.pointerId === id) lifted(); }); });
  function lost(e) { return id !== null && touch !== null && ![].some.call(e.touches, function (t) { return t.identifier === touch; }); }
  stage.addEventListener('touchstart', function (e) { if (e.cancelable) e.preventDefault(); if (lost(e)) lifted(); if (fresh) { touch = e.changedTouches[0].identifier; fresh = false; } }, { passive: false });
  stage.addEventListener('touchmove', function (e) { if (e.cancelable) e.preventDefault(); }, { passive: false });
  ['touchend', 'touchcancel'].forEach(function (n) { window.addEventListener(n, function (e) { if (lost(e)) lifted(); }, { capture: true, passive: true }); });
  window.addEventListener('resize', function () { if (!step.hidden) size(); });

  /* ---- Kept, or stopped ---- */
  function send(what) {
    return fetch(step.getAttribute('data-to'), { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': S.token }, body: JSON.stringify({ face: face, blink: what }) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return j && j.ok ? j : Promise.reject(r.status === 409 ? 'blink_another' : r.status === 429 ? 'limited' : r.status === 403 ? 'stale' : r.status === 401 ? 'signed_out' : 'blink_failed'); }); }, function () { return Promise.reject('network'); });
  }
  function busy(on, by) { sending = on; [use, stop, back].forEach(function (b) { b.disabled = on; }); if (on) by.setAttribute('aria-busy', 'true'); else by.removeAttribute('aria-busy'); ready(); }
  use.addEventListener('click', function () {
    if (!lines.length || sending) return;
    busy(true, use); S.say('blink', '');
    seen.then(function () { return send(B.said(lines, gone)); }).then(function (j) { note(false); window.location.assign(j.go); }, function (why) { busy(false, use); S.say('blink', S.word(why)); });
  });
  stop.addEventListener('click', function () {
    if (sending) return;
    busy(true, stop);
    send(null).then(function () {
      busy(false, stop); kept = ''; note(true);
      ['data-blink-name', 'data-blink-sub'].forEach(function (a) { var e = door.querySelector('[' + a + ']'); e.textContent = e.getAttribute('data-open'); });
      door.removeAttribute('data-kept');
      [].forEach.call(doc.querySelectorAll('[data-skribl-face]'), function (f) { if (f._skriblBlink) f._skriblBlink.stop(); f.removeAttribute('data-skribl-blink'); });
      var once = wrap.querySelector('template[data-face-once]'); if (once) [].forEach.call(once.content.querySelectorAll('[data-skribl-blink]'), function (f) { f.removeAttribute('data-skribl-blink'); });
      S.go('doors'); S.say('doors', S.word('blink_stopped'));
    }, function (why) { busy(false, stop); S.say('blink', S.word(why)); });
  });
  back.addEventListener('click', function () { if (!sending) S.go('doors'); });
})();
