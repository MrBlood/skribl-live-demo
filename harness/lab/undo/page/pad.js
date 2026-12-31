/* The Pad with a cat on it, to undo, redo and draw on: three ways a line can be taken back (takeback.js), and as it is now. Nothing is kept. */
{
  const $ = (id) => document.getElementById(id), body = document.body, pad = $('pad'), wrap = $('wrap'), ink = $('ink'), still = matchMedia('(prefers-reduced-motion: reduce)');
  const SAY = {
    now: 'The line is there, and then it isn’t.',
    back: 'The line goes back the way it was drawn. Redo draws it again.',
    lift: 'The line comes up off the paper. Redo lays it down again.',
    mist: 'It goes as “Draw anything” goes, only quicker. Redo brings it back.',
  }, HOW = ' <b>Press Undo, or keep your finger on it.</b>';
  let way = 'back', strokes = [], groups = [], gone = [], line = null, tool = 'pen', W = 0, H = 0, D = 1;
  const dark = () => body.dataset.day === 'dark', paper = () => dark() ? '#0d0f14' : '#f6f2ea', night = { '#1f1b2e': '#ece8f8' }, tint = (c) => dark() && night[c] || c;

  /* ---- What is drawn: points and lines, as the Pad keeps them ---- */
  function piece(g, p, q) {
    g.globalCompositeOperation = p.erase ? 'destination-out' : 'source-over'; g.strokeStyle = g.fillStyle = p.erase ? '#000' : tint(p.color); g.lineCap = g.lineJoin = 'round';
    g.beginPath(); if (!q) { g.arc(p.x, p.y, p.size / 2, 0, 6.2832); g.fill(); } else { g.lineWidth = p.size; g.moveTo(q.x, q.y); g.lineTo(p.x, p.y); g.stroke(); }
    g.globalCompositeOperation = 'source-over';
  }
  function drawn() { const g = ink.getContext('2d'); g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, W, H); let at = 0; groups.forEach((n) => { for (let i = 0; i < n; i++) piece(g, strokes[at + i], i ? strokes[at + i - 1] : null); at += n; }); if (line) line.p.forEach((p, i) => piece(g, p, i ? line.p[i - 1] : null)); }
  const seen = document.createElement('canvas');
  const take = SkriblTakeBack({ canvas: ink, unit: () => D, way: () => way, art() { seen.width = ink.width; seen.height = ink.height; const g = seen.getContext('2d'); g.fillStyle = paper(); g.fillRect(0, 0, seen.width, seen.height); g.drawImage(ink, 0, 0); return seen; } });
  const shown = (pts) => pts.map((p) => ({ ...p, color: tint(p.color) }));

  /* ---- Undo and Redo: the drawing changes at once, and what moves is laid over it ---- */
  let last = 0;
  function step(d) {
    if (line || !(d < 0 ? groups : gone).length) return false;
    if (last !== d) take.settle(); last = d; take.hold();
    if (d < 0) { const n = groups.pop(), pts = strokes.splice(strokes.length - n, n); gone.push(pts); drawn(); take.went(shown(pts), [n]); }
    else { const pts = gone.pop(); strokes.push(...pts); groups.push(pts.length); drawn(); take.came(shown(pts), [pts.length]); }
    tug(d); dress(); return true;
  }
  function tug(d) {      // the arrow turns a little the way it goes, under the finger
    if (way === 'now' || still.matches) return; const s = $(d < 0 ? 'undo' : 'redo').firstElementChild; s.getAnimations().forEach((a) => a.cancel());
    s.animate([{ transform: 'rotate(0)' }, { transform: `rotate(${d * 26}deg)`, offset: .32, easing: 'cubic-bezier(.3,0,.3,1)' }, { transform: `rotate(${d * -5}deg)`, offset: .72 }, { transform: 'rotate(0)' }], { duration: 300, easing: 'cubic-bezier(.2,.7,.3,1)' });
  }
  /* A finger kept on it: it goes on, a line after a line, a little quicker as it goes. */
  [['undo', -1], ['redo', 1]].forEach(([id, d]) => {
    const b = $(id); let t = 0, ran = 0;
    const stop = () => { clearTimeout(t); t = 0; if (ran) setTimeout(() => { ran = 0; }, 80); };      // (the click a lift makes is not one more; one there never was, off the button, is not waited for)
    b.addEventListener('pointerdown', (e) => { if (e.button) return; stop(); ran = 0; const on = (ms) => { t = setTimeout(() => { if (!step(d)) return stop(); ran++; on(Math.max(85, 190 - ran * 12)); }, ms); }; on(420); });
    ['pointerup', 'pointercancel', 'pointerleave', 'blur'].forEach((k) => b.addEventListener(k, stop));
    b.addEventListener('contextmenu', (e) => e.preventDefault());
    b.addEventListener('click', () => { if (ran) { ran = 0; return; } step(d); });
  });

  /* ---- The pen, and the eraser ---- */
  const at = (e) => { const r = ink.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  const dot = (x, y) => ({ x, y, color: '#7c5cff', size: tool === 'eraser' ? 22 : 5, t: performance.now(), erase: tool === 'eraser' });
  ink.addEventListener('pointerdown', (e) => { if (line || e.button) return; e.preventDefault(); take.settle(); ink.setPointerCapture(e.pointerId); line = { id: e.pointerId, p: [dot(...at(e))] }; pad.classList.add('is-drawing'); piece(ink.getContext('2d'), line.p[0]); });
  ink.addEventListener('pointermove', (e) => { if (!line || e.pointerId !== line.id) return; const all = e.getCoalescedEvents ? e.getCoalescedEvents() : [], g = ink.getContext('2d'); (all.length ? all : [e]).forEach((q) => { const p = dot(...at(q)), z = line.p[line.p.length - 1]; if (Math.hypot(p.x - z.x, p.y - z.y) < 1) return; line.p.push(p); piece(g, p, z); }); });
  const up = (e) => { if (!line || e.pointerId !== line.id) return; strokes.push(...line.p); groups.push(line.p.length); line = null; gone = []; pad.classList.remove('is-drawing'); dress(); };
  ['pointerup', 'pointercancel', 'lostpointercapture'].forEach((k) => ink.addEventListener(k, up));
  wrap.addEventListener('touchmove', (e) => { if (e.cancelable) e.preventDefault(); }, { passive: false });
  const pick = (t) => { tool = t; [['pen', 'pen'], ['eraser', 'eraser']].forEach(([i, n]) => { $(i).classList.toggle('is-on', t === n); $(i).setAttribute('aria-pressed', t === n); }); };
  $('pen').onclick = () => pick('pen'); $('eraser').onclick = () => pick('eraser');
  addEventListener('keydown', (e) => { if (!(e.ctrlKey || e.metaKey)) return; const k = e.key.toLowerCase(); if (k === 'z' || k === 'y') { e.preventDefault(); step(k === 'y' || e.shiftKey ? 1 : -1); } });

  /* ---- What stands round it ---- */
  function dress() {
    $('undo').disabled = !groups.length; $('redo').disabled = !gone.length; $('say').innerHTML = SAY[way] + HOW;
    document.querySelectorAll('[data-way]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.way === way)); $('day').textContent = dark() ? 'By day' : 'In the dark';
  }
  function cat() {
    take.settle(); strokes = []; groups = []; gone = []; line = null; const k = Math.min(W * .93 / CAT.box[0], H * .93 / CAT.box[1]), x = (W - CAT.box[0] * k) / 2, y = (H - CAT.box[1] * k) * .55;
    CAT.lines.forEach(([color, v], n) => { for (let i = 0; i < v.length; i += 3) strokes.push({ x: x + v[i] * k, y: y + v[i + 1] * k, size: v[i + 2] * k, color, t: n * 1000 + i * 5 }); groups.push(v.length / 3); });
    drawn(); dress();
  }
  let own = false;
  function size() { const r = wrap.getBoundingClientRect(); if (r.width === W && r.height === H) return; W = r.width; H = r.height; D = Math.min(3, devicePixelRatio || 1); ink.width = Math.round(W * D); ink.height = Math.round(H * D); ink.style.width = W + 'px'; ink.style.height = H + 'px'; if (strokes.length && own) drawn(); else cat(); }
  ink.addEventListener('pointerdown', () => { own = true; });
  $('ways').addEventListener('click', (e) => { const b = e.target.closest('[data-way]'); if (!b) return; take.settle(); way = b.dataset.way; while (gone.length) { const p = gone.pop(); strokes.push(...p); groups.push(p.length); } drawn(); dress(); });
  $('day').onclick = () => { take.settle(); body.dataset.day = dark() ? 'light' : 'dark'; drawn(); dress(); };
  $('over').onclick = () => { own = false; cat(); };
  const theme = document.documentElement.dataset.theme; body.dataset.day = theme === 'dark' || theme !== 'light' && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  const watch = new ResizeObserver(size); watch.observe(wrap); size(); dress();
}
