/* The Pad before anybody draws: "Draw anything" is there as it opens, and goes to vapour, three ways to choose from (vapour.js). To be pressed and drawn on. Nothing is kept. */
{
  const $ = (id) => document.getElementById(id), body = document.body, pad = $('pad'), wrap = $('wrap'), sheet = $('sheet'), ink = $('ink');
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const PAPERS = [['Dark', '#0d0f14'], ['Paper', '#f6f2ea'], ['White', '#ffffff']], ROUND = 24, SIDE = 18, OVER = 270, FOOT = 58;      // (the sheet may be turned past its paper's edges by these: to the screen's own sides, over the bar, and up over all that is above it)
  const SAY = {
    mist: '<b>Mist.</b> It comes apart in tiny grains, and they lift away.',
    steam: '<b>Steam.</b> The letters loosen and thin out as they rise.',
    dries: '<b>Dries.</b> It dries off the paper, down to a hair, and it’s gone.',
  }, HOLD = 1150, HAND = $('hand').content.querySelector('path').getAttribute('d').split('M').filter(Boolean).map((q) => q.split('L').map((p) => p.trim().split(/[ ,]+/).map(Number)));      // (how long the words are there to read; and the hand they are in, point after point)
  let way = 'mist', words = null, going = 0, on = '#f6f2ea', lines = [], gone = [], line = null, state = 'blank', since = 0, tick = 0, moving = 0, P = null, to = null, W = 0, H = 0, D = 1;      // (to: the paper it is being turned to, where that was picked)

  /* ---- The paper, and its corner ---- */
  const dark = () => body.dataset.day === 'dark';
  const lum = (h) => { const v = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255); return .2126 * v[0] ** 2.2 + .7152 * v[1] ** 2.2 + .0722 * v[2] ** 2.2; };
  const mix = (a, b, k) => '#' + [1, 3, 5].map((i) => Math.round(parseInt(a.slice(i, i + 2), 16) * (1 - k) + parseInt(b.slice(i, i + 2), 16) * k).toString(16).padStart(2, '0')).join('');
  const after = (c) => { const i = PAPERS.findIndex((p) => p[1] === c), turn = ['#f6f2ea', '#0d0f14', '#ffffff']; return i < 0 ? turn[0] : turn[(turn.indexOf(c) + 1) % 3]; };
  function page(g, c) { g.beginPath(); g.roundRect(0, 0, W, H, ROUND); g.fillStyle = c; g.fill(); }
  function rim(g, c) { g.beginPath(); g.roundRect(.5, .5, W - 1, H - 1, ROUND - .5); g.strokeStyle = c; g.lineWidth = 1; g.stroke(); }
  const half = (g, m, n, side) => { const t = [-n[1], n[0]], L = 4 * (W + H), q = (a, b) => [m[0] + t[0] * a + n[0] * b, m[1] + t[1] * a + n[1] * b]; g.beginPath(); g.moveTo(...q(-L, 0)); g.lineTo(...q(L, 0)); g.lineTo(...q(L, side * L)); g.lineTo(...q(-L, side * L)); g.closePath(); g.clip(); };
  /* The sheet with its corner taken from where it lies to P: what still lies flat, what has come away with its own back to us, and the next paper where it was. */
  function draw() {
    const g = sheet.getContext('2d'), line = dark() ? 'rgba(255,255,255,.2)' : 'rgba(0,0,0,.2)', under = to || after(on);
    g.setTransform(D, 0, 0, D, SIDE * D, OVER * D); g.clearRect(-SIDE, -OVER, W + 2 * SIDE, H + OVER + FOOT);
    g.save(); g.shadowColor = dark() ? 'rgba(0,0,0,.5)' : 'rgba(20,24,40,.16)'; g.shadowBlur = 2 * D; g.shadowOffsetY = D; page(g, P ? under : on); g.restore();
    if (!P) return rim(g, line);
    rim(g, line);
    const C = [W, H], d = [C[0] - P[0], C[1] - P[1]], l = Math.hypot(...d) || 1, n = [d[0] / l, d[1] / l], m = [(C[0] + P[0]) / 2, (C[1] + P[1]) / 2], k = n[0] * m[0] + n[1] * m[1], light = lum(on) > .3;
    g.save(); half(g, m, n, -1); page(g, on); rim(g, line); g.restore();
    const back = light ? mix(on, '#8d7f63', .17) : mix(on, '#b9b0dd', .2), edge = light ? '#9c927c' : '#8f88ab', f = g.createLinearGradient(m[0], m[1], P[0], P[1]);
    f.addColorStop(0, mix(back, light ? '#5f5440' : '#000000', .2)); f.addColorStop(.3, back); f.addColorStop(1, mix(back, '#ffffff', light ? .5 : .12));
    g.save(); half(g, m, n, -1); g.save(); g.transform(1 - 2 * n[0] * n[0], -2 * n[0] * n[1], -2 * n[0] * n[1], 1 - 2 * n[1] * n[1], 2 * k * n[0], 2 * k * n[1]); g.beginPath(); g.roundRect(0, 0, W, H, ROUND); g.restore(); g.fillStyle = f; g.fill(); g.strokeStyle = edge; g.lineWidth = 1.6; g.stroke(); g.restore();
    g.save(); g.beginPath(); g.roundRect(0, 0, W, H, ROUND); g.clip(); const t = [-n[1], n[0]], L = 2 * (W + H); g.beginPath(); g.moveTo(m[0] - t[0] * L, m[1] - t[1] * L); g.lineTo(m[0] + t[0] * L, m[1] + t[1] * L); g.strokeStyle = edge; g.lineWidth = 1; g.stroke(); g.restore();
  }
  /* From one place to another in `ms`, by a frame's own clock. */
  function go(from, to, ms, by, end) {
    cancelAnimationFrame(moving);
    if (still.matches) { P = to; draw(); if (end) end(); return; }
    let t0 = 0;
    moving = requestAnimationFrame(function step(t) { t0 = t0 || t; const q = Math.min(1, (t - t0) / ms), e = q < .5 ? 4 * q ** 3 : 1 - (-2 * q + 2) ** 3 / 2; P = by(e); draw(); if (q < 1) moving = requestAnimationFrame(step); else { P = to; draw(); if (end) end(); } });
  }
  const straight = (a, b) => (e) => [a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e];
  const flat = () => [W - .5, H - .5];
  function turn(next) {
    const a = P || flat(), z = [-1.3 * W, -1.1 * H], c = [W * .2, H * .72];
    if (to) { on = to; P = null; }      // (picked again on the way: the one it was going to is there)
    to = next; dress();
    go(a, null, 720, (e) => [0, 1].map((i) => (1 - e) ** 2 * a[i] + 2 * e * (1 - e) * c[i] + e * e * z[i]), () => { on = to; to = P = null; draw(); dress(); });
  }
  /* A paper picked by its name: the page is turned to it, too. */
  function paper(c) { off(); if (c !== on || to) turn(c); }

  /* ---- The words, and how they go ---- */
  function speak() {
    const c = $('vap'), k = 164 / 530, w = 164, h = 28.3; cancelAnimationFrame(going); c.classList.remove('is-off'); c.width = Math.round(W * D); c.height = Math.round(H * D);
    const L = lum(on) > .3; words = vapour(c, HAND.map((q) => q.map((p) => [(W - w) / 2 + p[0] * k, (H - h) / 2 + p[1] * k])), way, L ? [95, 95, 97] : [141, 143, 146], { wide: 9 * k, box: [W, H], pen: L ? [109, 76, 240] : [150, 126, 255], ground: [1, 3, 5].map((i) => parseInt(on.slice(i, i + 2), 16)) });
    words.at(0); let t0 = 0; const mine = words;
    if (still.matches) { going = 0; setTimeout(() => { if (words === mine) off(); }, HOLD + 600); return; }
    going = requestAnimationFrame(function step(t) { t0 = t0 || t; const q = t - t0 - HOLD; if (words !== mine) return; if (q > 0) mine.at(q); if (q < mine.long) going = requestAnimationFrame(step); else { words = null; } });
  }
  // Somebody begins, or turns to another paper: what is left of them goes at once.
  function off() { if (!words) return; words = null; $('vap').classList.add('is-off'); }

  /* ---- What is drawn ---- */
  function stroke(g, s) {
    const p = s.p; g.strokeStyle = g.fillStyle = '#7c5cff'; g.lineCap = g.lineJoin = 'round'; g.lineWidth = 5;
    if (p.length < 2) { g.beginPath(); g.arc(p[0][0], p[0][1], 2.6, 0, 7); g.fill(); return; }
    g.beginPath(); g.moveTo(...p[0]); for (let i = 1; i < p.length - 1; i++) g.quadraticCurveTo(p[i][0], p[i][1], (p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2); g.lineTo(...p[p.length - 1]); g.stroke();
  }
  function drawn() { const g = ink.getContext('2d'); g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, W, H); lines.forEach((s) => stroke(g, s)); }
  function begin() {
    if (state === 'blank') { state = 'drawing'; since = Date.now(); clearInterval(tick); tick = setInterval(clock, 250); clock(); if (to) { cancelAnimationFrame(moving); on = to; to = P = null; draw(); } off(); shut(); dress(); }
    else if (state === 'done') { state = 'drawing'; dress(); }
  }
  function clock() { const s = Math.floor((Date.now() - since) / 1000); $('clock').textContent = Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); }
  ink.addEventListener('pointerdown', (e) => {
    if (line || e.button) return;
    if ($('tray').classList.contains('is-up')) { shut(); }
    e.preventDefault(); ink.setPointerCapture(e.pointerId);
    const r = ink.getBoundingClientRect(); line = { id: e.pointerId, p: [[e.clientX - r.left, e.clientY - r.top]] }; lines.push(line); gone = []; begin(); pad.classList.add('is-drawing'); drawn();
  });
  ink.addEventListener('pointermove', (e) => { if (!line || e.pointerId !== line.id) return; const r = ink.getBoundingClientRect(), all = e.getCoalescedEvents ? e.getCoalescedEvents() : []; (all.length ? all : [e]).forEach((q) => line.p.push([q.clientX - r.left, q.clientY - r.top])); drawn(); });
  const up = (e) => { if (!line || e.pointerId !== line.id) return; line = null; pad.classList.remove('is-drawing'); dress(); };
  ['pointerup', 'pointercancel', 'lostpointercapture'].forEach((k) => ink.addEventListener(k, up));
  wrap.addEventListener('touchmove', (e) => { if (e.cancelable) e.preventDefault(); }, { passive: false });
  $('undo').onclick = () => { if (lines.length) gone.push(lines.pop()); drawn(); if (!lines.length) empty(); dress(); };
  $('redo').onclick = () => { if (!gone.length) return; lines.push(gone.pop()); const g = gone; drawn(); begin(); gone = g; dress(); };
  function empty() { state = 'blank'; clearInterval(tick); }
  $('fin').onclick = () => { state = 'done'; clearInterval(tick); dress(); };

  /* ---- What stands round it ---- */
  const dots = () => '<div class="papers" role="group" aria-label="Paper">' + PAPERS.map(([n, c]) => `<button type="button" data-paper="${c}" aria-pressed="${c === (to || on)}"><i style="background-color:${c}"></i>${n}</button>`).join('') + `<label class="${PAPERS.some((p) => p[1] === (to || on)) ? '' : 'is-on'}"><i class="any"></i>Color<input type="color" value="#2d1b4e" aria-label="Any colour for the paper"></label></div>`;
  function fan() {
    const pen = dark() ? '#b7bccb' : '#3f3d52', others = PAPERS.map((p) => p[1]).filter((c) => c !== (to || on)).slice(0, 2), one = (c, a, x) => `<g transform="translate(${x} 0) rotate(${a} 18 30)"><rect x="10.5" y="4.5" width="15" height="21" rx="3.2" fill="${c}" stroke="${pen}" stroke-width="1.7"/></g>`;
    return `<svg viewBox="0 0 36 34" aria-hidden="true">${one(others[0], -20, -2)}${one(others[1], 20, 2)}${one(to || on, 0, 0)}</svg>`;
  }
  const open = (o) => { $('tray').classList.toggle('is-up', o); $('tray').inert = !o; $('fan').setAttribute('aria-expanded', o); }, shut = () => open(false);
  function dress() {
    const blank = state === 'blank' && !lines.length, fans = blank && !gone.length;
    $('rest').inert = state === 'drawing'; $('rec').inert = state !== 'drawing';
    const post = $('post'); post.classList.toggle('is-on', state === 'done'); post.classList.toggle('is-none', state !== 'done'); post.classList.toggle('is-out', state !== 'done');
    $('undo').disabled = !lines.length; $('redo').disabled = !gone.length;
    ['undo', 'redo'].forEach((i) => $(i).classList.toggle('is-away', fans)); $('fan').classList.toggle('is-away', !fans); $('fan').innerHTML = fan();
    $('tray').innerHTML = dots() + '<p>This paper stays with your drawing</p>';
  }
  $('fan').onclick = () => open(!$('tray').classList.contains('is-up'));
  $('tray').addEventListener('click', (e) => { const b = e.target.closest('[data-paper]'); if (b) { paper(b.dataset.paper); shut(); } });
  $('tray').addEventListener('change', (e) => { if (e.target.type === 'color') { paper(e.target.value); shut(); } });
  addEventListener('keydown', (e) => { if (e.key === 'Escape') shut(); });
  addEventListener('pointerdown', (e) => { if (!e.target.closest('#tray, #fan, #ink')) shut(); });

  function start() {
    cancelAnimationFrame(moving); clearInterval(tick); to = null; lines = []; gone = []; line = null; state = 'blank'; P = null; on = dark() ? '#0d0f14' : '#f6f2ea'; shut(); pad.classList.remove('is-drawing');
    $('say').innerHTML = SAY[way]; document.querySelectorAll('[data-way]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.way === way)); $('day').textContent = dark() ? 'By day' : 'In the dark';
    drawn(); draw(); dress(); speak();
  }
  function size() {
    const r = wrap.getBoundingClientRect(); if (r.width === W && r.height === H) return; W = r.width; H = r.height; D = Math.min(3, devicePixelRatio || 1);
    ink.width = Math.round(W * D); ink.height = Math.round(H * D); sheet.width = Math.round((W + 2 * SIDE) * D); sheet.height = Math.round((H + OVER + FOOT) * D);
    sheet.style.cssText = `left:${-SIDE}px;top:${-OVER}px;width:${W + 2 * SIDE}px;height:${H + OVER + FOOT}px`; draw(); drawn(); if (words) speak();
  }
  $('ways').addEventListener('click', (e) => { const b = e.target.closest('[data-way]'); if (b) { way = b.dataset.way; start(); } });
  $('day').onclick = () => { body.dataset.day = dark() ? 'light' : 'dark'; start(); };
  $('over').onclick = start;
  const seen = document.documentElement.dataset.theme; body.dataset.day = seen === 'dark' || seen !== 'light' && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  const watch = new ResizeObserver(size); watch.observe(wrap); size(); start();
}
