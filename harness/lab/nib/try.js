/* In the pictured phone: the post at rest, its drawing done and signed. Told to, it is touched on its name, and says when its words are all there. */
(function () {
  var O = window.PHONE || {}, n = 0, name, el, L;
  function go() {
    name = document.querySelector('.post-page .skribl-name'); el = name && name.nextElementSibling; L = el && el._skriblInline;
    if (!L || !name._two || name.hidden) { if (n++ < 200) setTimeout(go, 60); return; }
    L.load().then(function () {
      // (A post's page plays it as it opens; and its ink's own first stir is let go by.)
      [0, 120, 300, 600, 1000].forEach(function (t) { setTimeout(function () { if (name._two.side() === 'bloob' || el.classList.contains('is-worded')) return; if (!t || L.state().state === 'playing') L.seek(1e9); }, t); });
      setTimeout(function () { O.tell({ ready: 1 }); }, 420);
    });
  }
  function ring() {
    var r = name.querySelector('svg').getBoundingClientRect(), e = document.createElement('i');
    e.style.cssText = 'position:fixed;z-index:99;width:46px;height:46px;left:' + (r.left + r.width / 2 - 23) + 'px;top:' + (r.top + r.height / 2 - 23) + 'px;border-radius:50%;pointer-events:none;box-sizing:border-box;border:2px solid #fff;background:rgba(93,60,224,.26);box-shadow:0 0 0 1px rgba(93,60,224,.5)';
    document.body.appendChild(e);
    e.animate([{ opacity: 0, transform: 'scale(1.5)' }, { opacity: 1, transform: 'none', offset: .3 }, { opacity: 1, offset: .55 }, { opacity: 0, transform: 'scale(1.2)' }], { duration: 620, easing: 'ease-out' }).onfinish = function () { e.remove(); };
  }
  addEventListener('message', function (m) {
    if (!m.data || m.data.do !== 'touch' || !name) return;
    ring();
    setTimeout(function () { if (name._two.side() !== 'bloob') name.click(); }, 260);
    var t0 = Date.now(); (function there() { if (name._two.side() === 'bloob' && !el.querySelector('.skribl-lift')) return O.tell({ done: 1 }); if (Date.now() - t0 < 25000) setTimeout(there, 90); })();
  });
  if (document.readyState === 'complete') go(); else window.addEventListener('load', go);
})();
