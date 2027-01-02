/* What an iPhone answers, as it is asked to keep its screen on: every asking, every yes and no, and every letting go, with the page's own milliseconds. Put in as the page begins. */
(() => {
  const t0 = performance.now(), w = { log: [], has: 'wakeLock' in navigator, safe: window.isSecureContext }, say = (s) => w.log.push(Math.round(performance.now() - t0) + ' ' + s);
  if (w.has) {
    // (Held by the window: an object nobody holds is thrown away in this engine and made again as it is asked for, and what was put on it goes with it. Jan 1: two pages said nothing at all.)
    const L = window.__wlHeld = navigator.wakeLock, R = L.request.bind(L);
    L.request = (k) => { say('ask'); return R(k).then((l) => { say('yes'); l.addEventListener('release', () => say('let go')); return l; }, (e) => { say('no ' + e.name); throw e; }); };
  }
  ['touchend', 'click'].forEach((e) => window.addEventListener(e, () => say(e), true));
  // A page that asks by itself, which nobody has touched.
  if (/alone/.test(location.search)) addEventListener('load', () => setTimeout(() => navigator.wakeLock && navigator.wakeLock.request('screen').catch(() => {}), 400));
  // What of it is on the glass, over the home bar.
  // ...and one that asks again by itself, six seconds after it was once given: no finger near it.
  if (/again/.test(location.search)) { const t = setInterval(() => { if (!w.log.some((x) => / yes$/.test(x))) return; clearInterval(t); setTimeout(() => { say('BY ITSELF'); navigator.wakeLock.request('screen').then((l) => setTimeout(() => l.release(), 500), () => {}); }, 6000); }, 200); }
  const box = (e) => { const r = e && e.getBoundingClientRect(), t = r && Math.max(0, r.top), f = r && Math.min(innerHeight - 110, r.bottom); return r && r.width && f - t > 12 ? [r.left, t, r.width, f - t] : null; };
  window.LAB = () => {
    const S = window.SEAT || { posts: {} }, b = {}, p = document.getElementById('playerPlayBtn'), card = Object.values(S.posts).map((i) => document.querySelector('.post-card[data-post="' + i + '"]')).find((c) => c && box(c.querySelector('.skribl-inline')));
    const own = document.querySelector('.post-page .skribl-inline'), I = own || card && card.querySelector('.skribl-inline'), P = I && I._skriblInline;
    b.play = box(p); b.drawing = box(I); b.words = card && box(card.querySelector('.post-time, time, .post-name'));
    Object.keys(b).forEach((k) => { if (!b[k]) delete b[k]; });
    return JSON.stringify({ at: location.pathname, has: w.has, safe: w.safe, log: w.log.slice(-16), now: Math.round(performance.now() - t0), plays: p && b.play ? p.getAttribute('aria-label') : P ? P.state().state : '', awake: !!window.SkriblAwake, box: b });
  };
})();
