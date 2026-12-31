/* The Pad before anybody draws, four ways, to be pressed and drawn on. Nothing is kept. */
{
  const $ = (id) => document.getElementById(id), body = document.body, pad = $('pad'), wrap = $('wrap'), sheet = $('sheet'), ink = $('ink');
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const PAPERS = [['Dark', '#0d0f14'], ['Paper', '#f6f2ea'], ['White', '#ffffff']], ROUND = 24, SIDE = 18, OVER = 270, FOOT = 58;      // (the sheet may be turned past its paper's edges by these: to the screen's own sides, over the bar, and up over all that is above it)
  const SAY = {
    now: '<b>Now.</b> Words, four colours and more words, all sitting where the drawing goes.',
    paper: '<b>Just the paper.</b> Press the little fan and pick one: the page turns to it. Draw, and the fan becomes Undo and Redo.',
    corner: '<b>A corner turned up.</b> Press the corner: the next paper is under it. Draw, and it lies flat.',
    words: '<b>Your handwriting,</b> and nothing under it. It goes as you begin. The fan is here too.',
  };
  let way = 'paper', on = '#f6f2ea', lines = [], gone = [], line = null, state = 'blank', since = 0, tick = 0, moving = 0, P = null, to = null, W = 0, H = 0, D = 1;      // (to: the paper it is being turned to, where that was picked)

  /* ---- The paper, and its corner ---- */
  const dark = () => body.dataset.day === 'dark';
  const lum = (h) => { const v = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255); return .2126 * v[0] ** 2.2 + .7152 * v[1] ** 2.2 + .0722 * v[2] ** 2.2; };
  const mix = (a, b, k) => '#' + [1, 3, 5].map((i) => Math.round(parseInt(a.slice(i, i + 2), 16) * (1 - k) + parseInt(b.slice(i, i + 2), 16) * k).toString(16).padStart(2, '0')).join('');
  const after = (c) => { const i = PAPERS.findIndex((p) => p[1] === c), turn = ['#f6f2ea', '#0d0f14', '#ffffff']; return i < 0 ? turn[0] : turn[(turn.indexOf(c) + 1) % 3]; };
  const rest = () => [W - 54, H - 50];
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
  function lift() { const c = rest(); $('corner').hidden = false; go(flat(), c, 300, straight(flat(), c)); }
  function lie() { $('corner').hidden = true; if (!P) return; const a = P; go(a, null, 170, straight(a, flat())); }
  function turn(next) {
    const a = P || (next ? flat() : rest()), z = [-1.3 * W, -1.1 * H], c = [W * .2, H * .72];
    if (to) { on = to; P = null; }      // (picked again on the way: the one it was going to is there)
    to = next || after(on); $('corner').hidden = true; dress();
    go(a, null, 720, (e) => [0, 1].map((i) => (1 - e) ** 2 * a[i] + 2 * e * (1 - e) * c[i] + e * e * z[i]), () => { on = to; to = P = null; draw(); dress(); if (state === 'blank' && way === 'corner') lift(); });
  }
  /* A paper picked by its name: the page is turned to it, too. */
  function paper(c) { if (c !== on || to) turn(c); }

  /* ---- What is drawn ---- */
  function stroke(g, s) {
    const p = s.p; g.strokeStyle = g.fillStyle = '#7c5cff'; g.lineCap = g.lineJoin = 'round'; g.lineWidth = 5;
    if (p.length < 2) { g.beginPath(); g.arc(p[0][0], p[0][1], 2.6, 0, 7); g.fill(); return; }
    g.beginPath(); g.moveTo(...p[0]); for (let i = 1; i < p.length - 1; i++) g.quadraticCurveTo(p[i][0], p[i][1], (p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2); g.lineTo(...p[p.length - 1]); g.stroke();
  }
  function drawn() { const g = ink.getContext('2d'); g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, W, H); lines.forEach((s) => stroke(g, s)); }
  function begin() {
    if (state === 'blank') { state = 'drawing'; since = Date.now(); clearInterval(tick); tick = setInterval(clock, 250); clock(); if (to) { cancelAnimationFrame(moving); on = to; to = P = null; draw(); } if (way === 'corner') lie(); shut(); dress(); }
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
  function empty() { state = 'blank'; clearInterval(tick); if (way === 'corner') lift(); }
  $('fin').onclick = () => { state = 'done'; clearInterval(tick); dress(); };

  /* ---- What stands round it ---- */
  const dots = () => '<div class="papers" role="group" aria-label="Paper">' + PAPERS.map(([n, c]) => `<button type="button" data-paper="${c}" aria-pressed="${c === (to || on)}"><i style="background-color:${c}"></i>${n}</button>`).join('') + `<label class="${PAPERS.some((p) => p[1] === (to || on)) ? '' : 'is-on'}"><i class="any"></i>Color<input type="color" value="#2d1b4e" aria-label="Any colour for the paper"></label></div>`;
  function fan() {
    const pen = dark() ? '#b7bccb' : '#3f3d52', others = PAPERS.map((p) => p[1]).filter((c) => c !== (to || on)).slice(0, 2), one = (c, a, x) => `<g transform="translate(${x} 0) rotate(${a} 18 30)"><rect x="10.5" y="4.5" width="15" height="21" rx="3.2" fill="${c}" stroke="${pen}" stroke-width="1.7"/></g>`;
    return `<svg viewBox="0 0 36 34" aria-hidden="true">${one(others[0], -20, -2)}${one(others[1], 20, 2)}${one(to || on, 0, 0)}</svg>`;
  }
  const open = (o) => { $('tray').classList.toggle('is-up', o); $('tray').inert = !o; $('fan').setAttribute('aria-expanded', o); }, shut = () => open(false);
  function dress() {
    const blank = state === 'blank' && !lines.length, fans = blank && !gone.length && (way === 'paper' || way === 'words');
    $('rest').inert = state === 'drawing'; $('rec').inert = state !== 'drawing';
    const post = $('post'); post.classList.toggle('is-on', state === 'done'); post.classList.toggle('is-none', state !== 'done'); post.classList.toggle('is-out', state !== 'done' && way !== 'now');
    $('undo').disabled = !lines.length; $('redo').disabled = !gone.length;
    ['undo', 'redo'].forEach((i) => $(i).classList.toggle('is-away', fans)); $('fan').classList.toggle('is-away', !fans); $('fan').innerHTML = fan();
    $('words').classList.toggle('is-gone', !blank);
    $('tray').innerHTML = dots() + '<p>This paper stays with your drawing</p>';
    const w = $('words'); if (way === 'now') w.querySelectorAll('[data-paper]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.paper === on));
    w.style.color = ''; const L = lum(on) > .3; w.style.setProperty('--hand', L ? 'rgba(20,23,29,.67)' : 'rgba(246,247,249,.55)'); w.style.setProperty('--sub', L ? 'rgba(20,23,29,.62)' : 'rgba(246,247,249,.5)');
  }
  $('fan').onclick = () => open(!$('tray').classList.contains('is-up'));
  function picks(e) { const b = e.target.closest('[data-paper]'); if (!b) return; paper(b.dataset.paper); shut(); if (way === 'now') $('words').classList.add('is-gone'); }
  $('tray').addEventListener('click', picks); $('words').addEventListener('click', picks);
  ['tray', 'words'].forEach((i) => $(i).addEventListener('change', (e) => { if (e.target.type === 'color') { paper(e.target.value); shut(); if (way === 'now') $('words').classList.add('is-gone'); } }));
  addEventListener('keydown', (e) => { if (e.key === 'Escape') shut(); });
  addEventListener('pointerdown', (e) => { if (!e.target.closest('#tray, #fan, #ink')) shut(); });
  $('corner').onclick = () => turn();

  function start() {
    cancelAnimationFrame(moving); clearInterval(tick); to = null; lines = []; gone = []; line = null; state = 'blank'; P = null; on = dark() ? '#0d0f14' : '#f6f2ea'; shut(); pad.classList.remove('is-drawing');
    const hand = $('hand').innerHTML; $('words').innerHTML = way === 'words' ? hand : way === 'now' ? hand + '<p class="sub">Blooby records as you go — Done keeps it in your Studio</p>' + dots() + '<p class="stay">This paper stays with your drawing</p>' : '';
    $('corner').hidden = true; $('say').innerHTML = SAY[way]; document.querySelectorAll('[data-way]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.way === way)); $('day').textContent = dark() ? 'By day' : 'In the dark';
    drawn(); draw(); dress(); if (way === 'corner') lift();
  }
  function size() {
    const r = wrap.getBoundingClientRect(); if (r.width === W && r.height === H) return; W = r.width; H = r.height; D = Math.min(3, devicePixelRatio || 1);
    ink.width = Math.round(W * D); ink.height = Math.round(H * D); sheet.width = Math.round((W + 2 * SIDE) * D); sheet.height = Math.round((H + OVER + FOOT) * D);
    sheet.style.cssText = `left:${-SIDE}px;top:${-OVER}px;width:${W + 2 * SIDE}px;height:${H + OVER + FOOT}px`; if (P) P = rest(); draw(); drawn();
  }
  $('ways').addEventListener('click', (e) => { const b = e.target.closest('[data-way]'); if (b) { way = b.dataset.way; start(); } });
  $('day').onclick = () => { body.dataset.day = dark() ? 'light' : 'dark'; start(); };
  $('over').onclick = start;
  const seen = document.documentElement.dataset.theme; body.dataset.day = seen === 'dark' || seen !== 'light' && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  const watch = new ResizeObserver(size); watch.observe(wrap); size(); start();
}
