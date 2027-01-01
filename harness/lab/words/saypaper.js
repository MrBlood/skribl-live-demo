// What a Bloob's paper says of itself to a finger's test (Host/App.swift asks window.LAB seven times a second).
(() => { if (/[?&]fresh\b/.test(location.search) && !sessionStorage.__fresh) { sessionStorage.__fresh = 1; localStorage.clear(); }
  const errs = []; addEventListener('error', e => errs.push(String(e.message).slice(0, 120) + ' ' + String(e.filename).split('/').pop().split('?')[0] + ':' + e.lineno));
  const r1 = v => Math.round(v * 10) / 10; let most = 0, tops = [];
  (function f() { const w = document.querySelector('.canvas-wrap'); if (w && window.SkriblSides) { const t = r1(w.getBoundingClientRect().top); if (tops[tops.length - 1] !== t) tops.push(t); } requestAnimationFrame(f); })();
  window.LAB = () => { const w = document.querySelector('.canvas-wrap'), g = document.querySelector('.bl-edge'), v = document.querySelector('.bl-view'), n = document.querySelector('.bl-says'); if (!w) return '';
    const r = w.getBoundingClientRect(), b = g && g.getClientRects().length ? g.getBoundingClientRect() : null; let here = false, grows = -1, text = '', side = '', at = [];
    try { here = !!window.SkriblSides && !SkriblSides.moving() && !!(window.__skriblBoot && window.__skriblBoot.pad); side = window.SkriblSides ? SkriblSides.side() : ''; grows = bloob.grows(); text = (bloob.kept() || {}).text || ''; const m = SkriblSides.words.now(); const y = v.scrollTop; at = m.rows.length ? [r1(r.top + (m.rows[0].y - m.cap) * m.k - y), r1(r.top + m.rows[m.rows.length - 1].y * m.k - y)] : []; } catch (e) { /* not here yet */ }
    return JSON.stringify({ here, side, grows, text, tall: r1(r.height), wide: r1(r.width), top: r1(r.top), tops: tops.slice(-8), name: n && n.classList.contains('on') ? n.textContent : '', view: Math.round(window.visualViewport ? visualViewport.height : innerHeight), slip: r1(window.visualViewport ? visualViewport.offsetTop : 0),
      edge: b ? [r1(b.left + b.width / 2), r1(b.bottom - 11)] : [], lines: at, tools: r1(document.getElementById('toolBar').getBoundingClientRect().top), scroll: Math.round(scrollY), focus: document.activeElement === document.querySelector('.bl-field'), over: v ? v.scrollHeight - v.clientHeight : 0, errs }); };
})();
