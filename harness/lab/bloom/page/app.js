/* The pen's drawer, at its real size, to press: the rainbow as it is now, a flower of inks, the shades of the colour you are on, and Blossom as it comes. Nothing is kept. */
{
  const $ = (id) => document.getElementById(id), body = document.body, pad = $('pad'), drawer = $('drawer'), row = $('row'), ink = $('ink'), wrap = $('wrap');
  const phone = matchMedia('(pointer: coarse)').matches;
  const SAY = {
    now: `The rainbow opens your ${phone ? 'phone' : 'browser'}’s own color sheet. <b>Press the rainbow.</b>`,
    flower: `Around is the color, out is stronger, and the stroke goes from light to dark. <b>More</b> is your ${phone ? 'phone' : 'browser'}’s own sheet, as it is now. <b>Press the rainbow.</b>`,
    shades: 'Any color fans into its own shades, light to dark. <b>Press the color you’re on once more.</b>',
    blossom: 'The real Blossom, as it comes: eighteen colors, each from light to dark. <b>Press the last dot.</b>',
  };
  const INKS = [['#7c5cff', 'Purple'], ['#ffffff', 'Paper white'], ['#ff48b0', 'Fluoro pink'], ['#ff6c2f', 'Hot orange'], ['#ffe800', 'Acid yellow'], ['#00a95c', 'Ink green'], ['#0078bf', 'Ink blue'], ['#141414', 'Toner black']];
  let color = '#7c5cff', own = false, way = 'flower', lines = [], line = null, W = 0, H = 0, D = 1, up = null, bcp = null, shape = 'circle';
  const dark = () => body.dataset.day === 'dark', css = (k) => getComputedStyle(body).getPropertyValue(k).trim();

  /* ---- The row, and the colour in hand ---- */
  INKS.forEach(([c, n]) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'dot'; b.dataset.c = c; b.style.background = c; b.setAttribute('aria-label', n); b.addEventListener('click', () => { if (way === 'shades' && !own && color === c) return fan(b); if (up) return up.shut(); pick(c, false); }); row.append(b); });
  const last = document.createElement('span'); last.className = 'last'; last.innerHTML = '<button type="button" class="rain" id="rain" aria-label="Any color"></button><span id="bcp" hidden></span>'; row.append(last);
  const rain = $('rain'), sys = document.createElement('input'); sys.type = 'color'; sys.setAttribute('aria-label', 'Any color'); rain.append(sys);
  sys.addEventListener('input', () => pick(sys.value, true));
  rain.addEventListener('click', (e) => { if (way === 'flower') { e.preventDefault(); flower(); } else if (way === 'shades' && own) { e.preventDefault(); fan(rain); } });
  function pick(c, mine) { color = c; own = mine; dress(); }
  function dress() {
    row.querySelectorAll('.dot').forEach((b) => { const on = !own && b.dataset.c === color; b.classList.toggle('is-on', on); b.setAttribute('aria-pressed', on); });
    rain.classList.toggle('is-on', own); if (own) { rain.classList.add('has'); rain.style.setProperty('--c', color); sys.value = color; }
    sys.hidden = !(way === 'now' || (way === 'shades' && !own)); pen(); art();
    document.querySelectorAll('.now-ink').forEach((e) => { e.style.stroke = color; if (e.getAttribute('d')[0] === 'M' && /z$/.test(e.getAttribute('d'))) e.style.fill = color; });
  }

  /* ---- The flower, in the drawer's place ---- */
  function flower() {
    if (up) return up.shut();
    const dr = drawer.getBoundingClientRect(), rr = rain.getBoundingClientRect(), box = document.createElement('div'), cv = document.createElement('canvas'), z = Math.min(3, devicePixelRatio || 1), w = dr.width, h = dr.height - 40, R = Math.min(118, (h - 10) / 2, w * .31), top = 34;
    box.className = 'bloom'; cv.width = w * z; cv.height = h * z; cv.style.cssText = `width:${w}px;height:${h}px`; box.append(cv);
    box.insertAdjacentHTML('beforeend', `<label class="more"><i class="rain" aria-hidden="true"></i><span>More</span><input type="color" aria-label="More: your ${phone ? 'phone' : 'browser'}’s own colors"></label><button type="button" class="done">Done</button>`); const more = box.querySelector('.more input'), dot = box.querySelector('.more .rain'), done = box.querySelector('.done');
    const say = (c) => { more.value = c; if (c !== color || own) { dot.classList.add('has'); dot.style.setProperty('--c', c); } }; drawer.append(box); drawer.classList.add('is-open');
    let to = color; const f = Flower(cv, { w, h, x: 24 + R, y: h / 2, R, dark: dark(), ground: css('--drawer'), petals: PETALS, arc: { r: R + 32, a: -Math.asin((R - 5) / (R + 32)), z: Math.asin((R - 7) / (R + 32)) }, from: [rr.left + rr.width / 2 - dr.left, rr.top + rr.height / 2 - dr.top - top], fromR: 12, hex: color, on: (c) => { to = c; say(c); pick(c, true); }, gone: () => { box.remove(); up = null; } });
    say(color); f.open(); setTimeout(() => box.classList.add('is-up'), 240);
    const shut = () => { if (!up || up.going) return; up.going = true; box.classList.remove('is-up'); f.shut(); setTimeout(() => drawer.classList.remove('is-open'), 150); };
    cv.addEventListener('pointerdown', (e) => { try { cv.setPointerCapture(e.pointerId); } catch (x) {} if (f.down(e) === 'heart') shut(); }); cv.addEventListener('pointermove', (e) => f.move(e)); ['pointerup', 'pointercancel'].forEach((k) => cv.addEventListener(k, () => f.lift())); cv.addEventListener('pointerleave', () => f.away()); done.addEventListener('click', shut); more.addEventListener('input', () => { f.set(more.value); say(more.value); pick(more.value, true); });
    up = { shut, f, night: () => f.dark(dark(), css('--drawer')) };
  }
  /* ---- The shades of the one you are on ---- */
  function fan(dot) {
    if (up) return up.shut();
    const dr = drawer.getBoundingClientRect(), r = dot.getBoundingClientRect(), w = dr.width, R = 122, cx = r.left + r.width / 2 - dr.left, cy = r.top + r.height / 2 - dr.top, x = Math.max(R + 12, Math.min(w - R - 12, cx)), h = R + 26, cv = document.createElement('canvas'), z = Math.min(3, devicePixelRatio || 1);
    cv.className = 'fan'; cv.width = w * z; cv.height = h * z; cv.style.cssText = `top:${cy - 14}px;width:${w}px;height:${h}px`; drawer.append(cv); drawer.classList.add('is-fan');
    let down = false; const f = Fan(cv, { w, h, x, y: 14, R, from: cx, petals: PETALS, ground: css('--drawer'), dark: dark(), hex: color, on: (c) => pick(c, true), gone: () => { cv.remove(); up = null; } });
    const shut = () => { if (!up || up.going) return; up.going = true; f.shut(); setTimeout(() => drawer.classList.remove('is-fan'), 90); };
    cv.addEventListener('pointerdown', (e) => { try { cv.setPointerCapture(e.pointerId); } catch (q) {} down = f.over(e); if (!down) shut(); }); cv.addEventListener('pointermove', (e) => { if (down) f.over(e); }); ['pointerup', 'pointercancel'].forEach((k) => cv.addEventListener(k, () => { if (!down) return; down = false; shut(); }));
    f.open(); up = { shut, f, night: shut };
  }
  /* ---- Blossom, as it comes ---- */
  function blossom(on) {
    if (bcp) { bcp.destroy(); bcp = null; } $('bcp').hidden = !on; $('bcp').textContent = ''; drawer.classList.toggle('is-bcp', on); $('shapes').hidden = !on; if (!on) return;
    bcp = new BlossomColorPicker.BlossomColorPicker($('bcp'), { coreSize: 24, petalShape: shape, onChange: (c) => pick(c.hex.slice(0, 7).toLowerCase(), true) });
    document.querySelectorAll('[data-shape]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.shape === shape));
  }
  document.querySelectorAll('[data-shape]').forEach((b) => { b.onclick = () => { shape = b.dataset.shape; blossom(true); bcp.expand(); }; });

  /* ---- The pen in the bar wears the colour, and so do the four tiles ---- */
  const nibs = {}; ['D', 'N'].forEach((k) => { const im = $('pen' + k); const get = () => { const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = im.naturalWidth; c.height = im.naturalHeight; g.drawImage(im, 0, 0); nibs[k] = g.getImageData(0, 0, c.width, c.height); pen(); }; im.complete && im.naturalWidth ? get() : (im.onload = get); });
  function rgb(h) { return [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)); }
  function pen() { const n = nibs[dark() ? 'N' : 'D']; if (!n) return; const cv = $('pen'), g = cv.getContext('2d'), c = document.createElement('canvas'), q = c.getContext('2d'), d = new ImageData(new Uint8ClampedArray(n.data), n.width, n.height), t = rgb(color); c.width = n.width; c.height = n.height;
    for (let i = 0; i < d.data.length; i += 4) { const w = Math.max(0, Math.min(1, (d.data[i + 2] - d.data[i] - 14) / 112)); if (w) for (let k = 0; k < 3; k++) d.data[i + k] = d.data[i + k] * (1 - w) + t[k] * w; }
    q.putImageData(d, 0, 0); cv.width = 180; cv.height = 132; g.imageSmoothingQuality = 'high'; g.drawImage(c, 15, 12, 150, 108); }
  function art() { document.querySelectorAll('.tile canvas').forEach((cv) => { const w = 80, h = 38, z = 3, g = cv.getContext('2d'), k = cv.dataset.art; cv.width = w * z; cv.height = h * z; g.scale(z, z); g.strokeStyle = g.fillStyle = color; g.lineCap = g.lineJoin = 'round'; const pt = (u) => [12 + u * 56, 19 - Math.sin((u * 1.06 - .56) * 6.3) * 6 * (u < .5 ? 1 : 1)];
      if (k === 'brush') for (let i = 0; i < 40; i++) { g.beginPath(); g.moveTo(...pt(i / 40)); g.lineTo(...pt((i + 1) / 40)); g.lineWidth = 1.6 + 2.4 * Math.sin((i + .5) / 40 * Math.PI); g.stroke(); }
      else if (k === 'size') { [[20, 1.6, .3], [40, 4, 1], [61, 9, .32]].forEach(([x, r, a]) => { g.globalAlpha = a; g.beginPath(); g.arc(x, 19, r, 0, 7); g.fill(); }); }
      else if (k === 'feel') { g.lineWidth = 2.1; g.beginPath(); for (let i = 0; i <= 44; i++) { const [x, y] = pt(i / 44); g[i ? 'lineTo' : 'moveTo'](x, y + (i % 2 ? 3.1 : -3.1) * (.55 + .45 * Math.sin(i * 2.3))); } g.stroke(); }
      else { g.strokeStyle = css('--word-2'); g.lineWidth = 1.5; g.setLineDash([2.6, 2.6]); g.beginPath(); g.arc(40, 19, 9.6, 0, 7); g.stroke(); } }); }

  /* ---- The paper ---- */
  const at = (e) => { const r = ink.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  function seg(p, q, c) { const g = ink.getContext('2d'); g.setTransform(D, 0, 0, D, 0, 0); g.strokeStyle = g.fillStyle = c; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath(); if (!q) { g.arc(p[0], p[1], 3, 0, 7); g.fill(); } else { g.moveTo(...q); g.lineTo(...p); g.stroke(); } }
  function drawn() { ink.getContext('2d').clearRect(0, 0, ink.width, ink.height); lines.forEach((l) => l.p.forEach((p, i) => seg(p, i ? l.p[i - 1] : null, l.c))); pad.classList.toggle('has-ink', lines.length > 0); }
  ink.addEventListener('pointerdown', (e) => { if (line || e.button) return; e.preventDefault(); if (up) up.shut(); if (bcp) bcp.collapse(); try { ink.setPointerCapture(e.pointerId); } catch (x) {} line = { id: e.pointerId, c: color, p: [at(e)] }; seg(line.p[0], null, color); pad.classList.add('has-ink'); });
  ink.addEventListener('pointermove', (e) => { if (!line || e.pointerId !== line.id) return; const all = e.getCoalescedEvents ? e.getCoalescedEvents() : []; (all.length ? all : [e]).forEach((q) => { const p = at(q), z = line.p[line.p.length - 1]; if (Math.hypot(p[0] - z[0], p[1] - z[1]) < 1) return; line.p.push(p); seg(p, z, line.c); }); });
  ['pointerup', 'pointercancel'].forEach((k) => ink.addEventListener(k, (e) => { if (!line || e.pointerId !== line.id) return; lines.push(line); line = null; }));
  wrap.addEventListener('touchmove', (e) => { if (e.cancelable) e.preventDefault(); }, { passive: false }); drawer.addEventListener('touchmove', (e) => { if (up && e.cancelable) e.preventDefault(); }, { passive: false });
  $('clean').onclick = () => { lines = []; drawn(); };
  const size = () => { const r = wrap.getBoundingClientRect(), d = Math.min(3, devicePixelRatio || 1); if (r.width === W && r.height === H && d === D) return; W = r.width; H = r.height; D = d; ink.width = Math.round(W * D); ink.height = Math.round(H * D); drawn(); }; new ResizeObserver(size).observe(wrap);

  /* ---- Which way, and the light ---- */
  function go(w) { if (up) up.shut(); way = w; document.querySelectorAll('[data-way]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.way === w)); $('say').innerHTML = SAY[w]; blossom(w === 'blossom'); dress(); }
  document.querySelectorAll('[data-way]').forEach((b) => { b.onclick = () => go(b.dataset.way); });
  function light(d) { body.dataset.day = d; $('day').textContent = d === 'dark' ? 'By day' : 'In the dark'; dress(); if (up) up.night(); }
  $('day').onclick = () => light(dark() ? 'light' : 'dark');
  const q = new URLSearchParams(location.search); if (q.get('text')) body.style.webkitTextSizeAdjust = q.get('text') + '%'; go(SAY[q.get('way')] ? q.get('way') : 'flower'); light(q.get('day') || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')); if (q.get('open')) setTimeout(() => (way === 'shades' ? row.querySelector('.is-on').click() : way === 'blossom' ? bcp.expand() : rain.click()), 400);
  window.PAGE = { get up() { return up; }, get color() { return color; }, get bcp() { return bcp; } };
}
