/* In the picture: the Pad with a drawing on it and words behind it, its Post sheet up. */
(function () {
  'use strict';
  var ART = __ART__, d = document, cover = d.createElement('div'); cover.className = 'mock-cover'; d.body.appendChild(cover);
  function when(f, then, n) { var ok = false; try { ok = f(); } catch (e) { ok = false; } if (ok) then(); else if ((n || 0) < 400) setTimeout(function () { when(f, then, (n || 0) + 1); }, 50); else { cover.remove(); window.PHONE.tell({ error: 'the sheet did not come up: ' + String(f).slice(0, 80) }); } }
  // (Post has nowhere to go from a picture: it says so, and what is on the sheet stays as it is.)
  d.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('#postSubmitBtn'); if (!b) return; e.preventDefault(); e.stopImmediatePropagation(); window.PHONE.tell({ link: b.textContent.trim() }); }, true);
  when(function () { return typeof loadSkribl === 'function' && d.readyState === 'complete' && window.SkriblPostSheet && window.SkriblPostSheet.current; }, function () {
    loadSkribl(ART);
    when(function () { return (window.bloob || bloob).kept(); }, function () { setTimeout(function () {
      if (window.SkriblName && window.SkriblName.set) window.SkriblName.set('Our cat, first try');
      d.getElementById('postBtn').click();
      when(function () { var n = d.getElementById('postName'); return n && !n.hidden && n.getBoundingClientRect().width > 0 && [].every.call(d.querySelectorAll('#postComes .post-comes-pic'), function (e) { return e.firstElementChild; }); }, function () { setTimeout(function () { if (d.activeElement) d.activeElement.blur(); cover.classList.add('is-gone'); window.PHONE.tell({ sheet: 1 }); setTimeout(function () { cover.remove(); }, 260); }, 500); });
    }, 350); });
  });
})();
