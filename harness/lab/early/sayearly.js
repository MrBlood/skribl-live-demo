// What the page says of itself to the finger's test (Host/App.swift asks window.LAB seven times a second).
(() => { if (/[?&]fresh\b/.test(location.search) && !sessionStorage.__fresh) { sessionStorage.__fresh = 1; localStorage.clear(); }
  let frames = 0; (function tick() { frames++; requestAnimationFrame(tick); })(); const errs = []; addEventListener('error', e => errs.push(String(e.message).slice(0, 120) + ' ' + String(e.filename).split('/').pop().split('?')[0] + ':' + e.lineno));
  const r1 = v => Math.round(v * 10) / 10;
  window.LAB = () => { const cv = document.getElementById('canvas') || document.getElementById('pad'); if (!cv) return ''; const flip = cv.id === 'pad', r = cv.getBoundingClientRect(), root = document.documentElement;
    const hint = document.querySelector('.canvas-empty-hint'), sheet = document.querySelector('.early-ink');
    let lines = [], now = 0, step = 0, span = [], col = '', rec = false;
    try { const P = flip ? frames[idx].strokes : strokes, G = flip ? frames[idx].strokeGroups : strokeGroups; lines = G.slice(); now = flip ? curCount : currentStroke.length; rec = flip ? true : recording;
      let i = 0; for (const g of G) { for (let k = i + 1; k < i + g; k++) step = Math.max(step, Math.hypot(P[k].x - P[k - 1].x, P[k].y - P[k - 1].y)); span.push(Math.round(P[i].t), Math.round(P[i + g - 1].t)); i += g; } col = P.length ? P[0].color : ''; } catch (e) { /* its pen is not here yet */ }
    return JSON.stringify({ paper: root.classList.contains('skribl-fit') && r.width > 50 && performance.getEntriesByName('first-contentful-paint').length > 0 && frames > 40, frames, pen: !!(window.__skriblBoot && window.__skriblBoot[flip ? 'flip' : 'pad']) && !window.SkriblEarly,
      early: !!window.SkriblEarly, sheet: !!sheet, lines, now, step: r1(step), span, color: col, rec, words: hint ? +getComputedStyle(hint).opacity : 0, errs, zoom: r1(window.visualViewport ? visualViewport.scale : 1), scroll: Math.round(scrollY),
      kept: Object.keys(localStorage).filter(k => /early/.test(k)).join(), box: { paper: [r.left + cv.clientLeft, r.top + cv.clientTop, cv.clientWidth, cv.clientHeight].map(r1) } }); };
})();
