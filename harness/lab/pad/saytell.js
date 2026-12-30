/* What the page says of itself to a finger on Apple's iPhone, for "Describe it" (the app asks window.LAB() every 0.15 s): where things are, what is in the box, and the phone's keyboard. */
(function () {
  if (window !== window.top) return;
  var errs = []; window.addEventListener('error', function (e) { errs.push(String(e.message) + ' ' + (e.filename || '').split('/').pop() + ':' + e.lineno); });
  window.addEventListener('unhandledrejection', function (e) { errs.push('promise: ' + (e.reason && e.reason.message || e.reason)); });
  try { ['skribl.hello.v1', 'skribl_homescreen_hint_v1', 'skribl_hints_off_v1'].forEach(function (k) { localStorage.setItem(k, '1'); }); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}
  /* Every time what is seen of the page, or where the place stands, changes: when, the page's scroll, what can be seen (its top and height), the place's top and foot. */
  var trail = [], T0 = performance.now(), was = '';
  requestAnimationFrame(function look() {
    var V = window.visualViewport, p = document.querySelector('.tell-over:not([hidden]) .tell, #tellSheet.is-open .make-sheet'), r = p && p.getBoundingClientRect();
    var n = [Math.round(scrollY), Math.round(V.offsetTop), Math.round(V.height), r ? Math.round(r.top) + '-' + Math.round(r.bottom) : '-'].join('/');
    if (n !== was) { was = n; trail.push(Math.round(performance.now() - T0) + ':' + n); }
    requestAnimationFrame(look);
  });
  var S = window.SEAT;
  if (S && document.cookie.indexOf(S.name + '=') < 0) { document.cookie = S.name + '=' + S.value + '; path=/; max-age=86400'; if (document.cookie.indexOf(S.name + '=') >= 0) location.reload(); }
  /* ?cat: the cat of the pictures, on the Pad. ?b: Done beside the place's own words, at its top (the other way drawn for the owner), laid on the real one. */
  var brought = false;
  if (/[?&]cat/.test(location.search)) var wait_ = setInterval(function () { if (window.__skriblBoot && window.__skriblBoot.pad && typeof loadSkribl === 'function') { clearInterval(wait_); setTimeout(function () { loadSkribl(window.TELLCAT, false); brought = true; }, 500); } }, 150); else brought = true;
  if (/[?&]b\b/.test(location.search)) setInterval(function () {
    var P = document.querySelector('.tell-over:not([hidden]) .tell'); if (!P || P._b) return; P._b = true;
    var s = P.style, h = P.querySelector('.tell-head'), d = P.querySelector('.post-submit'), g = P.querySelector('.tell-grip');
    s.setProperty('--tell-high', Math.round(innerHeight - 403 - 12 - 234.5) + 'px'); s.display = 'grid'; s.gridTemplateColumns = '1fr auto';
    [g, P.querySelector('.tell-pic'), P.querySelector('textarea'), P.querySelector('#tellHint')].forEach(function (e) { e.style.gridColumn = '1 / -1'; }); g.style.justifySelf = 'center'; P.querySelector('.tell-pic').style.justifySelf = 'center';
    h.querySelector('b').style.display = 'block'; h.style.alignSelf = 'center'; h.after(d); d.style.margin = '0'; d.style.alignSelf = 'center'; d.style.padding = '0 18px'; d.style.height = '42px';
  }, 30);
  /* ?frame: the Pad over a page of the site, as Make opens it, with the cat on it. A frame is told nothing of the keyboard: this page is. */
  function framed() { return document.querySelector('#composePad.is-open.is-ready .facepad-frame'); }
  if (/[?&]frame/.test(location.search)) { brought = false; var made = setInterval(function () {
    var F = framed(), w = F && F.contentWindow;
    if (!F) { if (window.SocialComposer && !window.SocialComposer._lab) { window.SocialComposer._lab = 1; window.SocialComposer.open(null); setTimeout(function () { document.querySelector('[data-compose-open="pad"]').click(); }, 700); } return; }
    if (!w.__skriblBoot || !w.__skriblBoot.pad || typeof w.loadSkribl !== 'function') return;
    clearInterval(made); setTimeout(function () { w.loadSkribl(window.TELLCAT, false); brought = true; }, 700);
  }, 200); }
  window.LAB = function () {
    var b = {}, V = window.visualViewport, F = framed(), D = F ? F.contentDocument : document, off = F ? F.getBoundingClientRect() : { left: 0, top: 0 };
    function put(n, q) { var e = typeof q === 'string' ? D.querySelector(q) : q; if (!e || !e.getClientRects().length || getComputedStyle(e).visibility === 'hidden') return; var r = e.getBoundingClientRect(); b[n] = [r.left + off.left, r.top + off.top, r.width, r.height].map(function (v) { return Math.round(v * 10) / 10; }); }
    try {
      put('paper', '.canvas-wrap'); put('done', '#recordBtn'); put('post', '#postBtn'); put('line', '#postTellBtn'); put('go', '#postSubmitBtn');
      put('dots', '.post-page [data-post-menu]'); put('describe', '[data-act="describe"]');
      var P = D.querySelector('.tell-over:not([hidden]) .tell, #tellSheet.is-open .make-sheet'), t = P && P.querySelector('textarea');
      if (P) { put('place', P); put('pic', P.querySelector('.tell-pic > *') || P.querySelector('.tell-pic')); put('box', t); put('ok', P.querySelector('.post-submit, .btn')); put('head', P.querySelector('.tell-head')); }
      var X = document.querySelector('.post-page .skribl-inline');
      return JSON.stringify({ at: brought ? location.pathname : 'the cat is on its way', keys: Math.round(innerHeight - V.height), top: Math.round(V.offsetTop), high: innerHeight, up: D.activeElement === t && !!t, v: t ? t.value : '', told: typeof bloob !== 'undefined' && bloob.told ? bloob.told() : (X ? X.getAttribute('aria-label') : ''),
        says: (D.querySelector('#postChoice-words .post-choice-says') || {}).textContent || '', zoom: V.scale, errs: errs, trail: trail.slice(-24).join(' '), box: b });
    } catch (e) { return JSON.stringify({ at: brought ? location.pathname : 'the cat is on its way', keys: 0, top: 0, high: 0, up: false, v: '', told: '', says: '', zoom: 1, errs: ['LAB ' + e.message], trail: '', box: b }); }
  };
})();
