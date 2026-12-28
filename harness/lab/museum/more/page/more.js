/* EIGHT MORE WAYS TO SHOW A DRAWING AND ITS WORDS (Dec 28), and the tabs there are now. Each is one picture for every moment between the two:
   set(p, s), s from 0, the drawing, to 1, the words. `up`: how far the paper stands above where it stands now; `more`: how much lower what is under it stands. */

const mix = (a, b, s) => a + (b - a) * s, clamp = (v) => Math.max(0, Math.min(1, v)), part = (s, a, b) => clamp((s - a) / (b - a));
const smooth = (x) => x * x * (3 - 2 * x), inout = (x) => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const glide = (x) => (1 - (1 + 7.5 * x) * Math.exp(-7.5 * x)) / (1 - 8.5 * Math.exp(-7.5));
const DPR = Math.min(3, devicePixelRatio || 1), $1 = (e, q) => e.querySelector(q);
const SIDES = [DRAWN, WRITTEN], END = SIDES.map(endOf);
const BY_LINE = LINES.map((l) => WRITTEN.filter(([, p]) => p[3] >= l.from - 1 && p[3] <= l.to + 1));

/* Ink at another size, place or colour. */
function inkAt(c, strokes, at, m) {
  c.save(); c.translate(m.x, m.y); c.scale(m.k, m.k); c.lineCap = c.lineJoin = 'round'; let tip = null; const f = m.fat || 1;
  for (const [col, p] of strokes) {
    if (p[3] > at) break;
    c.strokeStyle = c.fillStyle = m.col || col; c.beginPath(); c.arc(p[0], p[1], p[2] * f / 2, 0, 7); c.fill(); tip = [p[0], p[1]];
    for (let i = 4; i < p.length && p[i + 3] <= at; i += 4) { c.lineWidth = (p[i + 2] + p[i - 2]) / 2 * f; c.beginPath(); c.moveTo(p[i - 4], p[i - 3]); c.lineTo(p[i], p[i + 1]); c.stroke(); tip = [p[i], p[i + 1]]; }
  }
  c.restore(); return tip;
}
const cv = (p, cls, w, h) => `<canvas class="${cls}" data-r="${p.dpr}" width="${Math.round(w * p.dpr)}" height="${Math.round(h * p.dpr)}"></canvas>`;
const fresh = (e) => { const c = e.getContext('2d'); const r = +e.dataset.r; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, e.width, e.height); c.setTransform(r, 0, 0, r, 0, 0); return c; };
const name = (p, i) => `<button type="button" class="name ${i ? 'r' : 'l'}" data-side="${i}">${i ? 'Bloob' : p.names[0]}</button>`;
/* Only the other side is named: it is the one thing to press. */
function oneName(p, s, a, b) { const n = p.stage.querySelectorAll('.name'), x = [part(s, b == null ? .8 : b, 1), 1 - part(s, 0, a == null ? .2 : a)]; n.forEach((e, i) => { e.style.opacity = x[i]; e.style.pointerEvents = x[i] > .5 ? '' : 'none'; e.tabIndex = x[i] > .5 ? 0 : -1; }); }

/* The light: the drawing goes faint, in lilac, and there is light behind the paper. */
const FAINT = { '#1f1b2e': '#dcd4f7', '#7c5cff': '#e4dcff', '#ff6f91': '#ffdde5' }, GHOST = DRAWN.map(([c, p]) => [FAINT[c] || '#dcd4f7', p]);
const lit = (p) => `<i class="lt-back"></i><canvas class="ghost" width="${p.cw}" height="${p.ch}"></canvas><canvas class="c0" width="${p.cw}" height="${p.ch}"></canvas><canvas class="c1" width="${p.cw}" height="${p.ch}"></canvas>`;
function litMade(p) { paintSide($1(p.stage, '.ghost'), GHOST, Infinity, null, 0); }      // (all of it, however far it has been drawn)
function litSet(p, s) { $1(p.stage, '.c0').style.opacity = 1 - clamp(s * 1.6); $1(p.stage, '.ghost').style.opacity = clamp(s * 2); $1(p.stage, '.c1').style.opacity = clamp(s * 2 - 1); $1(p.stage, '.lt-back').style.opacity = s; }

const WAYS = {
  /* ---- 1. A small card at the drawing's corner, as a museum sets words beside a painting ---- */
  label: { up: 22, more: 38, ms: 760, ease: smooth,
    html: (p) => `<div class="paper lt">${lit(p)}</div><button type="button" class="card" data-side="1"><span class="a"><b>Bloob</b><span>Turn left where the moss begins…</span></span><span class="b"><b>${p.names[0]}</b><span>${p.names[0] === 'Pad' ? 'Your drawing' : 'The drawing, made in 20 sec'}</span></span></button>`,
    made(p) { litMade(p); if (p.desk) { const c = $1(p.stage, '.card'); c.classList.add('big'); c.style.left = 1076 - p.left + 'px'; c.style.top = 232 - p.top + 'px'; } },      // (on a computer it hangs beside the drawing)
    set(p, s) { litSet(p, s); const c = $1(p.stage, '.card'); c.dataset.side = s > .5 ? 0 : 1; $1(c, '.a').style.opacity = 1 - part(s, .2, .55); $1(c, '.b').style.opacity = part(s, .45, .8); } },

  /* ---- 2. A leaf of tissue, as fine old books lay over a picture, with its words on it ---- */
  leaf: { up: 0, more: 0, ms: 900, ease: (x) => x < .5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2.4) / 2,
    html: (p) => `<div class="paper"><canvas class="c0" width="${p.cw}" height="${p.ch}"></canvas></div>${cv(p, 'over', p.w + 88, p.h + 64)}<div class="paper clear"><canvas class="c1" width="${p.cw}" height="${p.ch}"></canvas></div>${name(p, 0)}${name(p, 1)}`,
    made(p) {
      const o = $1(p.stage, '.over'); o.style.cssText = `left:-44px;top:-44px;width:${p.w + 88}px;height:${p.h + 64}px`;
      const t = document.createElement('canvas'); t.width = p.cw; t.height = p.ch; const SEEN = { '#1f1b2e': '#d3caf3', '#7c5cff': '#ddd2ff', '#ff6f91': '#ffd7e1' }; paintSide(t, DRAWN.map(([c, q]) => [SEEN[c] || '#d3caf3', q]), Infinity, '#fdfcff', 0);      // (the drawing whole, seen through it)
      p.seen = t;
    },
    set(p, s) {
      const c = fresh($1(p.stage, '.over')), w = p.w, h = p.h, x0 = 4, edge = p.dark ? 'rgba(206,194,255,.7)' : '#c9bbef'; c.translate(44, 44); c.lineJoin = 'round'; c.lineWidth = .75; c.strokeStyle = edge;
      if (s < .14) {      // folded back, behind the paper: what stands up over its edge
        const t = 1 - s / .14, up = 25 * t, i = 13; c.save(); c.beginPath(); c.rect(-44, -44, w + 88, h + 60); c.roundRect(0, 0, w, h, p.r); c.clip('evenodd');
        c.beginPath(); c.moveTo(x0, 16); c.lineTo(x0 + i, -up); c.lineTo(w - x0 - i, -up); c.lineTo(w - x0, 16); c.closePath(); c.fillStyle = p.dark ? '#262046' : '#fffeff'; c.fill(); c.stroke(); c.restore();
      } else {      // it comes over, and down
        const t = part(s, .14, 1), f = (1 - t) * Math.PI / 2, z = 1 / (1 - .17 * Math.sin(f)), y = (h - x0) * Math.cos(f) * z, half = (w / 2 - x0) * z, land = part(t, .82, 1), r = Math.max(0, p.r - 4) * land, y0 = x0 * land;
        c.beginPath(); c.moveTo(x0, y0 + r); c.quadraticCurveTo(x0, y0, x0 + r, y0); c.lineTo(w - x0 - r, y0); c.quadraticCurveTo(w - x0, y0, w - x0, y0 + r); c.lineTo(w / 2 + half, y - r); c.quadraticCurveTo(w / 2 + half, y, w / 2 + half - r, y); c.lineTo(w / 2 - half + r, y); c.quadraticCurveTo(w / 2 - half, y, w / 2 - half, y - r); c.closePath();
        c.save(); c.clip(); c.fillStyle = '#fdfcff'; c.fillRect(-44, -2, w + 88, h + 22); c.drawImage(p.seen, 0, 0, w, h); c.fillStyle = `rgba(150,122,255,${(.2 * Math.sin(f)).toFixed(3)})`; c.fillRect(-44, -2, w + 88, h + 22); c.restore(); c.stroke();
      }
      $1(p.stage, '.c0').style.opacity = 1 - .84 * part(s, .8, 1); $1(p.stage, '.c1').style.opacity = part(s, .88, 1); oneName(p, s, .08, .84);
    } },

  /* ---- 3. A museum's violet lamp, which shows what is written underneath ---- */
  violet: { up: 0, more: 0, ms: 860, ease: inout,
    html: (p) => `<div class="paper"><canvas class="c0" width="${p.cw}" height="${p.ch}"></canvas><div class="vl"><canvas class="v0" width="${p.cw}" height="${p.ch}"></canvas><canvas class="c1" width="${p.cw}" height="${p.ch}"></canvas></div><i class="vl-rim"></i></div>${name(p, 0)}<button type="button" class="name r vl-go" data-side="1"><i class="vl-dot"></i>Bloob</button>`,
    made(p) {
      const c = $1(p.stage, '.v0').getContext('2d'), k = p.cw / 816, g = c.createRadialGradient(p.cw * .5, p.ch * .42, 0, p.cw * .5, p.ch * .42, p.cw * .68);
      g.addColorStop(0, '#4129a6'); g.addColorStop(.55, '#2d1b7c'); g.addColorStop(1, '#1d1157'); c.fillStyle = g; c.fillRect(0, 0, p.cw, p.ch);
      const DIM = { '#1f1b2e': '#6a55c8', '#7c5cff': '#5a44bb', '#ff6f91': '#9a4fb4' }; inkAt(c, DRAWN.map(([a, b]) => [DIM[a] || '#6a55c8', b]), Infinity, { x: 0, y: 0, k });
      p.inks = [DRAWN, WRITTEN.map(([, b]) => ['#f7f3ff', b])];
      // The light can be taken from its place and moved over the drawing.
      const go = $1(p.stage, '.vl-go'); let id = null, x0 = 0, y0 = 0, far = 0;
      const at = (e) => { const r = p.stage.getBoundingClientRect(), z = p.w / r.width; return [(e.clientX - r.left) * z, (e.clientY - r.top) * z]; };
      go.addEventListener('pointerdown', (e) => { if (p.moving || p.side) return; id = e.pointerId; [x0, y0] = at(e); far = 0; try { go.setPointerCapture(id); } catch (x) {} });
      go.addEventListener('pointermove', (e) => {
        if (e.pointerId !== id) return; const [x, y] = at(e); far = Math.max(far, Math.hypot(x - x0, y - y0)); if (far < 9) return;
        if (!p.beam) { p.kept = p.at[1]; p.at[1] = END[1]; p.paint(); } p.beam = [x, y - (e.pointerType === 'mouse' ? 0 : 44), Math.min(58 * p.w / 370, 30 + far)]; WAYS.violet.light(p, ...p.beam);
      });
      const up = (e) => {
        if (e.pointerId !== id) return; id = null; if (!p.beam) return; const [x, y, r] = p.beam; p.beam = null; p.held = true; setTimeout(() => { p.held = false; }, 0);
        const h = p.home(), t0 = performance.now(); p.moving = true;
        const back = (now) => { const q = p.still ? 1 : clamp((now - t0) / 320), v = smooth(q); WAYS.violet.light(p, mix(x, h[0], v), mix(y, h[1], v), mix(r, 0, v)); if (q < 1) requestAnimationFrame(back); else { p.moving = false; p.at[1] = p.kept; p.painted[1] = -1; p.paint(); } }; requestAnimationFrame(back);
      };
      go.addEventListener('pointerup', up); go.addEventListener('pointercancel', up);
      p.home = () => { const d = $1(p.stage, '.vl-dot'), a = d.getBoundingClientRect(), b = p.stage.getBoundingClientRect(), z = p.w / b.width; return [(a.left + a.width / 2 - b.left) * z, (a.top + a.height / 2 - b.top) * z]; };
    },
    light(p, x, y, r) {
      const v = $1(p.stage, '.vl'), rim = $1(p.stage, '.vl-rim'); v.style.visibility = r > .5 ? 'visible' : 'hidden'; v.style.clipPath = v.style.webkitClipPath = `circle(${r.toFixed(1)}px at ${x.toFixed(1)}px ${y.toFixed(1)}px)`;
      rim.style.cssText = r > .5 ? `display:block;left:${(x - r).toFixed(1)}px;top:${(y - r).toFixed(1)}px;width:${(2 * r).toFixed(1)}px;height:${(2 * r).toFixed(1)}px` : 'display:none';
    },
    set(p, s) { const [x, y] = p.home(), far = Math.hypot(Math.max(x, p.w - x), p.h - y) + 4; WAYS.violet.light(p, x, y, far * s); oneName(p, s); } },

  /* ---- 4. A line under the picture, as at the opera: its words go by as it is drawn ---- */
  opera: { up: 22, more: (w) => Math.round(w * .124) - 22 + 1, ms: 760, ease: smooth, plays: true,
    html: (p) => { p.m = Math.round(p.w * .124); return `<div class="paper lt op" style="height:${p.h + p.m}px">${lit(p)}<i class="op-line"></i>${cv(p, 'foot', p.w, p.m)}<span class="op-back">${p.names[0]}</span></div>${cv(p, 'fly', p.w, p.m)}<button type="button" class="op-press" data-side="1" aria-label="Bloob, all its words"></button>`; },
    made(p) {
      litMade(p); p.k = p.w / 816; p.stage.style.setProperty('--m', p.m + 'px'); $1(p.stage, '.foot').style.cssText = $1(p.stage, '.fly').style.cssText = `top:${p.h}px;width:${p.w}px;height:${p.m}px`;
      $1(p.stage, '.op-press').style.cssText = `top:${p.h - 3}px;height:${Math.max(44, p.m + 6)}px`; p.line = -1;
      p.spot = (i) => ({ x: (p.w - LINES[i].wide * p.k) / 2 - LINES[i].x * p.k, y: p.m / 2 + 9 * p.k - (LINES[i].y - 4) * p.k, k: p.k });      // (where a line stands in the foot: its middle)
      p.say(0, Infinity, 1);
    },
    say(p) { p.say = (i, at, a) => { const key = i + '|' + Math.min(at, LINES[i].to).toFixed(0) + '|' + a.toFixed(2); if (p.said === key) return; p.said = key; p.line = i; const c = fresh($1(p.stage, '.foot')); c.globalAlpha = a; inkAt(c, BY_LINE[i], at, p.spot(i)); }; },
    tick(p) {      // its words go by in the time the drawing takes
      if (p.side || p.moving) return; const each = END[0] / LINES.length, t = p.at[0]; if (t <= 0) return p.say(0, 0, 1); if (t < END[0]) p.played = true; else if (!p.played) return p.say(0, Infinity, 1);
      const i = Math.min(LINES.length - 1, Math.floor(t / each)), at = t - i * each, last = i === LINES.length - 1;
      p.say(i, LINES[i].from + at * 1.1, last || t >= END[0] ? 1 : 1 - part(at, each - 260, each - 30));
    },
    leave(p) { const i = Math.max(0, p.line); if (!p.typed) p.at[1] = LINES[i].to; p.painted[1] = -1; p.paint(); const c = fresh($1(p.stage, '.fly')); inkAt(c, BY_LINE[i], Infinity, p.spot(i)); p.from = i; },
    set(p, s) {
      litSet(p, s); const i = p.from || 0, f = $1(p.stage, '.fly'), m = p.spot(i), going = s > 0 && s < 1; f.style.visibility = going ? '' : 'hidden'; $1(p.stage, '.foot').style.visibility = s > 0 ? 'hidden' : '';
      $1(p.stage, '.c1').style.opacity = s < 1 ? 0 : 1;      // (the line itself goes up to its place; the ones before and after it are there once it lands)
      f.style.transform = `translate(${(-m.x * s).toFixed(2)}px,${(-(p.h + m.y) * s).toFixed(2)}px)`;
      $1(p.stage, '.op-back').style.opacity = part(s, .6, 1); const b = $1(p.stage, '.op-press'); b.dataset.side = s > .5 ? 0 : 1; b.setAttribute('aria-label', s > .5 ? p.names[0] + ', the drawing' : 'Bloob, all its words');
    } },

  /* ---- 5. The maker's own seal, and the words written in the picture itself ---- */
  seal: { up: 22, more: -22, ms: 420, ease: smooth, pace: 1.7, together: true,
    html: (p) => `<div class="paper"><canvas class="c0" width="${p.cw}" height="${p.ch}"></canvas><canvas class="c1" width="${p.cw}" height="${p.ch}"></canvas></div><button type="button" class="seal" data-side="1" aria-label="Bloob, its words">${cv(p, 'mark', 40, 40)}</button>`,
    made(p) { const b = $1(p.stage, '.seal'), z = p.w > 500 ? 1.35 : 1; b.style.transform = `scale(${z})`; },
    paint(p) {      // written small, in the sky the drawing left open
      const e = p.c[1], c = e.getContext('2d'), k = e.width / 816, z = .6; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, e.width, e.height); if (p.at[1] <= 0) return;
      const m = { x: (228 - 65 * z) * k, y: (46 - 213 * z) * k, k: k * z, fat: 1.12 }, tip = inkAt(c, WRITTEN, p.at[1], m); if (p.typed && tip) { c.fillStyle = '#7c5cff'; c.fillRect(m.x + (tip[0] + 14) * m.k, m.y + 316 * m.k, 5 * m.k, 46 * m.k); }
    },
    set(p, s) {
      $1(p.stage, '.c1').style.opacity = s; const b = $1(p.stage, '.seal'), c = fresh($1(b, '.mark')), press = 1 - .13 * Math.sin(Math.PI * s); b.dataset.side = s > .5 ? 0 : 1; b.setAttribute('aria-label', s > .5 ? p.names[0] + ', the drawing alone' : 'Bloob, its words');
      c.translate(20, 20); c.scale(press, press); c.rotate(-.035); stamp(c, s);
    } },

  /* ---- 6. A note, folded and tucked behind the paper ---- */
  note: { up: 0, more: 0, ms: 1050, ease: (x) => x, together: true,
    html: (p) => `<div class="paper"><canvas class="c0" width="${p.cw}" height="${p.ch}"></canvas></div>${cv(p, 'over', p.w + 60, p.h + 80)}<canvas class="c1 on-note" width="${p.cw}" height="${p.ch}"></canvas>${name(p, 0)}<button type="button" class="name r nt-go" data-side="1">Bloob</button>`,
    made(p) { const o = $1(p.stage, '.over'); o.style.cssText = `left:-30px;top:-56px;width:${p.w + 60}px;height:${p.h + 80}px`; p.k = p.w / 370; $1(p.stage, '.c1').style.transform = `rotate(-1.3deg) translateX(${(27 * p.k).toFixed(1)}px)`; },
    set(p, s) {
      const c = fresh($1(p.stage, '.over')), w = p.w, h = p.h, k = p.k, W = 308 * k, H = 189 * k, T = H / 3, rest = 110 / W, q = smooth(part(s, 0, .5)), out = smooth(part(s, 0, .14)), z = mix(rest, 1, smooth(part(s, .1, .52))); c.translate(30, 56);
      const x = mix(w - 20 - 55, w / 2, smooth(part(s, .1, .52))), y = mix(-10.2, h / 2, smooth(part(s, .12, .54))) - 17 * out * (1 - part(s, .14, .5)), a = mix(-.04, -.0227, q), u1 = smooth(part(s, .46, .78)), u2 = smooth(part(s, .66, 1));
      const FRONT = '#f9f6ff', BACK = '#e6dcff', LINE = '#c3b3f0', q1 = (n) => n.toFixed(2);
      c.save(); if (s < .13) { c.beginPath(); c.rect(-30, -56, w + 60, 56); c.clip(); }      // (still behind the paper)
      c.translate(x, y); c.rotate(a); c.scale(z, z); c.lineWidth = .8 / z; c.strokeStyle = LINE; c.lineJoin = 'round';
      const flap = (y0, t, dir, front, back) => {      // one third, turning on its fold: from lying over the middle to lying flat beyond it
        const g = Math.PI * (1 - t), wide = W / 2 * (1 + .09 * Math.sin(g)), yy = y0 + dir * T * Math.cos(g) * (1 + .05 * Math.sin(g)); c.beginPath(); c.moveTo(-W / 2, y0); c.lineTo(W / 2, y0); c.lineTo(wide, yy); c.lineTo(-wide, yy); c.closePath();
        c.fillStyle = t > .5 ? front : back; c.fill(); if (t > 0 && t < 1) { c.fillStyle = `rgba(140,112,250,${q1(.2 * Math.sin(g))})`; c.fill(); } c.stroke();
      };
      if (u2 > .5) { c.fillStyle = '#bcaaf0'; c.fillRect(-W / 2, T / 2 + 1, W, T * -Math.cos(Math.PI * u2) + .9); }      // (the paper has a thickness, at its foot)
      c.fillStyle = FRONT; c.beginPath(); c.rect(-W / 2, -T / 2, W, T); c.fill(); c.stroke();
      if (u2 > .5) flap(T / 2, u2, 1, FRONT, BACK); if (u1 > .5) flap(-T / 2, u1, -1, FRONT, BACK); if (u2 <= .5) flap(T / 2, u2, 1, FRONT, BACK); if (u1 <= .5) flap(-T / 2, u1, -1, FRONT, BACK);
      if (s >= 1) { c.strokeStyle = '#e4dafb'; c.lineWidth = .9; for (const v of [-T / 2, T / 2]) { c.beginPath(); c.moveTo(-W / 2, v); c.lineTo(W / 2, v); c.stroke(); } }      // (its two folds)
      c.restore(); $1(p.stage, '.c1').style.opacity = s < 1 ? part(s, .97, 1) : 1; oneName(p, s, .06, .8);
    } },

  /* ---- 7. Two panels on one fold ---- */
  panels: { up: 0, more: 0, ms: 820, ease: inout,
    html: (p) => `${cv(p, 'over', p.w + 40, p.h + 24)}<i class="slide"></i>${name(p, 0)}${name(p, 1)}<i class="edge l" data-side="0"></i><i class="edge r" data-side="1"></i>`,
    made(p) {
      const o = $1(p.stage, '.over'); o.style.cssText = `left:-20px;top:-12px;width:${p.w + 40}px;height:${p.h + 24}px`; if (!p.typed) p.at[1] = END[1]; p.after = () => { p.thin.forEach((e, i) => { const c = e.getContext('2d'); c.clearRect(0, 0, e.width, e.height); c.imageSmoothingQuality = 'high'; c.drawImage(p.c[i], 0, 0, e.width, e.height); }); WAYS.panels.set(p, p.s); };
      p.c = [0, 1].map(() => { const e = document.createElement('canvas'); e.width = p.cw; e.height = p.ch; return e; });
      p.thin = p.c.map(() => { const e = document.createElement('canvas'); e.width = Math.round(p.cw / 7); e.height = p.ch; return e; });      // (for the edge, where a whole side is a few points wide)
      const g = $1(p.stage, '.slide'); let id = null, x0 = 0, s0 = 0, far = 0, last = 0, v = 0;
      const box = p.stage; box.addEventListener('pointerdown', (e) => { if (p.moving || e.target.closest('button')) return; id = e.pointerId; x0 = last = e.clientX; s0 = p.s; far = v = 0; });
      box.addEventListener('pointermove', (e) => { if (e.pointerId !== id) return; const d = e.clientX - x0; far = Math.max(far, Math.abs(d)); if (far < 7) return; if (!g.hasPointerCapture || !g.hasPointerCapture(id)) try { g.setPointerCapture(id); } catch (x) {} v = e.clientX - last; last = e.clientX; p.on = false; p.put(clamp(s0 - d / (box.getBoundingClientRect().width * .92))); });
      const up = (e) => { if (e.pointerId !== id) return; id = null; if (far < 7) return; p.held = true; setTimeout(() => { p.held = false; }, 0); p.turn(Math.abs(v) > 3 ? (v < 0 ? 1 : 0) : p.s > .5 ? 1 : 0, true); };
      box.addEventListener('pointerup', up); box.addEventListener('pointercancel', up);
    },
    set(p, s) {
      const c = fresh($1(p.stage, '.over')), S = 14 * p.w / 370, W = p.w - S, H = p.h * W / p.w, top = p.h - H, X = mix(p.w - S, S, s); c.translate(20, 12);
      hinged(c, p.c[0], p.thin[0], X, -1, X - mix(0, -S, s), W, H, top, p.dark); hinged(c, p.c[1], p.thin[1], X, 1, mix(p.w + S, p.w, s) - X, W, H, top, p.dark); oneName(p, s, .25, .75);
      p.stage.querySelectorAll('.edge').forEach((e, i) => { e.style.display = (i ? s < .5 : s > .5) ? '' : 'none'; });
    } },

  /* ---- 8. Two words, and the pen's own stroke under the one you are on ---- */
  words: { up: -8, more: 8, ms: 640, ease: smooth,
    html: (p) => `<div class="paper lt">${lit(p)}</div><div class="two" role="group" aria-label="The drawing or its words">${[p.names[0], 'Bloob'].map((n, i) => `<button type="button" data-side="${i}" aria-pressed="${!i}">${n}<i class="pen">${PEN}</i></button>`).join('')}</div>`,
    made: litMade,
    set(p, s) { litSet(p, s); const on = s > .5 ? 1 : 0; p.stage.querySelectorAll('.two button').forEach((b, i) => { const was = b.classList.contains('on'); b.classList.toggle('on', i === on); b.setAttribute('aria-pressed', i === on); if (was !== (i === on)) b.classList.toggle('drawn', i === on); }); },
    first(p, to) { p.stage.querySelectorAll('.two button').forEach((b, i) => { b.classList.toggle('on', i === to); b.classList.toggle('drawn', i === to); }); } },

  /* ---- Now ---- */
  now: { up: 0, more: 0, ms: 480, ease: glide,
    html: (p) => `<div class="paper"><canvas class="c0" width="${p.cw}" height="${p.ch}"></canvas><canvas class="c1" width="${p.cw}" height="${p.ch}"></canvas></div>` + tabs(p.names, 0),
    made(p) {
      cutTabs(p.stage); const g = $1(p.stage, '.pt-tabs'), both = [...g.querySelectorAll('.pt-tab')], wide = both[0].offsetWidth; p.tabAt = both.map((t) => t.offsetLeft);
      const m = document.createElement('div'); m.className = 'pt-move pt-on'; m.style.width = wide + 'px'; m.append($1(both[0], 'svg').cloneNode(true));
      m.insertAdjacentHTML('beforeend', `<div class="pt-lens"><div class="pt-said">${both.map((t, i) => `<span style="left:${p.tabAt[i]}px;width:${wide}px">${t.textContent}</span>`).join('')}</div></div>`); g.append(m); p.move = m;
    },
    set(p, s) {
      const w = 1.04, on = s <= 0 ? 0 : s >= 1 ? 1 : -1, x = mix(p.tabAt[0], p.tabAt[1], s); $1(p.stage, '.c0').style.transform = `translateX(${(-s * w * 100).toFixed(3)}%)`; $1(p.stage, '.c1').style.transform = `translateX(${((1 - s) * w * 100).toFixed(3)}%)`; tabOn(p.stage, on);
      p.move.style.visibility = on < 0 ? '' : 'hidden'; p.move.style.transform = `translateX(${x.toFixed(2)}px)`; $1(p.move, '.pt-said').style.transform = `translateX(${(-x).toFixed(2)}px)`;
      p.stage.querySelectorAll('.pt-tab > svg').forEach((v, i) => { v.style.opacity = on === i ? 1 : clamp((i ? 1 - s : s) * 12); });
    } }
};

/* A panel on its fold, seen at a slant: drawn a thin strip at a time, the far edge the shorter. `show`: how much of its width there is to see. */
function hinged(c, wide, thin, X, dir, show, W, H, top, dark) {
  const D = 2300, tone = (v) => `rgb(${[[246, 218], [242, 204], [234, 252]].map(([a, b]) => Math.round(mix(a, b, v))).join()})`; c.lineWidth = .75; c.strokeStyle = dark ? '#8f7fd0' : '#c6b8ec';
  if (show >= W - .6) { const x = dir < 0 ? X - W : X; c.fillStyle = tone(0); c.fillRect(x, top, W, H); c.drawImage(wide, x, top, W, H); c.strokeRect(x + .4, top + .4, W - .8, H - .8); return; }
  if (show < .5) return;
  let a = 0, b = Math.PI / 2; for (let i = 0; i < 24; i++) { const m = (a + b) / 2; if (W * Math.cos(m) * D / (D + W * Math.sin(m)) > show) a = m; else b = m; }
  const co = Math.cos(a), si = Math.sin(a), mid = top + H / 2, step = Math.max(1 / DPR, show / 260), img = show < W / 4 ? thin : wide, sx = img.width / W, k1 = D / (D + W * si), x1 = X + dir * show;
  c.beginPath(); c.moveTo(X, top); c.lineTo(x1, mid - H / 2 * k1); c.lineTo(x1, mid + H / 2 * k1); c.lineTo(X, top + H); c.closePath(); c.fillStyle = tone(.92 * si); c.fill(); c.stroke();
  c.imageSmoothingQuality = 'high';
  for (let o = 0; o < show; o += step) {
    const e = Math.min(show, o + step), d0 = o * D / (co * D - o * si), d1 = Math.min(W, e * D / (co * D - e * si)), k = D / (D + d0 * si), x = dir < 0 ? X - e : X + o, u = dir < 0 ? W - d1 : d0;
    c.drawImage(img, u * sx, 0, Math.max(.5, (d1 - d0) * sx), img.height, x, mid - H / 2 * k, e - o + .05, H * k);
  }
}

/* The seal: a letter cut in it, from the site's own recorded hand; its edge as a hand cuts one. */
const JOT = [[[67,-256],[62,-250],[62,-244],[62,-239],[63,-232],[65,-226],[67,-220],[68,-214],[69,-208],[70,-201],[70,-193],[71,-186],[71,-178],[71,-170],[71,-162],[71,-153],[71,-145],[71,-136],[69,-127],[67,-117],[65,-108],[63,-99],[61,-91],[59,-83],[57,-76],[55,-68],[53,-61],[51,-55],[48,-48],[45,-42],[43,-37],[40,-31],[37,-25],[33,-21],[29,-16],[25,-12],[21,-9],[14,-6],[9,-5],[4,-4],[-2,-4],[-8,-3],[-14,-3],[-20,-3],[-26,-4],[-32,-5],[-37,-8],[-42,-11],[-48,-15],[-53,-19],[-57,-24],[-61,-30],[-64,-35],[-66,-41],[-69,-47],[-70,-52],[-71,-58],[-71,-64],[-71,-71],[-71,-74]]];
function stamp(c, s) {
  const E = [[-14.6, -13.6], [-6, -14.7], [4.2, -14.2], [14.1, -14.6], [14.8, -5], [14.2, 4.6], [14.7, 13.9], [5, 14.5], [-4.6, 14], [-14, 14.7], [-14.7, 5.2], [-14.1, -4.4]];
  c.beginPath(); E.forEach((p, i) => { const n = E[(i + 1) % E.length], m = [(p[0] + n[0]) / 2, (p[1] + n[1]) / 2]; if (!i) { const l = E[E.length - 1]; c.moveTo((l[0] + p[0]) / 2, (l[1] + p[1]) / 2); } c.quadraticCurveTo(p[0] * 1.02, p[1] * 1.02, m[0], m[1]); }); c.closePath();
  const on = s > .5, ink = '#6d4cf0'; c.fillStyle = on ? '#fbf9ff' : ink; c.fill(); if (on) { c.lineWidth = 1.7; c.strokeStyle = ink; c.stroke(); }
  c.save(); c.translate(0, 10.3); c.scale(.0795, .0795); c.lineCap = c.lineJoin = 'round'; c.lineWidth = 36; c.strokeStyle = on ? ink : '#fff'; for (const l of JOT) { c.beginPath(); l.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.stroke(); } c.restore();
}
/* The stroke the site draws under a profile's chosen tab, as the Pad recorded it. */
const PEN = "<svg class=\"flourish is-tab\" viewBox=\"0 0 50 14\" aria-hidden=\"true\" focusable=\"false\"><path class=\"flourish-pen\" pathLength=\"1\" clip-path=\"url(#pen-cut)\" d=\"M1.6 11.1L1.8 11.0L2.0 11.0L2.3 11.0L2.6 11.0L3.2 11.0L4.7 10.9L8.3 10.8L12.6 10.7L17.0 10.6L21.2 10.4L25.4 10.3L29.3 10.1L33.0 9.8L36.5 9.6L39.6 9.3L42.2 9.1L44.2 8.8L45.2 8.6L45.8 8.5L46.3 8.3L46.7 8.2L47.0 8.1L47.3 8.0L47.7 7.9\"/></svg>";
WAYS.opera.before = (p) => WAYS.opera.say(p);
