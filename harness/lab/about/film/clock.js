/* A PAGE WHOSE TIME IS GIVEN TO IT: once CLOCK.hold() is said, its timers, its frames, performance.now and everything that moves on it (CSS's too) go on only by
   CLOCK.step(ms). So it can be filmed a frame at a time, as smooth as it is on a phone, however busy the box is. */
(() => {
  const now = performance.now.bind(performance), R = window.requestAnimationFrame.bind(window), CR = window.cancelAnimationFrame.bind(window), S = window.setTimeout.bind(window), CS = window.clearTimeout.bind(window);
  let on = false, T = 0, n = 1e8; const frames = new Map(), due = new Map(), seen = new WeakMap();
  performance.now = () => on ? T : now();
  window.requestAnimationFrame = (f) => on ? (frames.set(++n, f), n) : R(f); window.cancelAnimationFrame = (i) => { if (!frames.delete(i)) CR(i); };
  window.setTimeout = (f, ms, ...a) => { if (!on) return S(f, ms, ...a); due.set(++n, { at: T + (+ms || 0), f, a }); return n; }; window.clearTimeout = (i) => { if (!due.delete(i)) CS(i); };
  const moving = () => document.getAnimations().forEach((a) => { if (a.playState === 'finished') return; if (!seen.has(a)) { seen.set(a, T - (a.currentTime || 0)); a.pause(); }
    const t = T - seen.get(a), end = a.effect ? a.effect.getComputedTiming().endTime : 0; if (t >= end) { try { a.finish(); } catch (e) { a.currentTime = t; } } else a.currentTime = t; });
  window.CLOCK = { hold() { T = now(); on = true; }, step(ms) { T += ms;
    for (;;) { const next = [...due].filter(([, d]) => d.at <= T).sort((a, b) => a[1].at - b[1].at)[0]; if (!next) break; due.delete(next[0]); next[1].f(...next[1].a); }
    moving(); const all = [...frames.values()]; frames.clear(); all.forEach((f) => f(T)); moving(); } };
})();
