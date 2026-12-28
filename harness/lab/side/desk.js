/* The desk: pressed, a tab opens its drawer and the paper goes left for it; pressed again, or the paper touched, it goes away. */
(function () {
  const IC = {
    pen: '<path d="M -27.18 10.18 C -20.18 7.18 -16.18 13.18 -10.18 10.18" fill="none" stroke="#7c5cff" stroke-width="2.4" stroke-linecap="round"/><path d="M 2.19 -7.71 L 7.71 -2.19 L 3.18 4.31 C -0.57 7.07 -5.3 8.56 -10.18 10.18 C -8.56 5.3 -7.07 0.57 -4.31 -3.18 Z" fill="currentColor" stroke="none"/><path d="M 4.38 -10.61 L 10.61 -4.38 L 8.98 -2.76 L 2.76 -8.98 Z" fill="currentColor" stroke="none"/><path d="M -5.12 8.46 C -6.77 9.06 -8.47 9.61 -10.18 10.18 C -9.61 8.47 -9.06 6.77 -8.46 5.12 Z" fill="#7c5cff" stroke="none"/><path d="M -1.84 1.84 L -6.79 6.79" fill="none" stroke="#7c5cff" stroke-width="1.25"/><circle cx="-1.13" cy="1.13" r="1.75" fill="#7c5cff" stroke="none"/>',
    text: '<path d="M5 7V5h14v2"/><path d="M12 5v14"/><path d="M9 19h6"/>',
    photo: '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/>',
    music: '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>' };
  const NAME = { pen: 'Pen', text: 'Text', photo: 'Photo', music: 'Music' }, KEYS = ['pen', 'text', 'photo', 'music'];
  const PAPER = { pad: 1134, flip: 1001 }, STRIP = { pad: 0, flip: 1068 }, TOP = 76, W = 1430, EASE = 'cubic-bezier(.22,.8,.24,1)', MS = 280;
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  // Where everything stands, shut and open, for each way: the tabs, the drawer, and how far the paper goes.
  function plan(way, ed) {
    const P = PAPER[ed], clear = (x) => Math.max(0, STRIP[ed] - x);
    if (way === 'a') { const d = W - 16 - 392, t = d - 10 - 62, s = Math.max(P - (t - 14), clear(d - 16)); return { shut: P + 14, open: t, drawer: d, shift: Math.max(0, s) }; }
    if (way === 'b') { const d = W - 16 - 392, s = Math.max(P - 1 - (d - 61), clear(d - 16)); const t = P - 1 - Math.max(0, s); return { shut: P - 1, open: t, drawer: d, shift: Math.max(0, s), gap: d - 61 - t }; }
    if (way === 'c' || way === 'd') { const t = 1440 - (way === 'd' ? 62 : 60), d = t - 10 - 392; return { shut: t, open: t, drawer: d, shift: Math.max(0, P - (d - 16), clear(d - 16)), w: 1440 - t }; }
    if (way === 'e') { const t = 1440 - 10 - 62, d = t - 392; return { shut: t, open: t, drawer: d, shift: Math.max(0, P - (d - 16), clear(d - 16)), w: 62 }; }
    const d = W - 16 - 392; return { shut: 0, open: 0, drawer: d, shift: Math.max(0, P - (d - 40), clear(d - 16)) };
  }
  function item(k, y) { return `<i data-k="${k}" style="top:${y}px"><svg class="${k}" viewBox="${k === 'pen' ? '-28.78 -11.21 39.99 23.85' : '0 0 24 24'}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IC[k]}</svg><b>${NAME[k]}</b></i>`; }
  window.Desk = function (el, o) {
    const keys = o.keys || KEYS, step = o.way === 'b' ? 58 : 56, p = plan(o.way, o.ed), src = (n) => `${o.base || 'img/'}${o.ed}-${n}-${o.th}.webp`;
    const kept = ['seen', 'close'].filter((c) => el.classList.contains(c)); el.className = ['desk', `way-${o.way}`, o.th, ...kept].join(' '); el.style.setProperty('--n', keys.length); el.style.setProperty('--gap', (p.gap || 0) + 'px');
    const list = (f) => keys.map((k, i) => f(k, i * step)).join('');
    const st = o.way === 'a' || o.way === 'd' ? `${o.way === 'd' ? '<span class="in">' : ''}<span class="art groove"></span>${list(item)}<span class="card"><span class="art face"></span><span class="lens"><span class="said">${list(item)}</span></span></span>${o.way === 'd' ? '</span>' : ''}`
      : o.way === 'b' ? list((k, y) => `<span class="tab" data-k="${k}" style="top:${y + 18}px">${item(k, 0).replace(' style="top:0px"', '')}</span>`) : `<span class="card"></span>${list(item)}${o.way === 'e' ? '<span class="join"></span>' : ''}`;
    el.innerHTML = `<img class="pg" src="${src('page')}" alt=""><div class="col"><img src="${src('col')}" alt="${o.ed === 'pad' ? 'The Pad' : 'Flip'} on a computer"></div>`
      + (o.way === 'e' ? `<span class="frame" style="left:${p.drawer}px;top:${TOP}px"></span>` : '') + `${keys.map((k) => `<img class="dr" data-k="${k}" src="${src(k)}" alt="" style="left:${p.drawer - 4}px;top:${TOP - 4}px">`).join('')}<div class="st" style="left:${p.shut}px;top:${TOP}px">${st}</div>`
      + keys.map((k, i) => `<button type="button" data-k="${k}" aria-pressed="false" aria-label="${NAME[k]}" style="width:${p.w || 62}px;height:${step}px;top:${TOP + i * step + (o.way === 'b' ? 16 : 3)}px;left:${p.shut}px;z-index:4"></button>`).join('')
      + `<button type="button" class="away" aria-label="Put the drawer away" tabindex="-1" style="left:0;top:${TOP}px;width:1440px;height:713px;z-index:1;cursor:default"></button>`;
    const col = el.querySelector('.col'), tabs = el.querySelector('.st'), card = el.querySelector('.card'), said = el.querySelector('.said'), hits = [...el.querySelectorAll('button[data-k]')], drs = [...el.querySelectorAll('.dr')];
    let on = null;
    const go = (e, to, ms) => { e.style.transition = still.matches || !ms ? 'none' : `transform ${ms}ms ${EASE}, opacity ${ms}ms ease`; Object.assign(e.style, to); };
    function open(k, quick) {
      const was = on; on = k === on ? null : k; const ms = quick ? 0 : MS, x = on ? -p.shift : 0, tx = (on ? p.open : p.shut) - p.shut;
      go(col, { transform: `translateX(${x}px)` }, ms); go(tabs, { transform: `translateX(${tx}px)` }, ms); tabs.classList.toggle('open', !!on);
      hits.forEach((b) => { b.style.transform = `translateX(${tx}px)`; b.style.width = (p.w || 62) + (on ? p.gap || 0 : 0) + 'px'; b.setAttribute('aria-pressed', String(b.dataset.k === on)); });
      el.querySelectorAll(o.way === 'b' ? '.tab' : o.way === 'c' || o.way === 'e' ? '.st i' : '.none').forEach((t) => t.classList.toggle('on', t.dataset.k === on));
      const join = tabs.querySelector('.join');
      if (join) {      // (the drawer's own frame, with theirs)
        const f = el.querySelector('.frame'), own = keys.length * 56 + 10, h = on ? drs.find((x) => x.dataset.k === on).offsetHeight - 8 : 0;
        if (on) { f.style.height = h + 'px'; f.classList.toggle('long', h > own); tabs.classList.toggle('under', h >= own); join.style.height = Math.min(h, own) + 'px'; }
        if (on && !was) { go(f, { transform: 'translateX(24px)', opacity: 0 }, 0); void f.offsetWidth; }
        go(f, { transform: on ? 'none' : 'translateX(24px)', opacity: on ? 1 : 0 }, on ? ms : ms * .7);
      }
      if (card && on) { const y = keys.indexOf(on) * step, m = was ? 300 : 0; go(card, { transform: `translateY(${y}px)` }, m); if (m) card.style.transition += ', opacity .16s ease'; else { void card.offsetWidth; card.style.transition = 'opacity .16s ease'; } if (said) go(said, { transform: `translateY(${-y}px)` }, m); }
      drs.forEach((d) => { const up = d.dataset.k === on; if (up) { if (!was) { go(d, { transform: 'translateX(24px)', opacity: 0 }, 0); void d.offsetWidth; go(d, { transform: 'none', opacity: 1 }, ms); } else go(d, { transform: 'none', opacity: 1 }, 0); } else go(d, { transform: on ? 'none' : 'translateX(24px)', opacity: 0 }, on || d.dataset.k !== was ? 0 : ms * .7); });
      if (o.said) o.said(on);
    }
    hits.forEach((b) => b.addEventListener('click', () => open(b.dataset.k))); 
    // (Anywhere but the drawer itself.)
    el.querySelector('.away').addEventListener('click', (e) => { const d = on && drs.find((x) => x.dataset.k === on).getBoundingClientRect(); if (d && !(e.clientX > d.left && e.clientX < d.right && e.clientY > d.top && e.clientY < d.bottom)) open(on); });
    if (o.open) { const im = drs.find((x) => x.dataset.k === o.open), go_ = () => { if (on === null) open(o.open, true); }; if (im.complete && im.naturalWidth) go_(); else im.addEventListener('load', go_, { once: true }); }
    el.querySelectorAll('img').forEach((i) => { if (i.decode) i.decode().catch(() => {}); });
    if (!el.dataset.watched && window.IntersectionObserver) { el.dataset.watched = '1'; new IntersectionObserver((l) => l.forEach((e) => el.classList.toggle('seen', e.isIntersecting)), { rootMargin: '200px' }).observe(el.parentElement || el); }
    return { open, plan: p, on: () => on };
  };
})();
