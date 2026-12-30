/* THE EIGHT, each a play of a few seconds on one of Blooby's own screens (stage.js). `x.play(s)` sets the stage and gives back what happens. */
const often = async (s, once, gap) => { for (;;) { await once(); if (still) return; await s.nap(gap); } };

/* Him behind an edge. TO PEEK he comes up to his eyes, and no hands are seen: a round hand at each side of so little of him is a little car. TO SAY HELLO he comes
   right up, his smile with him, his two round hands on the edge (never fingers), and waves: his own wave, out of his Flip. */
function peeker(s, o) {
  const UP = 1.26, h = new Him(s, o); ['body', 'smile', 'eyes', 'shut'].forEach((n) => h.pic(n)); ['wave0', 'wave1', 'wave2'].forEach((n) => { h.pic(n).style.opacity = 0; }); h.pic('ballL', h.over); h.pic('ballR', h.over); const mid = h.edge * h.k, IN = { L: 34, R: -34 }; h.q = 0; h.hands = false;
  h.to = (q) => { h.q = q; h.up(q); };
  h.grip = (w, q) => { const i = h.pics['ball' + w], b = HIM['ball' + w]; i.style.transformOrigin = `50% ${mid - b[1] * h.k}px`; i.style.transform = `translateX(${(IN[w] * h.k).toFixed(2)}px) scale(${q.toFixed(3)})`; i.style.opacity = q > .05 ? 1 : 0; };
  h.arm = (n) => [0, 1, 2].forEach((i) => { h.pics['wave' + i].style.opacity = i === n ? 1 : 0; });
  h.gone = () => { h.to(0); h.arm(-1); h.grip('L', 0); h.grip('R', 0); h.hands = false; h.face('eyes'); h.look(0, 0); h.in = false; };
  h.peek = async () => { h.gone(); h.in = true; await s.move(600, (q) => h.to(spring(q))); };
  h.lean = async () => { h.hands = true; const from = h.q; await Promise.all([s.move(560, (q) => h.to(mix(from, UP, spring(q)))), (async () => { await s.nap(110); await s.move(130, (q) => h.grip('L', out(q))); await s.move(130, (q) => h.grip('R', out(q))); })()]); };
  h.wave = async (n) => { const lift = (i, y) => { h.pics['wave' + i].style.transform = `translateY(${(y * h.k).toFixed(1)}px)`; }; await s.move(90, (q) => h.grip('R', 1 - q)); lift(2, 90); h.arm(2); await s.move(130, (q) => lift(2, 90 * (1 - out(q)))); for (let i = 0; i < (n || 2); i++) for (const k of [1, 0, 0, 1, 2]) { h.arm(k); lift(k, 0); await s.nap(k === 0 || k === 2 ? 95 : 80); } await s.nap(120); await s.move(140, (q) => lift(2, 100 * into(q))); h.arm(-1); await s.move(130, (q) => h.grip('R', out(q))); };
  h.about = async () => { await s.nap(420); await h.glance(0, -8); await s.nap(560); await h.glance(-8, 8); await s.nap(520); await h.blink(); await s.nap(240); await h.glance(8, 0); await s.nap(700); await h.blink(); };
  h.duck = async (ms) => { h.in = false; h.arm(-1); const from = h.q, held = h.hands; if (held) h.grip('R', 1); await s.move(ms || 180, (q) => h.to(from * (1 - into(q)))); if (held) await s.move(110, (q) => { h.grip('L', 1 - q); h.grip('R', 1 - q); }); h.hands = false; };
  h.sit = (up) => { h.to(up ? UP : 1); if (up) { h.grip('L', 1); h.grip('R', 1); } }; h.gone(); return h;
}

const HELLO = { id: 'hello', screen: 'hello', play(s) {
  const y = s.H - 15, h = peeker(s, { x: 201, y, k: .62 }), foot = el('div', `left:0;top:${y}px;width:402px;height:15px;background:var(--bg);border-top:1.5px solid #8f7df0`, s.el); s.el.insertBefore(foot, h.over);
  return async () => { if (still) return h.sit(true); await s.nap(450); await h.peek(); await s.nap(260); await h.glance(0, -8); await s.nap(330); await h.glance(-8, 0); await s.nap(260); await h.lean(); await s.nap(120); await h.wave(3); await often(s, h.about, 900); };
} };

const IDEAS = [
  { id: 'posted', name: 'It’s posted', screen: 'post', what: 'Your drawing goes up, and he leaps out from behind it, arms in the air.', go: 'Touch it to see it again.', but: 'It takes a second and a half, and the drawing starts drawing itself as he drops back.',
    play(s) {
      const p = s.at.paper, behind = el('div', 'inset:0', s.el), j = new Leap(s, { x: 312, y: p.y, w: 128, under: behind }); s.front(p, 14);
      return () => often(s, async () => {
        j.show(2); j.up(0); if (still) { j.show(3); j.up(.8); return; } await s.nap(800); j.show(1); await s.move(130, (q) => j.up(.45 * q)); j.show(2); await s.move(150, (q) => j.up(mix(.45, .84, out(q)))); j.show(3);
        await s.move(460, (q) => j.up(.84 + .05 * Math.sin(Math.PI * q))); j.show(4); await s.move(250, (q) => j.up(mix(.84, 0, into(q)))); j.up(-.02);
      }, 3400);
    } },
  { id: 'empty', name: 'An empty place', screen: 'letters', what: 'No letters yet, nothing in Activity yet, a brand new Studio: he looks over the button and has a look around.', go: 'Go near him with a finger, and he ducks.', but: 'He takes the place of the small picture of him that’s there now, so the page is no taller.', own: true,
    play(s) {
      const a = s.at;      // (the words have moved up into the small picture's place, and he stands in the room that leaves)
      const h = peeker(s, { x: a.button.x + a.button.w / 2, y: a.button.y + .5, k: .42 }); s.el.insertBefore(h.clip, h.over); let away = 0;
      s.box.addEventListener('pointerdown', (e) => { const r = s.box.getBoundingClientRect(), k = r.width / 402, x = (e.clientX - r.left) / k, y = (e.clientY - r.top) / k; if (h.in && Math.abs(x - h.x) < 96 && y > h.y - 110 && y < h.y + 60) { s.play(async () => { await h.duck(120); await s.nap(1900); await life(); }); } });
      const life = () => often(s, async () => { await h.peek(); await s.nap(320); await h.glance(0, -8); await s.nap(420); await h.glance(-8, 8); await s.nap(380); h.look(0, 0); await h.blink(); await s.nap(200); await h.lean(); await s.nap(120); await h.wave(2); for (let i = 0; i < 3; i++) await h.about(); await h.duck(); }, 1600);
      return async () => { if (still) return h.sit(true); h.gone(); await s.nap(700); await life(); };
    } },
  { id: 'caught', name: 'The end of Home', screen: 'caught', what: 'You’ve seen everything from the people you follow. He’s sitting there at the end of it, swinging his feet.', go: 'He’s in no hurry.', own: true,
    play(s) {
      const h = new Him(s, { x: 201, y: s.at.words.y - 35, k: .36, whole: true, edge: 474 }); ['body', 'smile', 'eyes', 'shut', 'glad', 'sat', 'line', 'legL', 'legR'].forEach((n) => h.pic(n)); h.face('eyes');
      const swing = (n, a) => { const b = HIM[n], i = h.pics[n]; i.style.transformOrigin = `${((n === 'legL' ? 328 : 416) - b[0]) * h.k}px ${(454 - b[1]) * h.k}px`; i.style.transform = `rotate(${a.toFixed(2)}deg)`; }; let t = 0;
      const legs = async () => { for (;;) { const from = t; await s.move(1500, (q) => { const a = (from + q) * Math.PI * 2; swing('legL', 15 * Math.sin(a)); swing('legR', 15 * Math.sin(a + 2.5)); }); t = from + 1; if (still) return; } };
      return async () => { swing('legL', 9); swing('legR', -8); if (still) return; legs().catch(() => {}); for (;;) { await s.nap(1500); await h.blink(); await s.nap(900); await h.glance(0, -7); await s.nap(1100); await h.glance(-7, 6); await s.nap(900); h.look(0, 0); h.face('glad'); await s.nap(1500); h.face('eyes'); } };
    } },
  { id: 'blank', name: 'A blank canvas', screen: 'pad', what: 'He looks up over the bottom of the paper, waiting to see what you’ll draw. The moment your pen comes down, he’s gone.', go: 'Draw on it.', own: true, but: 'He’s only there while the paper is empty, like the words in the middle of it.',
    play(s, dark) {
      const p = s.at.paper, y = p.y + p.h, h = peeker(s, { x: 292, y, k: .5 }), foot = s.front({ x: 0, y, w: 402, h: s.H - y }); s.el.insertBefore(foot, h.over);
      const c = el('canvas', `left:${p.x}px;top:${p.y}px;width:${p.w}px;height:${p.h}px;touch-action:none;border-radius:24px`, s.el), g = c.getContext('2d'); c.width = p.w * DPR; c.height = p.h * DPR; g.scale(DPR, DPR); g.lineCap = g.lineJoin = 'round'; g.strokeStyle = '#7c5cff';
      const words = s.patch({ x: p.x + 40, y: s.at.hint.y - 6, w: p.w - 80, h: s.at.hint.h + 12 }, c, dark ? '#0d0f14' : '#f6f2ea'); words.style.opacity = 0; let id = null, last = null, wide = 5;
      const line = (x, y2) => { if (last) { g.lineWidth = wide; g.beginPath(); g.moveTo(last[0], last[1]); g.lineTo(x, y2); g.stroke(); } last = [x, y2]; }, clean = () => { g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, c.width, c.height); g.restore(); c.style.opacity = 1; words.style.opacity = 0; last = null; };
      const spot = (e) => { const r = c.getBoundingClientRect(), k = r.width / p.w; return [(e.clientX - r.left) / k, (e.clientY - r.top) / k]; };
      const startle = () => s.play(async () => { words.style.opacity = 1; if (h.in) await h.duck(110); else h.gone(); await s.nap(6e5); });
      c.addEventListener('pointerdown', (e) => { if (id !== null) return; e.preventDefault(); id = e.pointerId; try { c.setPointerCapture(id); } catch (x) {} if (!last && c.style.opacity !== '1') clean(); last = null; line(...spot(e)); if (words.style.opacity !== '1' || h.in) startle(); });
      c.addEventListener('pointermove', (e) => { if (e.pointerId === id) line(...spot(e)); }); const up = (e) => { if (e.pointerId !== id) return; id = null; s.play(async () => { h.gone(); await s.nap(2200); await s.move(500, (q) => { c.style.opacity = 1 - q; }); clean(); await s.nap(600); await wait(); }); }; c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up);
      const wait = async () => { await h.peek(); await s.nap(300); await s.move(240, (q) => h.look(-7 * both(q), -7 * both(q))); await s.nap(1300); await s.move(200, (q) => h.look(-7 * (1 - both(q)), -7 * (1 - both(q)))); await h.blink(); for (;;) { await h.about(); await s.nap(900); if (still) return; } };
      return async () => { clean(); if (still) return h.sit(); h.gone(); await s.nap(700); await wait(); };
    } },
  { id: 'drawback', name: 'The first draw-back', screen: 'activity', what: 'The first time somebody draws back on you, he holds theirs up for you to see.', go: 'Once, the very first time. Touch it to see it again.', but: 'After that a draw-back is a line in Activity, as it is now.',
    play(s, dark) {
      const f = s.at.card, k = .68, card = el('div', `left:${f.x}px;top:${f.y}px;width:${f.w}px;height:${f.h}px;border-radius:18px;overflow:hidden`, s.el), h = new Him(s, { x: f.w / 2, y: 0, k, whole: true, under: card, edge: 330 });
      h.rise.style.top = '0'; h.clip.style.cssText = `left:0;top:0;width:${f.w}px;height:${f.h}px;overflow:hidden`; const L = f.w / 2 - 372 * k, T = f.h - 18 - 147 - 330 * k; h.rise.style.left = L + 'px'; h.rise.style.top = T + 'px';
      h.pic('face'); const paper = el('div', `left:${228 * k}px;top:${330 * k}px;width:${288 * k}px;height:147px;border-radius:12px;overflow:hidden;background:#f6f2ea;box-shadow:0 0 0 3px #1f1b2e`, h.rise), i = el('img', `left:0;top:0;width:${288 * k}px`, paper); i.alt = ''; i.src = 'screens/back.webp'; h.pic('hold');
      return () => often(s, async () => { const put = (q) => { h.rise.style.transform = `translateY(${((1 - q) * 250).toFixed(1)}px) rotate(${(4 * (1 - q)).toFixed(2)}deg)`; }; put(0); if (still) return put(1); await s.nap(500); await s.move(760, (q) => put(spring(q))); for (let n = 0; n < 2; n++) { await s.nap(700); await s.move(520, (q) => { h.rise.style.transform = `translateY(${(-5 * Math.sin(Math.PI * 2 * q)).toFixed(2)}px) rotate(${(2.4 * Math.sin(Math.PI * 2 * q)).toFixed(2)}deg)`; }); } await s.nap(2200); await s.move(420, (q) => put(1 - into(q))); }, 700);
    } },
  { id: 'release', name: 'Out of the Studio', screen: 'post', what: 'You’ve worked on a piece for days, and you release it. He pulls the cloth off.', go: 'Touch it to see it again.', but: 'Only for a piece released from the Studio, never for a quick doodle.',
    play(s) {
      const p = s.at.paper, behind = el('div', 'inset:0', s.el), h = peeker(s, { x: 312, y: p.y + 1, k: .5, under: behind }); s.front(p, 14);
      const wrap = el('div', `left:${p.x - 6}px;top:${p.y - 7}px;width:${p.w + 12}px;height:${p.h + 40}px;overflow:hidden`, s.el), b = HIM.cloth, c = el('img', `left:0;top:0;width:${p.w + 12}px;height:${p.h + 26}px;transform-origin:0 0`, wrap); c.alt = ''; c.src = 'him/cloth.webp'; s.el.appendChild(h.over);
      const put = (q, lean) => { const w = Math.sin(Math.PI * clamp(q)); c.style.transform = `translateY(${(-q * (p.h + 40) + 24 * w).toFixed(1)}px) rotate(${(-8 * w).toFixed(2)}deg) skewX(${(lean || 0).toFixed(2)}deg)`; };
      return () => often(s, async () => { put(0); if (still) { h.sit(); put(.35); return; } h.gone(); await s.nap(900); await h.peek(); await s.nap(260); await h.lean(); await s.nap(200); await s.move(240, (q) => h.look(0, 9 * both(q))); await s.nap(520); await s.move(200, (q) => h.look(0, 9 * (1 - both(q)))); await s.nap(330); await h.blink(); await s.nap(260);
        const top = h.q; await s.move(150, (q) => { put(.035 * both(q)); h.to(top + .05 * both(q)); }); h.in = false; await s.move(560, (q) => { const e = into(q) * .45 + q * .55; put(.035 + e * 1.0, 2.2 * Math.sin(q * 7)); h.to((top + .05) * (1 - clamp(q * 2.6))); const g = 1 - clamp((q - .24) * 9); h.grip('L', g); h.grip('R', g); }); put(1.1); }, 3600);
    } },
  { id: 'wrapped', name: 'A wrapped drawing', screen: 'post', what: 'Somebody opens your wrapping paper, and he’s had a look first.', go: 'Touch the paper to open it.',
    play(s) {
      const p = s.at.paper, behind = el('div', 'inset:0', s.el), h = peeker(s, { x: 314, y: p.y + 1, k: .46, under: behind }); s.front(p, 14); const c = el('canvas', `left:${p.x}px;top:${p.y}px;width:${p.w}px;height:${p.h}px;border-radius:14px`, s.el), fine = Math.min(2, DPR), W = c.width = Math.round(p.w * fine), H = c.height = Math.round(p.h * fine), g = c.getContext('2d'), P = document.createElement('canvas'); P.width = W; P.height = H; s.el.appendChild(h.over);
      const im = new Image(); let ready = im.decode ? (im.src = 'screens/wrap.webp', im.decode().catch(() => {})) : 0; const tag = el('div', `left:${p.x + p.w - 86}px;top:${p.y + 12}px;width:74px;height:34px;border-radius:17px;background:#fff;color:#43309f;font:650 15px/34px system-ui,-apple-system,"Segoe UI",sans-serif;text-align:center;-webkit-text-size-adjust:100%`, s.el); tag.textContent = 'Open';
      return () => often(s, async () => { await ready; P.getContext('2d').drawImage(im, 0, 0, W, H); peelTo(g, P, W, H, 0); tag.style.opacity = 1; if (still) { peelTo(g, P, W, H, .3); h.sit(); tag.style.opacity = 0; return; } h.gone(); await s.nap(1100); await s.move(160, (q) => { tag.style.opacity = 1 - q; });
        const off_ = s.move(1700, (q) => peelTo(g, P, W, H, both(q))); await s.nap(420); await h.peek(); await off_; await s.move(200, (q) => h.look(0, 9 * both(q))); await s.nap(800); await s.move(180, (q) => h.look(0, 9 * (1 - both(q)))); await s.nap(260); await h.blink(); await s.nap(420); await h.duck(); }, 2400);
    } },
  { id: 'first', name: 'Your very first drawing', screen: 'first', what: 'The first drawing somebody ever posts gets the big jump, the one that opens the app.', go: 'Once, ever. Touch it to see it again.',
    play(s) {
      const y = s.at.bar.y, behind = el('div', 'inset:0', s.el), j = new Leap(s, { x: 201, y, w: 262, under: behind }); s.front({ x: 0, y, w: 402, h: s.H - y });
      return () => often(s, async () => { j.show(2); j.up(0); if (still) { j.show(3); j.up(.98); return; } await s.nap(900); j.show(1); await s.move(180, (q) => j.up(.42 * q)); j.show(2); await s.move(220, (q) => j.up(mix(.42, .98, out(q)))); j.show(3); await s.move(620, (q) => j.up(.98 + .04 * Math.sin(Math.PI * q))); j.show(4); await s.move(330, (q) => j.up(mix(.98, 0, into(q)))); j.up(-.02); }, 3600);
    } }
];

/* THE PAPER PEELING, Blooby's own (skribl/static/lib/wrapopen.js), its arithmetic unchanged: from the bottom right corner toward the top left. */
function peelTo(g, P, W, H, e) {
  const cut = (R, c, u, d, near) => { const o = []; for (let i = 0; i < R.length; i++) { const a = R[i], b = R[(i + 1) % R.length], sa = (a[0] - c[0]) * u[0] + (a[1] - c[1]) * u[1] - d, sb = (b[0] - c[0]) * u[0] + (b[1] - c[1]) * u[1] - d, ia = near ? sa < 0 : sa >= 0, ib = near ? sb < 0 : sb >= 0; if (ia) o.push(a); if (ia !== ib) { const k = sa / (sa - sb); o.push([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]); } } return o; };
  const trace = (R) => { g.beginPath(); R.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); }; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H); if (e >= 1) return; const L = Math.sqrt(W * W + H * H * .6724), u = [-W / L, -H * .82 / L], far = -W * u[0] - H * u[1], c = [W, H], d = e * far * 1.02, k = .78, R = [[0, 0], [W, 0], [W, H], [0, H]];
  if (d <= 0) { g.drawImage(P, 0, 0); return; } const keep = cut(R, c, u, d, false), gone = cut(R, c, u, d, true), f0 = [c[0] + u[0] * d, c[1] + u[1] * d]; let f1, sh;
  if (gone.length) { g.save(); trace(gone); g.clip(); f1 = [f0[0] - u[0] * H * .05, f0[1] - u[1] * H * .05]; sh = g.createLinearGradient(f0[0], f0[1], f1[0], f1[1]); sh.addColorStop(0, 'rgba(31,27,46,.22)'); sh.addColorStop(1, 'rgba(31,27,46,0)'); g.fillStyle = sh; g.fillRect(0, 0, W, H); g.restore(); }
  if (keep.length) { g.save(); trace(keep); g.clip(); g.drawImage(P, 0, 0); g.restore(); } if (!gone.length) return; const m = 1 + k, a = 1 - m * u[0] * u[0], b = -m * u[0] * u[1], z = 1 - m * u[1] * u[1], q = m * (d + c[0] * u[0] + c[1] * u[1]);
  g.save(); g.setTransform(a, b, b, z, q * u[0], q * u[1]); trace(gone); g.clip(); g.fillStyle = '#fffdf8'; g.fillRect(-W, -H, 3 * W, 3 * H); g.globalAlpha = .28; g.drawImage(P, 0, 0); g.globalAlpha = 1; g.setTransform(1, 0, 0, 1, 0, 0); f1 = [f0[0] + u[0] * d * k, f0[1] + u[1] * d * k]; sh = g.createLinearGradient(f0[0], f0[1], f1[0], f1[1]); sh.addColorStop(0, 'rgba(255,255,255,.7)'); sh.addColorStop(.2, 'rgba(255,255,255,0)'); sh.addColorStop(1, 'rgba(150,120,80,.3)'); g.fillStyle = sh; g.fillRect(0, 0, W, H); g.restore();
  g.save(); g.setTransform(a, b, b, z, q * u[0], q * u[1]); trace(gone); g.setTransform(1, 0, 0, 1, 0, 0); g.strokeStyle = 'rgba(31,27,46,.42)'; g.lineWidth = Math.max(1, W / 600); g.stroke(); g.restore();
}
