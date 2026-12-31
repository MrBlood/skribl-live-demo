/* In the pictured phone: the post as it is met, its last lines being drawn; then it does it once by itself, a little of it; and then it is the finger's. */
(function () {
  var O = window.PHONE || {}, n = 0, el, L, H, busy = false;
  function go() {
    el = document.querySelector('.post-page [data-skribl-inline]'); L = el && el._skriblInline;
    if (!L) { if (n++ < 200) setTimeout(go, 60); return; }
    L.load().then(function () {
      H = window.H = TouchOn(el, TOUCH, { how: function () { return O.how || 'goes'; }, ready: function () { return true; }, held: function (v) { busy = true; if (v && L.state().state === 'playing') L.seek(1e9); O.tell({ held: v }); } });
      function end() { if (busy) return; setTimeout(function () { if (!busy) H.peek(); }, 650); }
      el.addEventListener('skribl:ended', end);
      var T = L.state().totalMs; if (O.still) { [0, 120, 300, 600, 1000].forEach(function (t) { setTimeout(function () { if (!t || L.state().state === 'playing') L.seek(1e9); }, t); }); setTimeout(end, 700); }
      else { L.seek(Math.max(0, T - Math.min(2600, 0.5 * T))); L.play(); }
      O.tell({ ready: 1 });
    });
  }
  addEventListener('message', function (m) { if (!m.data || !H) return; if (m.data.how) O.how = m.data.how; if (m.data.do === 'hold') { busy = true; H.hold(); } if (m.data.do === 'let') H.let(); });
  if (document.readyState === 'complete') go(); else window.addEventListener('load', go);
})();
