/* What a page of the site says of itself to whoever is testing its names on a phone (the app asks window.LAB() every 0.15 s): where the name in the middle of the screen is, its paper, the strip it
   is signed on; and each flight, how many frames it was seen in. Put into the page by the app, after seatnames.py's own line. Never served. */
(function () {
  if (window !== window.top) return;
  var errs = [], q = location.search, S = window.SEAT;
  window.addEventListener('error', function (e) { errs.push(String(e.message) + ' ' + (e.filename || '').split('/').pop() + ':' + e.lineno); });
  window.addEventListener('unhandledrejection', function (e) { errs.push('promise: ' + (e.reason && e.reason.message || e.reason)); });
  try { ['skribl.hello.v1', 'skribl_homescreen_hint_v1'].forEach(function (k) { localStorage.setItem(k, '1'); }); sessionStorage.setItem('blooby.splash.launch', '1'); if (/[?&]tip/.test(q)) localStorage.removeItem('blooby.nameTip'); else localStorage.setItem('blooby.nameTip', '1'); } catch (e) {}
  if (document.cookie.indexOf('social_try_names=') < 0) { document.cookie = 'social_try_names=names; path=/; max-age=86400'; location.reload(); return; }
  var flights = [], going = null, corners = 0;
  // Each picture made of a canvas: its size, how long it took, how long it came out (the first sheet of a cold Mac had no drawing on its paper, Dec 29).
  var made = [], was = HTMLCanvasElement.prototype.toDataURL;
  HTMLCanvasElement.prototype.toDataURL = function () { var t = performance.now(), r = was.apply(this, arguments); made.push(Math.round(t / 100) / 10 + 's ' + this.width + 'x' + this.height + ' ' + Math.round(performance.now() - t) + 'ms ' + r.length); return r; };
  requestAnimationFrame(function look() {
    var l = document.querySelector('.skribl-lift');
    if (l && !going) { going = { n: 0, t: performance.now(), far: 0, last: performance.now() }; flights.push(going); }
    if (going) { var n = performance.now(); going.n++; going.far = Math.max(going.far, n - going.last); going.last = n; going.ms = Math.round(n - going.t); if (!l) going = null; }
    requestAnimationFrame(look);
  });
  // A drawing with words in the Pad, once the editor is up (harness/waits.py EDITOR_UP): its Post button is the finger's to press.
  var kept = false;
  if (/[?&]lab-post/.test(q)) var due = setInterval(function () {
    if (!(window.__skriblBoot && window.__skriblBoot.pad && document.getElementById('sidePill'))) return;
    clearInterval(due);
    setTimeout(function () { loadSkribl(S.payload); setTimeout(function () { kept = true; }, 1500); }, 900);
  }, 250);
  function r4(e) { if (!e || !e.getClientRects().length || getComputedStyle(e).visibility === 'hidden') return null; var r = e.getBoundingClientRect(); return r.width ? [r.left, r.top, r.width, r.height].map(Math.round) : null; }
  function ink(c) { if (!c || !c.width) return 0; var e = document.createElement('canvas'), g, d, n = 0; e.width = 70; e.height = 36; g = e.getContext('2d', { willReadFrequently: true }); g.drawImage(c, 0, 0, 70, 36); d = g.getImageData(0, 0, 70, 36).data; for (var i = 3; i < d.length; i += 4) if (d[i] > 12) n++; e.width = 0; return n; }
  window.LAB = function () { try { return lab(); } catch (e) { return JSON.stringify({ place: '', at: location.pathname, side: '', flying: false, ink: -1, title: '', said: 'lab: ' + e.message, y: 0, scale: 1, comes: '', box: {}, errs: errs, flights: '' }); } };
  function lab() {
    var b = {}, put = function (n, e) { var r = r4(e); if (r) b[n] = r; }, mid = innerHeight / 2, near = null, far = 1e9, sheet = document.getElementById('signSheet'), up = sheet && !sheet.hidden;
    [].forEach.call(document.querySelectorAll('.skribl-name'), function (t) { var e = t.nextElementSibling, r = e && e.getBoundingClientRect(), k = r ? Math.abs((r.top + r.bottom) / 2 - mid) : 1e9; if (r && r.height && k < far && !t.hidden) { near = t; far = k; } });
    var pn = document.getElementById('postName'); put('hint', document.querySelector('.skribl-hint.in')); put('sheet', document.getElementById('postSheet'));
    var d = { place: pn ? pn.getAttribute('data-place') || '' : '', at: location.pathname, side: '', flying: !!document.querySelector('.skribl-lift'), ink: up ? ink(sheet.querySelector('canvas')) : 0, title: up ? document.getElementById('signTitle').textContent : '', said: '', y: Math.round(scrollY), scale: window.visualViewport ? +visualViewport.scale.toFixed(3) : 1, comes: '', box: b, errs: errs };
    if (near) {
      var E = near.nextElementSibling;
      if (near.id === 'postName') d.side = document.querySelector('.post-words:not([hidden])') ? 'bloob' : 'skribl'; else d.side = near._two ? near._two.side() : '';
      if (!near.classList.contains('is-away') && near.style.visibility !== 'hidden') put('name', near.querySelector('svg'));
      put('paper', E); var L = E.closest('.post-art') || document; put('full', [].filter.call(L.querySelectorAll('.skribl-inline-full'), function (e) { return e.getClientRects().length; })[0]);
    }
    put('exit', document.querySelector('.player-btn.full-exit'));
    // Report a problem: the menu's way to it, and the sheet; and how much of the page an iPhone says is seen (its keyboard over the rest).
    put('dots', document.getElementById('menuBtn')); var ro = document.getElementById('reportOverlay'), so = document.getElementById('reportSent');
    if (ro && ro.hidden) put('report', document.querySelector('[data-skribl-report]')); else if (ro) { put('rsheet', document.getElementById('reportSheet')); put('rwords', document.getElementById('reportWords')); put('rsend', document.getElementById('reportSend')); if (so && !so.hidden) { put('rsent', so); d.said = so.innerText; } }
    if (window.visualViewport) b.seen = [Math.round(visualViewport.offsetLeft), Math.round(visualViewport.offsetTop), Math.round(visualViewport.width), Math.round(visualViewport.height)];
    if (up) { put('strip', sheet.querySelector('[data-sign-strip]')); put('over', sheet.querySelector('[data-sign-over]')); put('not', sheet.querySelector('[data-sign-not]')); var k = sheet.querySelector('[data-sign-keep]'); if (!k.disabled) put('keep', k); }
    put('open', document.querySelector('[data-sign-open]')); put('back', document.querySelector('[data-sign-back]')); put('now', document.querySelector('[data-sign-now]'));
    var t = document.querySelector('[data-sign-said]:not([hidden]) [data-sign-saying]'); if (t) d.said = t.textContent;
    var tip = document.querySelector('.name-tip.is-up'); if (tip) { put('tip', tip); d.said = tip.textContent; }
    if (kept) put('post', document.getElementById('postBtn'));
    [].forEach.call(document.querySelectorAll('#postComes [data-comes]'), function (e) { put('s:' + e.getAttribute('data-comes'), e); if (e.getAttribute('aria-pressed') === 'true') d.comes = e.getAttribute('data-comes'); });
    var im = document.getElementById('postPreviewImg'), pad = document.getElementById('canvas');
    d.pics = 'the sheet\u2019s ' + (im ? im.naturalWidth + 'x' + im.naturalHeight + ' ' + (im.src || '').length : '-') + '; the Pad\u2019s ink ' + (pad ? ink(pad) : '-') + '; made ' + made.slice(-8).join(', ');
    d.flights = flights.map(function (g) { return g.n + 'f ' + (g.ms || 0) + 'ms, the longest ' + Math.round(g.far); }).join('; '); d.flights += ' | ' + d.pics;
    return JSON.stringify(d);
  }
})();
