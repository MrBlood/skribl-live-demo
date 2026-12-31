/* A profile of Blooby's whose face is alive, three ways and as now; and the sheet somebody would make a blink on: their face, and their eyes drawn once more, closed, right over it. */
{
  const $ = (id) => document.getElementById(id), body = document.body, still = matchMedia('(prefers-reduced-motion: reduce)'), KEY = 'a-face-that-moves';
  const PEOPLE = { juno: ['Juno Park', '@juno', 'Juno’s face', 2, 3], pug: ['Pip', '@pip', 'Pip’s face, a pug', 1, 3], cat: ['Theo Lind', '@theo', 'Theo’s face, a cat', 2, 2], snail: ['Mira Lopez', '@mira', 'Mira’s face, a snail', 3, 3], you: ['You', '@you', 'Your face', 0, 0] };
  const HOLD = ' <b>Keep a finger on the face.</b>', SAY = {
    now: 'It draws itself as the page opens, then keeps still.',
    blinks: 'It draws itself, then blinks now and then.' + HOLD,
    'blinks juno': 'It draws itself, then blinks now and then.' + HOLD + ' With the pen, draw the eyes closed yourself.',
    'blinks snail': 'It does what you drew over it. A snail pulls in its horns. <b>Keep a finger on it.</b>',
    'blinks you': 'That’s you, and now and then you blink.' + HOLD + ' The pen draws you again.',
    moves: 'A Flip of yours. Page one draws itself, then the pages turn, and again now and then. <b>Touch the face.</b>',
    breathes: 'The lines never quite settle, as in an old cartoon. It does it by itself, to every face.',
  };
  Object.entries(SAY).forEach(([k, w]) => { const p = document.createElement('p'); p.dataset.say = k; p.innerHTML = w; $('say').append(p); });
  FACES.juno.gone = Alive.under(FACES.juno.base, FACES.juno.over);
  let way = 'blinks', who = 'juno', live = null;
  try { const kept = JSON.parse(localStorage.getItem(KEY) || 'null'); if (kept && kept.base && kept.base.length) FACES.you = kept; } catch (e) { /* a page with nowhere to keep it */ }

  /* ---- The page ---- */
  const SIZE = 112;
  function small() {
    document.querySelectorAll('.who').forEach((b) => { const f = FACES[b.dataset.who], c = b.querySelector('canvas'); if (!f) return; const n = Math.round(56 * Math.min(3, devicePixelRatio || 1)); c.width = c.height = n; c.getContext('2d').drawImage(Alive.picture(f.base, n), 0, 0); });
    document.querySelector('.you').classList.toggle('has', !!FACES.you); $('tell').hidden = !!FACES.you;
  }
  function dress() {
    const p = PEOPLE[who]; $('name').textContent = p[0]; $('at').textContent = $('handle').textContent = p[1]; $('face').setAttribute('aria-label', p[2]); $('counts').innerHTML = `<b>${p[3]}</b> follower${p[3] === 1 ? '' : 's'} · <b>${p[4]}</b> following`; $('counts').style.visibility = $('acts').style.visibility = who === 'you' ? 'hidden' : '';
    const k = SAY[way + ' ' + who] ? way + ' ' + who : way; document.querySelectorAll('[data-say]').forEach((p) => { p.classList.toggle('is-on', p.dataset.say === k); p.setAttribute('aria-hidden', p.dataset.say !== k); });
    if (still.matches && way !== 'now') document.querySelector('[data-say].is-on').innerHTML = 'Your device asks for less motion, so every face here keeps still, as it would on Blooby.';
    $('day').textContent = body.dataset.day === 'dark' ? 'By day' : 'In the dark';
    document.querySelectorAll('[data-way]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.way === way));
    document.querySelectorAll('.who').forEach((b) => { b.setAttribute('aria-pressed', b.dataset.who === who); b.disabled = way === 'moves' && b.dataset.who !== 'juno'; });
    $('shut').inert = !(way === 'blinks' && (who === 'juno' || who === 'you')); $('shut').setAttribute('aria-label', who === 'you' ? 'Draw yourself again' : 'Draw the eyes closed yourself');
  }
  function show(how) { if (live) live.stop(); live = window.__live = Alive($('alive'), FACES[who], { size: SIZE, way }); dress(); if (how === 'live') live.live(); else live.play(3); }
  $('ways').addEventListener('click', (e) => { const b = e.target.closest('[data-way]'); if (!b) return; way = b.dataset.way; if (way === 'moves') who = 'juno'; show(); });
  $('foot').addEventListener('click', (e) => { const b = e.target.closest('[data-who]'); if (!b || b.disabled) return; if (b.dataset.who === 'you' && !FACES.you) return make('you'); who = b.dataset.who; show(); });
  $('shut').onclick = () => make(who === 'you' ? 'you' : 'shut');
  $('day').onclick = () => { body.dataset.day = body.dataset.day === 'dark' ? 'light' : 'dark'; dress(); };
  /* A finger on it: its eyes close, and open when the finger goes. A mouse that comes to it is blinked at. */
  const f = $('face'); f.addEventListener('pointerdown', (e) => { if (e.button) return; live.press(); });
  ['pointerup', 'pointercancel', 'pointerleave'].forEach((k) => addEventListener(k, () => live && live.release(), true)); f.addEventListener('contextmenu', (e) => e.preventDefault());
  f.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse' && way === 'blinks') live.hello(); });
  document.addEventListener('visibilitychange', () => { if (!document.hidden && live && live.mode) live.live(); });

  /* ---- The sheet it is made on ---- */
  const ink = $('ink'), stage = $('stage'), g = ink.getContext('2d');
  let step = '', base = [], over = [], gone = [], line = null, colour = '#1f1b2e', out = new Map(), raf = 0, n = 0;
  const WORDS = { face: ['Draw your face', 'Quick is fine. It draws itself just as you drew it.', 'Next'], shut: ['Now the eyes, closed', 'Draw them right over the open ones, and what is under your line goes.', 'Done'] };
  function paint() {
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, n, n); g.scale(n / 1000, n / 1000); const t = performance.now(); let more = false;
    base.forEach((l, i) => { const at = out.get(i); if (at === undefined) return Alive.line(g, l); const a = still.matches ? 0 : Math.max(0, 1 - (t - at) / 220); if (a > 0) { more = true; g.globalAlpha = a; Alive.line(g, l); g.globalAlpha = 1; } });
    over.forEach((l) => Alive.line(g, l)); if (line) Alive.line(g, line);
    if (more && !raf) raf = requestAnimationFrame(() => { raf = 0; paint(); });
  }
  function told() {
    const w = WORDS[step]; $('mk').textContent = w[0]; $('mp').textContent = w[1]; $('next').textContent = w[2]; $('next').disabled = !(step === 'face' ? base : over).length; $('undo').disabled = !(step === 'face' ? base : over).length; $('back').textContent = step === 'shut' && mine ? 'Back' : 'Cancel';
    document.querySelectorAll('[data-c]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.c === colour));
  }
  let mine = false;
  function make(what) {
    mine = what === 'you'; step = mine ? 'face' : 'shut'; base = mine ? [] : FACES.juno.base; over = []; gone = []; out = new Map(); colour = '#1f1b2e'; line = null; if (live) live.stop();
    const m = $('maker'); m.inert = false; m.classList.add('is-open'); document.querySelector('main').inert = true; told(); size(); $('next').focus({ preventScroll: true }); $('next').blur();
  }
  function close(how) { const m = $('maker'); m.classList.remove('is-open'); m.inert = true; document.querySelector('main').inert = false; small(); show(how); }
  function size() { const r = stage.getBoundingClientRect(), k = Math.round(stage.offsetWidth * Math.min(3, devicePixelRatio || 1)); if (!k) return; if (k !== n) { n = k; ink.width = ink.height = n; } paint(); return r; }
  const at = (e) => { const r = ink.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * 1000, (e.clientY - r.top) / r.height * 1000]; };
  const WIDE = () => step === 'shut' ? 19 : 22;
  ink.addEventListener('pointerdown', (e) => { if (line || e.button) return; e.preventDefault(); try { ink.setPointerCapture(e.pointerId); } catch (x) { /* gone already */ } const [x, y] = at(e); line = { c: colour, p: [x, y, WIDE() * .7, Math.round(performance.now())], id: e.pointerId }; paint(); });
  ink.addEventListener('pointermove', (e) => { if (!line || e.pointerId !== line.id) return; const all = e.getCoalescedEvents ? e.getCoalescedEvents() : []; (all.length ? all : [e]).forEach((q) => { const [x, y] = at(q), p = line.p, k = p.length - 4; if (Math.hypot(x - p[k], y - p[k + 1]) < 5) return; p.push(x, y, Math.min(WIDE(), p[k + 2] + 1.1), Math.round(performance.now())); }); paint(); });
  const up = (e) => {
    if (!line || e.pointerId !== line.id) return; const l = { c: line.c, p: line.p }; line = null; const p = l.p, m = p.length / 4; for (let i = 0; i < Math.min(5, m - 1); i++) p[p.length - 4 * i - 2] *= .62 + .076 * i;      // it thins as it lifts
    if (step === 'face') base.push(l); else { over.push(l); which(); } paint(); told();
  };
  ['pointerup', 'pointercancel', 'lostpointercapture'].forEach((k) => ink.addEventListener(k, up)); stage.addEventListener('touchmove', (e) => { if (e.cancelable) e.preventDefault(); }, { passive: false });
  function which() { gone = Alive.under(base, over); const t = performance.now(), was = out; out = new Map(gone.map((i) => [i, was.has(i) ? was.get(i) : t])); }
  $('inks').addEventListener('click', (e) => { const b = e.target.closest('[data-c]'); if (b) { colour = b.dataset.c; told(); } });
  $('undo').onclick = () => { (step === 'face' ? base : over).pop(); if (step === 'shut') which(); paint(); told(); };
  $('back').onclick = () => { if (step === 'shut' && mine) { step = 'face'; over = []; gone = []; out = new Map(); told(); return paint(); } close('live'); };
  $('next').onclick = () => {
    if (step === 'face') { step = 'shut'; over = []; colour = '#1f1b2e'; told(); return paint(); }
    if (mine) { const t0 = base[0].p[3]; base.forEach((l) => { for (let i = 0; i < l.p.length; i += 4) { l.p[i] = Math.round(l.p[i]); l.p[i + 1] = Math.round(l.p[i + 1]); l.p[i + 2] = Math.round(l.p[i + 2] * 10) / 10; l.p[i + 3] -= t0; } }); FACES.you = { base, over, gone }; try { localStorage.setItem(KEY, JSON.stringify(FACES.you)); } catch (e) { /* nowhere to keep it */ } who = 'you'; way = 'blinks'; close(); }
    else { FACES.juno.over = over; FACES.juno.gone = gone; way = 'blinks'; close('live'); }
  };
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && $('maker').classList.contains('is-open')) close('live'); });
  $('maker').addEventListener('pointerdown', (e) => { if (e.target === $('maker')) close('live'); });
  addEventListener('resize', () => { if ($('maker').classList.contains('is-open')) size(); });

  const ask = new URLSearchParams(location.search), theme = document.documentElement.dataset.theme; if (SAY[ask.get('way')]) way = ask.get('way'); if (FACES[ask.get('who')]) who = ask.get('who');
  body.dataset.day = ask.get('day') || (theme === 'dark' || theme !== 'light' && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'); if (ask.get('text')) body.style.webkitTextSizeAdjust = ask.get('text') + '%';
  /* A new version of this page keeps what was on it, a drawing half made too. */
  const hot = window.claude && window.claude.hot;
  if (hot && hot.snapshot) hot.snapshot(() => ({ way, who, day: body.dataset.day, making: $('maker').classList.contains('is-open') ? { mine, step, base: mine ? base : null, over } : null }));
  const start = (d) => {
    if (d && SAY[d.way]) { way = d.way; if (FACES[d.who]) who = d.who; body.dataset.day = d.day === 'dark' ? 'dark' : 'light'; }
    small(); show(); const m = d && d.making; if (m && (m.over || []).concat(m.base || []).length) { make(m.mine ? 'you' : 'shut'); step = m.step; if (m.mine) base = m.base || []; over = m.over || []; which(); paint(); told(); } else if (ask.get('open')) make(ask.get('open') === 'you' ? 'you' : 'shut');
  };
  if (hot && hot.ready) hot.ready(start); else start(null);
}
