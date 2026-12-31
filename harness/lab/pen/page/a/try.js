/* In the pictured phone: the post as it is met. Where the pen goes on by itself, the drawing is on its last lines and playing; else it is done, signed, and at rest. */
(function () {
  var O = window.PHONE || {}, n = 0;
  function go() {
    var name = document.querySelector('.post-page .skribl-name'), el = name && name.nextElementSibling, L = el && el._skriblInline;
    if (!L || !name._two || name.hidden) { if (n++ < 200) setTimeout(go, 60); return; }
    L.load().then(function () {
      if (O.goes) { L.seek(L.state().totalMs * (O.start || 0.6)); L.play(); }
      else [0, 120, 300, 600, 1000].forEach(function (t) { setTimeout(function () { if (!name._two.side || name._two.side() === 'bloob' || el.classList.contains('is-worded')) return; if (!t || L.state().state === 'playing') L.seek(1e9); }, t); });      // (a post's page plays it as it opens)
      if (O.tell) O.tell({ ready: 1 });
    });
  }
  if (document.readyState === 'complete') go(); else window.addEventListener('load', go);
})();
