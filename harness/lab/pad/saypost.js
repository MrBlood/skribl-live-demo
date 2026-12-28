/* What a page of the site says of itself to whoever is testing it on a phone (the app asks window.LAB() every 0.15 s): where a post's two tabs are, its paper, its words; and in the editor
   over a page (Make's Pad, a frame), the same. Put into the page by the app, after seat.py's own line (who is looking). Never served. */
(function () {
  if (window !== window.top) return;
  var errs = []; window.addEventListener('error', function (e) { errs.push(String(e.message) + ' ' + (e.filename || '').split('/').pop() + ':' + e.lineno); });
  window.addEventListener('unhandledrejection', function (e) { errs.push('promise: ' + (e.reason && e.reason.message || e.reason)); });
  try { ['skribl.hello.v1', 'skribl_homescreen_hint_v1'].forEach(function (k) { localStorage.setItem(k, '1'); }); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}
  // Every time the page is moved or what can be seen of it changes: when, by what, its scroll, the visual viewport's own top and height, the page's height, and where the editor's frame is.
  var trail = [], T0 = performance.now(), was = '';
  function note(why) { var V = window.visualViewport, f = document.querySelector('#composePad .facepad-frame'), n = [Math.round(scrollY), Math.round(V.offsetTop), Math.round(V.height), innerHeight, f ? Math.round(f.getBoundingClientRect().top) : '-'].join('/'); if (n === was) return; was = n; trail.push(Math.round(performance.now() - T0) + why + n); if (trail.length > 60) trail.shift(); }
  ['resize', 'scroll'].forEach(function (k) { visualViewport.addEventListener(k, function () { note('v' + k[0]); }); window.addEventListener(k, function () { note('w' + k[0]); }); });
  // Each glide of a paper turning over: where, how many frames it was seen in, how long, how many things were moving.
  var glides = [], going = null;
  requestAnimationFrame(function look() {
    note('f'); var f = document.querySelector('#composePad.is-ready .facepad-frame'), D = f && f.contentDocument, X = D && D.querySelector('.mode-move') ? D : document.querySelector('.mode-move') ? document : null;
    if (X) { if (!going) { going = { at: X === document ? 'page' : X.querySelector('#postOverlay.open') ? 'sheet' : 'editor', t: performance.now(), n: 0, most: 0 }; glides.push(going); } going.n++; going.ms = Math.round(performance.now() - going.t); going.most = Math.max(going.most, X.getAnimations ? X.getAnimations().filter(function (a) { return a.effect && a.effect.getTiming().duration === 480; }).length : -1); } else going = null;
    requestAnimationFrame(look);
  });
  var S = window.SEAT, out = /[?&]nobody/.test(location.search);
  if (S && !out && document.cookie.indexOf(S.name + '=') < 0) { document.cookie = S.name + '=' + S.value + '; path=/; max-age=86400'; if (document.cookie.indexOf(S.name + '=') >= 0) location.reload(); }
  var want = (/[?&]lab=([^&]+)/.exec(location.search) || [])[1], brought = false;
  var down = (/[?&]down=(\d+)/.exec(location.search) || [])[1]; if (down) addEventListener('load', function () { setTimeout(function () { scrollTo(0, +down); }, 600); });
  if (/[?&]make/.test(location.search)) var open_ = setInterval(function () { if (window.SocialComposer) { clearInterval(open_); SocialComposer.open(null); } }, 200);      // (Make, open as the page is)
  function r4(e, dx, dy) { if (!e || !e.getClientRects().length || getComputedStyle(e).visibility === 'hidden') return null; var r = e.getBoundingClientRect(); return [r.left + (dx || 0), r.top + (dy || 0), r.width, r.height].map(Math.round); }
  window.LAB = function () { try { return lab(); } catch (e) { return JSON.stringify({ at: location.pathname, side: '', moving: true, words: '', ms: 0, total: 0, drawing: '', over: 0, push: 0, y: 0, sel: '', v: '', on: false, up: false, keys: 0, rate: 0, says: '', box: {}, errs: ['LAB ' + e.message] }); } };
  function lab() {
    var b = {}, put = function (n, e, dx, dy) { var r = r4(e, dx, dy); if (r) b[n] = r; }, d = { at: location.pathname, side: '', moving: false, words: '', ms: 0, total: 0, drawing: '', over: 0, push: 0, y: Math.round(window.scrollY), sel: String(getSelection()), v: '', on: false, up: false, keys: 0, rate: 0, says: '', box: b, errs: errs };
    var mid = innerHeight / 2, near = null, far = 1e9;
    [].forEach.call(document.querySelectorAll('[data-skribl-two]'), function (t) { var e = t.nextElementSibling, r = e.getBoundingClientRect(), k = Math.abs((r.top + r.bottom) / 2 - mid), c = t.closest('[data-post]'); if (!r.height || (want && c && c.getAttribute('data-post') !== want)) return; if (k < far) { far = k; near = t; } });
    if (near) {
      if (want && !brought && near._two) { brought = true; near.nextElementSibling.scrollIntoView({ block: 'center' }); }
      var E = near.nextElementSibling, w = near._two && near._two.words(), P = w && w.player, s = P && P.state(), D = E._skriblInline || (window.SkriblPagePlayer && window.SkriblPagePlayer), q = D && D.state && D.state();
      d.side = near._two ? near._two.side() : ''; d.moving = !!near.querySelector('.mode-move'); d.words = w && !w.box.hidden && s ? s.state : ''; d.ms = s ? Math.round(s.elapsedMs) : 0; d.total = s ? Math.round(s.totalMs) : 0; d.drawing = q ? q.state : '';
      d.over = w ? w.view.scrollHeight - w.view.clientHeight : 0; d.push = w ? Math.round(w.view.scrollTop) : 0;
      put('skribl', near.querySelector(':scope > [data-side="skribl"]')); put('bloob', near.querySelector(':scope > [data-side="bloob"]')); put('paper', E); put('tabs', near);
      if (w) { [].slice.call(w.view.querySelectorAll('.skribl-words-line'), 0, 12).forEach(function (l, i) { put('line' + i, l); }); }
      var art = near.closest('.post-art'), line = art && [].filter.call(art.querySelectorAll('.skribl-inline-line'), function (e) { return !e.hidden && e.getBoundingClientRect().height > 4; })[0];
      if (line) { put('line', line); put('full', line.querySelector('.skribl-inline-full')); d.says = (line.querySelector('.rl-text, .skribl-inline-say') || line).textContent.replace(/\s+/g, ' ').trim().slice(0, 80); }
    }
    put('exit', document.querySelector('.player-btn.full-exit')); put('bar', document.querySelector('.player-bar .player-progress')); put('make', document.querySelector('[data-compose-open="pad"]')); var J = document.querySelector('.wt-slides, .wt-list, [data-wt]'); d.slide = J ? Math.round(J.scrollTop) : 0;
    var f = document.querySelector('#composePad.is-ready .facepad-frame'), F = f && f.contentWindow, g = f && f.getBoundingClientRect();
    if (F && F.document && F.document.body) {
      var X = F.document, dx = g.left, dy = g.top, T = F.SkriblSides, W = T && T.words, one = function (n, q) { put(n, X.querySelector(q), dx, dy); };
      d.side = T ? T.side() : 'skribl'; d.moving = !!(T && T.moving()); d.v = W ? W.field.value : ''; d.on = !!W && X.activeElement === W.field; d.up = X.body.classList.contains('bl-typing');
      ['skribl', 'bloob', 'paper', 'tabs', 'line', 'full'].forEach(function (k) { delete b[k]; });
      one('skribl', '#modeTab [data-side="skribl"]'); one('bloob', '#modeTab [data-side="bloob"]'); one('paper', '.canvas-wrap'); one('tools', '#toolBar'); one('head', '.header'); one('done', '#recordBtn'); one('post', '#postBtn'); one('caret', '.bl-caret'); one('style', '#blStyleBtn'); one('undo', '#undoBtn');
      if (X.querySelector('#postOverlay.open')) { one('s:skribl', '#postTabs [data-side="skribl"]'); one('s:bloob', '#postTabs [data-side="bloob"]'); one('s:all', '#postItsBloobSeg [data-who="all"]'); one('s:me', '#postItsBloobSeg [data-who="me"]'); one('s:go', '#postSubmitBtn'); one('s:picture', '#postPreview'); one('s:title', '#postTitleInput');
        d.side = X.querySelector('.post-words:not([hidden])') ? 'bloob' : 'skribl'; d.moving = !!X.querySelector('#postTabs .mode-move'); }
    }
    var V = window.visualViewport; d.keys = V ? Math.round(innerHeight - V.height) : 0; d.y = Math.round(window.scrollY + (V ? V.offsetTop : 0));
    var Q = getSelection(); if (Q.rangeCount && !Q.isCollapsed) { var nm = function (n, o) { n = n.nodeType === 3 ? n.parentNode : n; return (n.className || n.tagName) + '@' + o; }, U = Q.getRangeAt(0), rr = [].slice.call(U.getClientRects(), 0, 4).map(function (r) { return [r.left, r.top, r.width, r.height].map(Math.round).join(','); }); d.picked = nm(U.startContainer, U.startOffset) + ' to ' + nm(U.endContainer, U.endOffset) + ' ' + rr.join(' '); }
    d.trail = trail.slice(-14).join(' '); d.glides = glides.map(function (g) { return g.at + ' ' + g.n + 'f ' + g.ms + 'ms ' + g.most; }).join(', ');
    return JSON.stringify(d);
  }
})();
