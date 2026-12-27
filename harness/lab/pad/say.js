/* What the Pad says of itself to whoever is testing it (the app asks window.LAB() every 0.15 s). Put into the page by the app, never served. */
(function () {
  var errs = []; window.addEventListener('error', function (e) { errs.push(String(e.message) + ' ' + (e.filename || '').split('/').pop() + ':' + e.lineno); });
  window.addEventListener('unhandledrejection', function (e) { errs.push('promise: ' + (e.reason && e.reason.message || e.reason)); });
  try { localStorage.setItem('skribl.hello.v1', '1'); localStorage.setItem('skribl_homescreen_hint_v1', '1'); } catch (e) {}      // (as in the Home Screen app, whose user has both behind them)
  if (/[?&]fresh/.test(location.search)) { try { var k = []; for (var i = 0; i < localStorage.length; i++) k.push(localStorage.key(i)); k.forEach(function (n) { if (n !== 'skribl.hello.v1' && n !== 'skribl_homescreen_hint_v1') localStorage.removeItem(n); }); } catch (e) {} }
  if (/[?&]cat/.test(location.search)) { try { if (/flip/.test(location.pathname)) { if (window.KEPTFLIP) localStorage.setItem('skribl_flip_autosave_v1', window.KEPTFLIP); } else if (window.KEPT) localStorage.setItem('skribl_autosave_v1', window.KEPT); } catch (e) {} }
  function box(q) { var e = typeof q === 'string' ? document.querySelector(q) : q; if (!e || !e.getClientRects().length || getComputedStyle(e).visibility === 'hidden') return null; var r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map(function (v) { return Math.round(v * 10) / 10; }); }
  window.LAB = function () { try { return lab(); } catch (e) { return JSON.stringify({ side: '', moving: true, v: '', a: 0, b: 0, on: false, up: false, tray: false, words: [], vis: [], scale: 0, box: {}, strokes: -2, errs: ['LAB ' + e.message], wide: 0, away: true, toast: '' }); } };
  function lab() {
    var S = window.SkriblSides, B = S && S.words, side = S ? S.side() : 'skribl', f = B && B.field, out = [], b = {};
    if (B && side === 'bloob') { var n = B.now(), v = B.view.getBoundingClientRect(); n.rows.forEach(function (r) { var s = f.value.slice(r.a, r.b), m, re = /\S+/g; while ((m = re.exec(s))) { var i = m.index, j = i + m[0].length; out.push({ w: m[0], x: v.left + (r.x + (r.at[i] + r.at[j]) / 2 * n.cap) * n.k, y: v.top - B.view.scrollTop + (r.y - n.cap * .4) * n.k, i: r.a + i }); } }); }
    var put = function (name, q) { var r = box(q); if (r) b[name] = r; };
    put('bar', '.header'); put('paper', '.canvas-wrap, .flip-wrap'); put('tabs', '#modeTab'); put('pad', '.mode-side[data-side="skribl"]'); put('bloob', '.mode-side[data-side="bloob"]'); put('tools', '#toolBar, .flip-tools'); put('done', '#recordBtn'); put('play', '#playWrap, #flipPlayWrap'); put('pages', '.strip-wrap');
    ['blStyleBtn', 'blSizeBtn', 'blLineBtn', 'blUndoBtn', 'blRedoBtn', 'blInkBtn', 'undoBtn'].forEach(function (i) { put(i, '#' + i); });
    ['blStyle', 'blSize', 'blInk'].forEach(function (i) { var d = document.getElementById(i); if (d && !d.hidden && getComputedStyle(d).visibility !== 'hidden') put(i, d); });
    [].forEach.call(document.querySelectorAll('.bl-drawer button'), function (x) { var l = x.getAttribute('data-style') || x.getAttribute('aria-label') || x.textContent.trim(); if (l && box(x)) put('b:' + l, x); });
    var V = window.visualViewport;
    return JSON.stringify({ side: side, moving: !!(S && S.moving()), v: f ? f.value : '', a: f ? f.selectionStart : 0, b: f ? f.selectionEnd : 0, on: !!f && document.activeElement === f, up: document.body.classList.contains('bl-typing'), tray: document.body.classList.contains('bl-tray'),
      words: out, vis: [V.offsetTop, V.height, window.scrollY, window.innerHeight, window.innerWidth], scale: V.scale, box: b, strokes: typeof strokes !== 'undefined' ? strokes.filter(function (q) { return q.start; }).length : typeof frames !== 'undefined' && frames.length ? frames.reduce(function (n, f) { return n + f.strokeGroups.length; }, 0) : -1, errs: errs, wide: document.documentElement.scrollWidth, away: !document.getElementById('modeTab') || document.getElementById('modeTab').classList.contains('away'), toast: (function () { var t = document.querySelector('#toast, #flipChip'); return t && !t.hidden && t.classList.contains('show') ? t.textContent + ' ' + JSON.stringify(box(t)) : ''; })() });
  }
})();
