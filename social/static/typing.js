/* TYPING, TO TRY (typing.html): Skribl's lib/bloob.js set on a page of its own. What the keyboard did is written down as it
 * happens, never the words, and goes nowhere but into the button that copies it. */
(function () {
  'use strict';
  var T = window.SkriblText, $ = function (id) { return document.getElementById(id); }, KEY = 'skribl.bloob.try';
  var src = $('txSheet').getAttribute('data-look'), size = { width: 816, height: 612 };
  window.skriblLoadVendor = function () {
    return new Promise(function (ok, no) { var s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = no; document.head.appendChild(s); });
  };
  var trail = [], t0 = performance.now();
  function note(w) {
    if (trail.length && trail[trail.length - 1].replace(/^\+\d+ /, '') === w) return;
    trail.push('+' + Math.round(performance.now() - t0) + ' ' + w); if (trail.length > 400) trail.splice(40, 1);
  }
  window.addEventListener('error', function (e) { note('ERROR ' + e.message + ' ' + String(e.filename || '').split('/').pop() + ':' + e.lineno); });
  window.addEventListener('unhandledrejection', function (e) { note('REJECTED ' + (e.reason && (e.reason.stack || e.reason))); });

  var dock = $('tyDock'), chips = [].slice.call(dock.querySelectorAll('[data-style]')), under = $('tyUnder');
  function buttons() {
    var c = bloob.can(), st = bloob.look().style;
    $('tyUndo').setAttribute('aria-disabled', String(!c.undo)); $('tyRedo').setAttribute('aria-disabled', String(!c.redo));
    chips.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-style') === st)); });
  }
  var bloob = window.SkriblBloob.mount($('tyPaper'), {
    size: function () { return size; }, paper: function () { return '#f6f2ea'; }, label: 'The words on the back of a drawing',
    changed: function (why) {
      var kept = true;
      try { localStorage.setItem(KEY, JSON.stringify(bloob.get())); } catch (e) { kept = false; }
      under.textContent = kept ? 'Kept on this phone as you type.' : 'This phone has no room to keep it.';
      note(why + ' ' + bloob.field.value.length + ' letters, at ' + bloob.field.selectionStart); buttons();
    },
    played: function (on) { note(on ? 'plays' : 'rests'); }
  });
  var was = null;
  try { was = JSON.parse(localStorage.getItem(KEY)); } catch (e) {}
  bloob.fit(); if (was) bloob.put(was);
  window.SkriblBloob.room({ bar: document.querySelector('.ty-bar'), stage: document.querySelector('.ty-stage'), dock: dock, bloob: bloob, note: note });
  window.addEventListener('resize', function () { bloob.fit(); });
  var f = bloob.field;
  ['beforeinput', 'compositionstart', 'compositionend', 'paste', 'cut'].forEach(function (k) { f.addEventListener(k, function (e) { note(k + (e.inputType ? ' ' + e.inputType + ' ' + (e.data ? e.data.length : 0) : '')); }); });
  f.addEventListener('input', function (e) { var a = e.timeStamp; requestAnimationFrame(function () { note('shown in ' + Math.round(performance.now() - a) + 'ms'); }); });
  document.addEventListener('selectionchange', function () { if (document.activeElement === f) note('selection ' + f.selectionStart + ',' + f.selectionEnd); });

  // A press on a tool keeps the keyboard.
  dock.addEventListener('mousedown', function (e) { if (document.activeElement === f) e.preventDefault(); });
  dock.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.hasAttribute('data-style')) bloob.look({ style: b.getAttribute('data-style') }); else if (b.id === 'tyUndo') bloob.undo(); else bloob.redo();
    buttons();
  });
  $('tyPlay').addEventListener('click', function () { if (bloob.isPlaying()) bloob.stop(); else bloob.play(); });
  $('tyTell').addEventListener('click', function () {
    var b = this, said = 'Typing, to try. ' + navigator.userAgent + '\n' + innerWidth + 'x' + innerHeight + '@' + devicePixelRatio + (navigator.standalone ? ' app' : ' browser') + ' ' + JSON.stringify(bloob.now(), function (k, v) { return k === 'rows' ? v.length : v; }) + '\n' + trail.join('\n');
    function say(w) { b.textContent = w; setTimeout(function () { b.textContent = 'Copy what happened, for Cal'; }, 2200); }
    if (!navigator.clipboard) return say('This phone won’t copy it');
    navigator.clipboard.writeText(said).then(function () { say('Copied. Paste it to Cal'); }, function () { say('It didn’t copy. Try again'); });
  });

  /* Each style written in itself. */
  Promise.all(['print', 'skribl', 'blooby', 'script', 'yours'].map(function (s) { return T.load(s); })).then(function (all) {
    var print = all[0], fonts = { print: all[0], skribl: all[1], blooby: all[2], script: all[3], yours: all[4] };
    chips.forEach(function (b) {
      var st = b.getAttribute('data-style'), font = fonts[st]; if (st === 'yours') b.hidden = !font; if (!font) return;
      var c = b.querySelector('canvas');
      function draw() {
        var w = c.clientWidth, h = c.clientHeight, d = Math.min(3, devicePixelRatio || 1), ink = getComputedStyle(b).color; if (!w) return;
        var p = T.makePlan({ text: b.getAttribute('aria-label'), font: font, print: print, size: 0.1, speed: 4, canvas: { width: 1000, height: 1000 }, pen: { color: font.own ? '#7c5cff' : ink, size: 9 }, paper: getComputedStyle(b).backgroundColor });
        var x0 = 1e9, x1 = -1e9; p.strokes.forEach(function (s) { s.forEach(function (q) { x0 = Math.min(x0, q.x - q.size / 2); x1 = Math.max(x1, q.x + q.size / 2); }); });
        var k = Math.min((w - 2) / (x1 - x0), h / 150), x = c.getContext('2d'); c.width = w * d; c.height = h * d;
        x.setTransform(d * k, 0, 0, d * k, d * (w / 2 - (x0 + x1) / 2 * k), d * h / 2); x.lineCap = x.lineJoin = 'round';
        p.strokes.forEach(function (s) { x.strokeStyle = s[0].color; for (var i = 1; i < s.length; i++) { x.lineWidth = s[i].size; x.beginPath(); x.moveTo(s[i - 1].x, s[i - 1].y); x.lineTo(s[i].x + 0.01, s[i].y); x.stroke(); } });
      }
      draw(); window.addEventListener('resize', draw);
      new MutationObserver(function () { setTimeout(draw, 60); }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
      new MutationObserver(draw).observe(b, { attributes: true, attributeFilter: ['aria-pressed'] });
    });
  });
  buttons(); note('began');
})();
