/* THE NINE THAT OPEN THEIR OWN WAY, as they were first shown (Dec 28): each set in a scope of its own, on the house. */
const ONE = (() => {
const PAPER = '#f6f2ea';
/* THREE WAYS TO SHOW A DRAWING AND ITS WORDS, and the one there is now. Each is one picture for every moment between the two: set(p, s), s from 0, the
   drawing, to 1, the words. `up`: how far the paper stands above where it stands now; `more`: how much lower what is under it stands. */

const mix = (a, b, s) => a + (b - a) * s, clamp = (v) => Math.max(0, Math.min(1, v));
const DPR = Math.min(3, devicePixelRatio || 1);
const $1 = (e, q) => e.querySelector(q);
function sheet(p, cls) { return `<div class="paper ${cls || ''}"><canvas class="c0" width="${p.cw}" height="${p.ch}"></canvas><canvas class="c1" width="${p.cw}" height="${p.ch}"></canvas></div>`; }

/* ---- Light on something round: a silk roll, a gold rod ---- */
const SILK = [[0, '#8f80c4'], [.1, '#b3a6e2'], [.27, '#dcd4f8'], [.38, '#fbf9ff'], [.47, '#ebe5ff'], [.68, '#cbbff0'], [.9, '#a294d3'], [1, '#7f6fb8']], THREAD = 'rgba(109,76,240,.55)';
const GOLD = [[0, '#5d3f0a'], [.16, '#a97a20'], [.34, '#f3d583'], [.42, '#fff6d6'], [.52, '#eac56a'], [.78, '#a87519'], [1, '#54380a']];
function round(c, x, r, stops) { const g = c.createLinearGradient(x - r, 0, x + r, 0); stops.forEach((q) => g.addColorStop(q[0], q[1])); return g; }
function knob(c, r, y, up) {      // the end of the rod: a thin collar, a waist, a bead
  const d = up ? -1 : 1; c.fillStyle = round(c, 0, r, GOLD);
  c.beginPath(); c.roundRect(-r, up ? y - 1.2 : y, 2 * r, 1.2, .4); c.fill();
  c.beginPath(); c.moveTo(-r * .5, y + d * 1.1); c.quadraticCurveTo(-r * .3, y + d * 2.1, -r * .34, y + d * 3); c.lineTo(r * .34, y + d * 3); c.quadraticCurveTo(r * .3, y + d * 2.1, r * .5, y + d * 1.1); c.fill();
  const q = r * .7; c.fillStyle = round(c, 0, q, GOLD); c.beginPath(); c.ellipse(0, y + d * (2.6 + q * .92), q, q * .96, 0, 0, 7); c.fill();
}
/* The silk's own figure: the pen's wave, over and over, in a lighter thread. It goes round with the roll, so it is wide in the middle and closes up at the sides. */
function weave(c, r, turn, H, thread) {
  const round_ = 2 * Math.PI * 6.6, step = 15.7; c.lineWidth = .8; c.lineCap = 'round';
  for (let row = 0, y0 = 13; y0 < H - 10; y0 += step, row++) for (let n = 0; n < 2; n++) {
    let on = false; c.beginPath();
    for (let i = 0; i <= 16; i++) {
      const u = (i / 16 - .5) * 15, a = (u + n * round_ / 2 + (row % 2) * round_ / 4) / 6.6 + turn, z = Math.cos(a), x = r * Math.sin(a), y = y0 + 2 * Math.sin(i / 16 * 4 * Math.PI);
      if (z < .1) { on = false; continue; } if (on) c.lineTo(x, y); else c.moveTo(x, y); on = true;
    }
    c.strokeStyle = thread; c.stroke();
  }
}
function roll(cv, r, turn, H, thin, thick) {
  const c = cv.getContext('2d'); c.setTransform(DPR, 0, 0, DPR, 0, 0); c.clearRect(0, 0, 24, H + 32); c.translate(12, 16);
  const over = 3, m = clamp((r - thin) / (thick - thin) * 16);      // (the first turn of silk hides the rod)
  c.fillStyle = round(c, 0, thin, GOLD); c.fillRect(-thin, -over, 2 * thin, H + 2 * over);
  if (m) {
    c.globalAlpha = m; c.fillStyle = round(c, 0, r, SILK); c.fillRect(-r, -over, 2 * r, H + 2 * over);
    c.save(); c.beginPath(); c.rect(-r, -over, 2 * r, H + 2 * over); c.clip(); weave(c, r, turn, H, THREAD); c.restore();
    c.fillStyle = round(c, 0, r, GOLD); c.fillRect(-r, 3, 2 * r, 1.1); c.fillRect(-r, H - 4.1, 2 * r, 1.1);      // a gold thread near each end
    c.globalAlpha = 1;
  }
  const k = Math.max(2.7, r * .84); knob(c, k, -over, true); knob(c, k, H + over, false);
}

/* The drawing as it shows through: every line of it, in lilac. */
const FAINT = { '#1f1b2e': '#dcd4f7', '#7c5cff': '#e4dcff', '#ff6f91': '#ffdde5' }, GHOST = DRAWN.map(([c, p]) => [FAINT[c] || '#dcd4f7', p]);
const WAYS = {
  /* ---- Now ---- */
  now: { up: 0, more: 0, ms: 480,
    html: (p) => sheet(p) + tabs(p.names, 0),
    made(p) {
      cutTabs(p.stage); const g = $1(p.stage, '.pt-tabs'), both = [...g.querySelectorAll('.pt-tab')], wide = both[0].offsetWidth; p.tabAt = both.map((t) => t.offsetLeft);
      const m = document.createElement('div'); m.className = 'pt-move pt-on'; m.style.width = wide + 'px'; m.append($1(both[0], 'svg').cloneNode(true));
      m.insertAdjacentHTML('beforeend', `<div class="pt-lens"><div class="pt-said">${both.map((t, i) => `<span style="left:${p.tabAt[i]}px;width:${wide}px">${t.textContent}</span>`).join('')}</div></div>`); g.append(m); p.move = m;
    },
    set(p, s) {
      slide(p, s); const on = s <= 0 ? 0 : s >= 1 ? 1 : -1, x = mix(p.tabAt[0], p.tabAt[1], s); tabOn(p.stage, on);
      p.move.style.visibility = on < 0 ? '' : 'hidden'; p.move.style.transform = `translateX(${x.toFixed(2)}px)`; $1(p.move, '.pt-said').style.transform = `translateX(${(-x).toFixed(2)}px)`;
      p.stage.querySelectorAll('.pt-tab > svg').forEach((v, i) => { v.style.opacity = on === i ? 1 : clamp((i ? 1 - s : s) * 12); });
    } },

  /* ---- The scroll: one long paper, the drawing and then its words, a silk roll at the end that is still rolled up ---- */
  scroll: { up: 0, more: 0, ms: 900,
    html: (p) => sheet(p, 'sc-paper') + `<i class="sc-dark l"></i><i class="sc-dark r"></i><canvas class="sc-roll l"></canvas><canvas class="sc-roll r"></canvas>
      <i class="pull l"></i><i class="pull r"></i><button type="button" class="name l" data-side="0">${p.names[0]}</button><button type="button" class="name r" data-side="1">Bloob</button>`,
    made(p) { p.stage.querySelectorAll('.sc-roll').forEach((c) => { c.width = 24 * DPR; c.height = (p.h + 32) * DPR; c.style.cssText = `width:24px;height:${p.h + 32}px;top:-16px`; }); },
    set(p, s) {
      slide(p, s, 0);
      const thin = 2.1, thick = p.w > 500 ? 7.6 : 6.6, l = mix(thin, thick, s), r = mix(thick, thin, s), go = s * p.w / 5;
      const L = $1(p.stage, '.sc-roll.l'), R = $1(p.stage, '.sc-roll.r');
      roll(L, l, go, p.h, thin, thick); roll(R, r, go, p.h, thin, thick);
      L.style.left = -12 - l + 1.5 + 'px'; R.style.left = p.w - 12 + r - 1.5 + 'px';
      $1(p.stage, '.sc-dark.l').style.opacity = mix(.45, 1, s); $1(p.stage, '.sc-dark.r').style.opacity = mix(1, .45, s);
      names(p, s);
    } },

  /* ---- The panel: the small painting under the big one ---- */
  panel: { up: 22, more: 30, ms: 620, small: 44, gap: 8,
    html: (p) => `<div class="pl a"><canvas class="c0" width="${p.cw}" height="${p.ch}"></canvas><canvas class="mini"></canvas></div><div class="pl b"><canvas class="c1" width="${p.cw}" height="${p.ch}"></canvas><i class="rest"></i></div><button type="button" class="pl-press" data-side="1"></button>`,
    made(p) { const m = $1(p.stage, '.mini'), w = WAYS.panel.small / p.h * p.w; m.width = Math.round(w * DPR * 2); m.height = Math.round(WAYS.panel.small * DPR * 2); paintSide(m, DRAWN, Infinity, PAPER, 0); },      // (all of it, however far it has been drawn)
    set(p, s) {
      const { small, gap } = WAYS.panel, a = $1(p.stage, '.pl.a'), b = $1(p.stage, '.pl.b'), ha = mix(p.h, small, s), hb = mix(small, p.h, s), k = p.w / 816, z = ha / p.h;
      a.style.transform = `scale(${z.toFixed(5)})`; a.style.borderRadius = mix(p.r, 5, s) / z + 'px'; a.style.setProperty('--e', .5 / z + 'px');      // (the drawing whole, paper and all: a small picture over the words)
      $1(a, '.mini').style.opacity = clamp((s - .5) * 3);
      b.style.top = ha + gap + 'px'; b.style.height = hb + 'px'; b.style.borderRadius = mix(11, p.r, s) + 'px';
      const y = -mix((LINES[0].y - 13) * k - small / 2, 0, s); $1(b, '.c1').style.transform = `translateY(${y.toFixed(2)}px)`;
      const r = $1(b, '.rest'), top = (LINES[0].y + 22) * k + y; r.style.top = top + 'px'; r.style.opacity = 1 - clamp(s * 5);      // (its first line alone, until it opens)
      const q = $1(p.stage, '.pl-press'), on = s > .5, w = on ? small / p.h * p.w + 24 : p.w; q.style.cssText = `top:${on ? -8 : p.h + gap - 4}px;height:${small + 10}px;width:${w}px;left:${(p.w - w) / 2}px`; q.dataset.side = on ? 0 : 1; q.setAttribute('aria-label', on ? p.names[0] + ', the drawing' : 'Bloob, the words');
    } },

  /* ---- Held to the light ---- */
  light: { up: 0, more: 0, ms: 900,
    html: (p) => `<div class="paper lt"><i class="lt-back"></i><canvas class="ghost" width="${p.cw}" height="${p.ch}"></canvas><canvas class="c0" width="${p.cw}" height="${p.ch}"></canvas><canvas class="c1" width="${p.cw}" height="${p.ch}"></canvas></div>
      <button type="button" class="lamp" data-side="1" aria-label="Hold it to the light"><i class="lp-arm"></i><i class="lp-bar"></i><i class="lp-lit"></i></button><button type="button" class="name l" data-side="0">${p.names[0]}</button><button type="button" class="name r" data-side="1">Bloob</button>`,
    made(p) { paintSide($1(p.stage, '.ghost'), GHOST, Infinity, null, 0); },      // (all of it, however far it has been drawn)
    
    set(p, s) {
      $1(p.stage, '.c0').style.opacity = 1 - clamp(s * 1.6); $1(p.stage, '.ghost').style.opacity = clamp(s * 2); $1(p.stage, '.c1').style.opacity = clamp(s * 2 - 1);
      $1(p.stage, '.lt-back').style.opacity = s; $1(p.stage, '.lp-lit').style.opacity = 1 - s;
      p.stage.classList.toggle('is-lit', s > .5); $1(p.stage, '.lamp').dataset.side = s > .5 ? 0 : 1; names(p, s);
    } }
};
/* The two papers side by side, going by. `gap`: what stands between them, as a share of one. */
function slide(p, s, gap = .04) { const w = 1 + gap; $1(p.stage, '.c0').style.transform = `translateX(${(-s * w * 100).toFixed(3)}%)`; $1(p.stage, '.c1').style.transform = `translateX(${((1 - s) * w * 100).toFixed(3)}%)`; }
function names(p, s) { const [a, b] = p.stage.querySelectorAll('.name'); a.classList.toggle('on', s < .5); b.classList.toggle('on', s >= .5); }
const $ = (q, r) => (r || document).querySelector(q), $$ = (q, r) => [...(r || document).querySelectorAll(q)];
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, SIDES = [DRAWN, WRITTEN], END = SIDES.map(endOf);
const EASE = {
  now: (x) => (1 - (1 + 7.5 * x) * Math.exp(-7.5 * x)) / (1 - 8.5 * Math.exp(-7.5)),
  panel: (x) => (1 - (1 + 7.5 * x) * Math.exp(-7.5 * x)) / (1 - 8.5 * Math.exp(-7.5)),
  scroll: (x) => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2,
  light: (x) => x * x * (3 - 2 * x)
};

/* ---- A paper with two sides ---- */
class Piece {
  /* `o`: w, h, r, names; `plays`: its drawing draws itself; `typed`: the Pad's, its words half written, with a caret; `told`: hears of every change */
  constructor(box, way, o) {
    Object.assign(this, { way, W: WAYS[way], told: () => {} }, o);
    this.cw = Math.round(this.w * DPR); this.ch = Math.round(this.h * DPR); this.s = this.side = 0; this.moving = false; this.painted = [-1, -1];
    const first = way === 'panel' ? LINES[0].to : 0;      // (its first line is there already)
    this.at = still ? END.slice() : [this.plays ? 0 : END[0], this.typed ? 7100 : first];
    this.on = !still && !!this.plays;
    const e = document.createElement('div'); e.className = 'stage way-' + way; this.stage = e;
    e.style.cssText = `left:${o.left}px;top:${o.top}px;width:${o.w}px;height:${o.h}px;--h:${o.h}px;--r:${o.r}px`;
    e.innerHTML = this.W.html(this); box.append(e); this.c = [$('.c0', e), $('.c1', e)];
    this.c[0].setAttribute('role', 'img'); this.c[0].setAttribute('aria-label', 'A house on a hill, a tree and a small sun'); this.c[1].setAttribute('role', 'img'); this.c[1].setAttribute('aria-label', 'Turn left where the moss begins. The door is never locked. She hears you on the path and puts the kettle on.');
    this.W.made(this); this.paint(); this.W.set(this, 0); this.pull();
    e.addEventListener('click', (v) => {
      if (this.pulled) { this.pulled = false; return; }
      const b = v.target.closest('button'); if (b) return this.turn(+b.dataset.side);
      if (this.moving || this.typed) return;
      const k = this.side; if (this.at[k] >= END[k]) { this.at[k] = 0; this.on = true; } else this.on = !this.on;
    });
  }
  paint() {
    [0, 1].forEach((k) => {
      const to = this.at[k]; if (this.painted[k] === to) return; const from = to < this.painted[k] ? 0 : Math.max(0, this.painted[k]);
      const tip = paintSide(this.c[k], SIDES[k], to, null, from); this.painted[k] = to;
      if (this.typed && k && tip) { const c = this.c[1].getContext('2d'); c.fillStyle = '#7c5cff'; c.fillRect(tip[0] + 12, 314, 4.4, 48); }
    });
  }
  put(s) { this.s = s; this.W.set(this, s); }
  turn(to) {
    if (this.moving || to === this.side && this.s === to) return;
    const from = this.s, was = this.side, ms = this.W.ms * Math.max(.35, Math.abs(to - from)), ease = EASE[this.way]; this.on = false;
    const land = () => { this.moving = false; this.side = to; this.put(to); this.told(); this.on = !still && !this.typed && (to ? this.at[1] < END[1] : !!this.plays && this.at[0] < END[0]); };
    this.moving = true; if (to !== was) this.told(to); if (still) return land();
    let t0 = 0; const go = (now) => { t0 = t0 || now; const x = Math.min(1, (now - t0) / ms); this.put(from + (to - from) * ease(x)); if (x < 1) requestAnimationFrame(go); else land(); };
    requestAnimationFrame(go);
  }
  /* The silk is pulled as far as the finger goes, and rolls on by itself from there. */
  pull() {
    $$('.pull', this.stage).forEach((h) => {
      let x0 = 0, s0 = 0, moved = 0, last = 0, v = 0, id = null; const k = () => this.stage.getBoundingClientRect().width;
      h.addEventListener('pointerdown', (e) => { if (e.pointerType === 'mouse') e.preventDefault(); if (this.moving) return; id = e.pointerId; x0 = last = e.clientX; s0 = this.s; moved = v = 0; this.on = false; h.setPointerCapture(id); });
      h.addEventListener('pointermove', (e) => { if (e.pointerId !== id) return; const d = e.clientX - x0; moved = Math.max(moved, Math.abs(d)); v = e.clientX - last; last = e.clientX; if (moved > 5) this.put(clamp(s0 - d / k())); });
      const up = (e) => { if (e.pointerId !== id) return; id = null; this.pulled = true; setTimeout(() => { this.pulled = false; }, 0); if (moved <= 5) return this.turn(this.side ? 0 : 1); const to = Math.abs(v) > 3 ? (v < 0 ? 1 : 0) : this.s > .5 ? 1 : 0; if (this.s === to) { this.side = to; this.told(); this.on = !still && to && this.at[1] < END[1]; } else this.turn(to); };
      h.addEventListener('pointerup', up); h.addEventListener('pointercancel', up);
    });
  }
  tick(d) { if (!this.on || this.moving) return; const k = this.side; this.at[k] = Math.min(END[k], this.at[k] + d); this.paint(); this.told(); if (this.at[k] >= END[k]) this.on = false; }
}


return { WAYS, Piece };
})();
const TWO = (() => {
const PAPER = '#f6f2ea';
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
const $ = (q, r) => (r || document).querySelector(q), $$ = (q, r) => [...(r || document).querySelectorAll(q)];
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---- A paper with two sides ---- */
class Piece {
  /* `o`: left, top, w, h, r, names; `plays`: its drawing draws itself; `typed`: the Pad's, its words half written, with a caret; `told`: hears of every change */
  constructor(box, way, o) {
    Object.assign(this, { way, W: WAYS[way], told: () => {}, dark, still }, o); const W = this.W;
    this.dpr = this.desk ? Math.min(DPR, 2) : DPR; this.cw = Math.round(this.w * this.dpr); this.ch = Math.round(this.h * this.dpr); this.s = this.side = 0; this.moving = false; this.painted = [-1, -1]; this.inks = SIDES;
    const plays = this.plays = !!(this.plays == null ? W.plays : this.plays) && !this.desk && !this.typed; this.at = [plays && !still ? 0 : END[0], still ? END[1] : this.typed ? 7100 : 0]; this.on = plays && !still;
    const e = document.createElement('div'); e.className = 'stage way-' + way; this.stage = e; e.style.cssText = `left:${this.left}px;top:${this.top}px;width:${this.w}px;height:${this.h}px;--h:${this.h}px;--r:${this.r}px`;
    if (W.before) W.before(this); e.innerHTML = W.html(this); box.append(e); this.c = [$('.c0', e), $('.c1', e)];
    if (W.made) W.made(this); const words = 'Turn left where the moss begins. The door is never locked. She hears you on the path and puts the kettle on.';
    [[this.c[0], 'A house on a hill, a tree and a small sun'], [this.c[1], words]].forEach(([c, t]) => { if (c.isConnected) { c.setAttribute('role', 'img'); c.setAttribute('aria-label', t); } });
    this.paint(); if (W.first) W.first(this, 0); W.set(this, 0); if (W.tick) W.tick(this);
    e.addEventListener('click', (v) => {
      if (this.held || this.beam) return; const b = v.target.closest('[data-side]'); if (b) return this.turn(+b.dataset.side);
      if (this.moving) return; if (way === 'note' && this.side) { const r = e.getBoundingClientRect(), x = (v.clientX - r.left) / r.width - .5, y = (v.clientY - r.top) / r.height - .5; if (Math.abs(x) > .417 || Math.abs(y) > .34) return this.turn(0); }
      if (this.typed) return; const k = this.side; if (this.at[k] >= END[k]) { this.at[k] = 0; this.on = !still; if (still) this.at[k] = END[k]; } else this.on = !this.on;
    });
  }
  paint() {
    [0, 1].forEach((k) => {
      const to = this.at[k]; if (this.painted[k] === to) return; const was = this.painted[k]; this.painted[k] = to; if (k && this.W.paint) return this.W.paint(this);
      const tip = paintSide(this.c[k], this.inks[k], to, this.ground ? PAPER : null, to < was ? 0 : Math.max(0, was)); if (this.ground && to <= 0) { const c = this.c[k].getContext('2d'); c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = PAPER; c.fillRect(0, 0, this.cw, this.ch); }
      if (this.typed && k && tip) { const c = this.c[1].getContext('2d'); c.fillStyle = this.way === 'violet' ? '#c9b8ff' : '#7c5cff'; c.fillRect(tip[0] + 12, 314, 4.4, 48); }
    });
    if (this.after && this.stage.isConnected) this.after();
  }
  put(s) { this.s = s; this.W.set(this, s); }
  turn(to, let_go) {
    if (this.moving || to === this.side && this.s === to) return;
    if (to && !this.side) this.going = this.on; const from = this.s, was = this.side, W = this.W, ms = W.ms * Math.max(.35, Math.abs(to - from)), ease = let_go ? smooth : W.ease; this.on = false; if (W.leave && to && !from) W.leave(this);
    const land = () => { this.moving = false; this.side = to; this.put(to); this.told(); this.on = !still && !this.typed && !this.desk && (to ? this.at[1] < END[1] : this.plays && this.at[0] < END[0]); if (this.desk && to && !still) this.on = this.at[1] < END[1]; };
    this.moving = true; if (to !== was) this.told(to); if (still || from === to) return land();
    let t0 = 0; const go = (now) => { if (!this.stage.isConnected) return; t0 = t0 || now; const x = Math.min(1, (now - t0) / ms); if (x < 1) { this.put(from + (to - from) * ease(x)); requestAnimationFrame(go); } else land(); };
    requestAnimationFrame(go);
  }
  tick(d) {
    if (this.beam) return; const k = this.side, W = this.W;
    if (W.together && k && this.going && this.at[0] < END[0] && !this.moving) { this.at[0] = Math.min(END[0], this.at[0] + d); this.paint(); }      // (the drawing can still be seen, so it goes on drawing itself)
    if (!this.on || this.moving) return; this.at[k] = Math.min(END[k], this.at[k] + d * (k && W.pace || 1)); this.paint(); this.told(); if (W.tick) W.tick(this); if (this.at[k] >= END[k]) this.on = false;
  }
}


return { WAYS, Piece };
})();
const THREE = (() => {
/* FIVE MORE WAYS TO GO FROM A DRAWING TO ITS WORDS (Dec 28), each made of nothing but the drawing's own ink. set(p, s): every moment between the two,
   s from 0, the drawing, to 1, the words. `whole`: its words come whole, and do not write themselves. `slide`: a finger drawn across does it by hand. */
const DPR = Math.min(3, devicePixelRatio || 1), PAPER = '#f6f2ea', $1 = (e, q) => e.querySelector(q), SIDES = [DRAWN, WRITTEN], END = SIDES.map(endOf);
const SIGN = {"name":[[[-46.12,-49.35],[-47.74,-47.88],[-49.35,-46.41],[-50.35,-44.3],[-51.35,-42.18],[-52.35,-40.07],[-53.35,-37.95],[-54.35,-35.84],[-55.21,-33.42],[-56.07,-31],[-56.94,-28.58],[-57.8,-26.16],[-58.67,-23.74],[-59.53,-21.32],[-60.39,-18.9],[-61.26,-16.49],[-62.12,-14.07],[-62.99,-11.65],[-63.85,-9.23],[-64.71,-6.81],[-65.58,-4.39],[-66.44,-1.97],[-67.31,0.45],[-68.17,2.87],[-69.03,5.29],[-70.36,7.42],[-71.68,9.55],[-73,11.68],[-74.32,13.81],[-75.64,15.94],[-76.97,18.07],[-78.29,20.2],[-79.61,22.33],[-81.14,23.91],[-82.66,25.5],[-84.19,27.08],[-85.72,28.67],[-87.25,30.26],[-89.21,31.33],[-91.16,32.41],[-93.12,33.49],[-95.08,34.57],[-97.04,35.64],[-99,36.72],[-101.49,36.13],[-103.99,35.54],[-106.49,34.96],[-108.98,34.37],[-109.65,32.17],[-110.31,29.96],[-110.97,27.76],[-111.63,25.56],[-110.45,23.44],[-109.28,21.33],[-108.1,19.21],[-106.93,17.1],[-105.75,14.98],[-103.99,13.22],[-102.23,11.46],[-100.47,9.69],[-98.7,7.93],[-96.94,6.17],[-95.18,4.41],[-93.42,2.64],[-91.65,0.88],[-89.66,-0.41],[-87.66,-1.7],[-85.66,-3],[-83.66,-4.29],[-81.67,-5.58],[-79.56,-6.51],[-77.45,-7.44],[-75.35,-8.37],[-73.24,-9.3],[-71.14,-10.23],[-69.03,-11.16],[-66.86,-11.75],[-64.69,-12.34],[-62.51,-12.93],[-60.34,-13.51],[-58.16,-14.1],[-55.67,-14.61],[-53.17,-15.13],[-50.67,-15.64],[-48.18,-16.16]],[[-86.07,-19.98],[-87.83,-21.35],[-89.6,-22.72],[-91.36,-24.09],[-91.58,-26.51],[-91.8,-28.94],[-92.02,-31.36],[-92.24,-33.78],[-90.77,-35.54],[-89.3,-37.31],[-87.83,-39.07],[-86.37,-40.83],[-84.02,-41.52],[-81.67,-42.2],[-79.32,-42.89],[-76.97,-43.57],[-74.62,-44.26],[-72.26,-44.95],[-70.06,-45.14],[-67.86,-45.34],[-65.66,-45.53],[-63.45,-45.73],[-61.25,-45.92],[-59.05,-46.12],[-56.64,-45.77],[-54.23,-45.42],[-51.82,-45.06],[-49.41,-44.71],[-47,-44.36],[-45.24,-43.57],[-43.48,-42.79],[-41.71,-42.01]],[[-36.43,-6.17],[-37.84,-4.23],[-39.25,-2.29],[-40.66,-0.35],[-42.07,1.59],[-43.48,3.53],[-44.18,5.52],[-44.89,7.52],[-45.59,9.52],[-46.3,11.52],[-47,13.51],[-47.2,15.86],[-47.39,18.21],[-47.59,20.56],[-45.83,21.54],[-44.06,22.52],[-42.3,23.5],[-39.95,22.84],[-37.6,22.18],[-35.25,21.52],[-32.9,20.86],[-31.34,18.89],[-29.79,16.92],[-28.23,14.95],[-26.67,12.98],[-25.12,11.02],[-23.56,9.05],[-22,7.08],[-20.45,5.11],[-18.89,3.14],[-17.33,1.18],[-16.16,-0.83],[-14.98,-2.84],[-13.81,-4.85],[-12.63,-6.85],[-11.46,-8.86],[-10.28,-10.87],[-8.67,-10.43],[-7.05,-9.99],[-8.32,-7.87],[-9.6,-5.74],[-10.87,-3.62],[-12.14,-1.5],[-13.42,0.62],[-14.69,2.74],[-15.96,4.86],[-17.23,6.98],[-18.51,9.11],[-18.9,11.46],[-19.29,13.81],[-19.68,16.16],[-19.83,18.51],[-19.98,20.86],[-18.12,22.03],[-16.25,23.21],[-14.39,24.38],[-12.04,23.7],[-9.69,23.01],[-7.34,22.33],[-5.68,20.91],[-4.01,19.49],[-2.35,18.07],[-0.69,16.65],[0.98,15.23],[2.64,13.81],[3.97,12.12],[5.29,10.43],[6.61,8.74],[7.93,7.05]],[[27.03,-8.23],[26.21,-5.92],[25.39,-3.61],[24.57,-1.3],[23.75,1.01],[22.93,3.32],[22.12,5.62],[21.3,7.93],[20.48,10.24],[19.66,12.55],[18.84,14.86],[18.02,17.16],[17.21,19.47],[16.39,21.78],[15.57,24.09],[17.23,22.16],[18.9,20.24],[20.56,18.31],[22.23,16.39],[23.89,14.46],[25.56,12.53],[27.22,10.61],[28.89,8.68],[30.55,6.76],[32.12,5.09],[33.68,3.43],[35.25,1.76],[36.82,0.1],[38.38,-1.57],[39.95,-3.23],[41.64,-4.19],[43.33,-5.14],[45.02,-6.1],[46.71,-7.05],[48.37,-7.74],[50.04,-8.42],[51.7,-9.11],[52.44,-7.78],[53.17,-6.46],[52.04,-4.41],[50.92,-2.35],[49.79,-0.29],[48.67,1.76],[47.54,3.82],[46.41,5.88],[45.53,7.87],[44.65,9.87],[43.77,11.87],[42.89,13.87],[42.01,15.86],[42.11,17.82],[42.2,19.78],[42.3,21.74],[44.21,23.35],[46.12,24.97],[48.18,24.68],[50.23,24.38],[52.29,24.09],[53.98,22.91],[55.67,21.74],[57.36,20.56],[59.05,19.39],[60.73,17.7],[62.42,16.01],[64.11,14.32],[65.8,12.63],[66.98,10.77],[68.15,8.91],[69.33,7.05]],[[93.71,-9.11],[91.75,-10.09],[89.79,-11.06],[87.83,-12.04],[85.85,-10.72],[83.87,-9.4],[81.89,-8.08],[79.9,-6.76],[78.38,-5.05],[76.85,-3.35],[75.32,-1.65],[73.79,0.06],[72.26,1.76],[71.31,3.67],[70.36,5.58],[69.4,7.49],[68.45,9.4],[68.01,11.68],[67.56,13.95],[67.12,16.23],[66.68,18.51],[68.21,19.92],[69.74,21.33],[71.27,22.74],[72.79,24.15],[74.32,25.56],[76.67,24.75],[79.02,23.94],[81.37,23.13],[83.72,22.33],[85.43,20.86],[87.13,19.39],[88.83,17.92],[90.54,16.45],[92.24,14.98],[93.24,12.87],[94.24,10.75],[95.24,8.64],[96.24,6.52],[97.23,4.41],[97.82,2.5],[98.41,0.59],[98.41,-1.47],[98.41,-3.53],[96.35,-3.53]],[[90.48,9.69],[91.07,11.75],[91.65,13.81],[92.24,15.86],[94,17.33],[95.77,18.8],[97.82,18.65],[99.88,18.51],[101.35,17.33],[102.82,16.16],[104.28,14.98],[105.64,13.4],[106.99,11.81],[108.34,10.22],[109.69,8.64],[111.04,7.05]]],"under":[[-119.57,61.47,5.45],[-118.26,61.1,5.83],[-117.27,61.06,6.52],[-116.03,61.04,6.82],[-114.42,61.0,6.99],[-111.19,60.92,7.34],[-103.04,60.66,7.82],[-84.48,60.09,8.32],[-61.81,59.5,8.89],[-38.91,58.86,9.34],[-16.41,58.1,9.65],[5.19,57.26,9.74],[25.66,56.25,9.94],[45.08,55.06,10.31],[63.65,53.74,10.83],[79.85,52.38,11.46],[93.68,50.93,12.07],[103.87,49.58,12.62],[109.21,48.64,12.94],[112.6,47.85,12.98],[115.04,47.15,13.05],[117.0,46.52,13.21],[118.69,45.93,13.39],[120.33,45.35,13.51],[122.31,44.65,13.5]],"box":{"x0":-118.5664,"x1":118.5664,"y0":-53.35168,"y1":52.47039999999999}};
const cv = (p, cls, w, h) => `<canvas class="${cls}" data-r="${p.dpr}" width="${Math.round(w * p.dpr)}" height="${Math.round(h * p.dpr)}"></canvas>`;
const full = (p, cls) => `<canvas class="${cls}" width="${p.cw}" height="${p.ch}"></canvas>`;
/* A canvas cleared and set to the drawing's own measure. */
const at816 = (p, e) => { const c = e.getContext('2d'), k = p.cw / U; c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, e.width, e.height); c.setTransform(k, 0, 0, k, 0, 0); return c; };
const recolour = (S, m, d) => S.map(([c, q]) => [m[c] || d, q]);
const TRACE = recolour(DRAWN, { '#7c5cff': '#ece5fc', '#ff6f91': '#fbe6ea' }, '#e8e1f5'), show = (e, on) => { e.style.visibility = on ? 'visible' : 'hidden'; };
const toggle = (p, e, s) => { const on_ = s > .5; e.dataset.side = on_ ? 0 : 1; e.setAttribute('aria-label', on_ ? p.names[0] + ', the drawing' : 'Bloob, its words'); };
const wrote = (p) => p.typed ? 7100 : Infinity;

const WAYS = {
  /* ---- 9. The signature ---- */
  sign: { ms: 1750, ease: (x) => mix(x, smooth(x), .6), whole: true, slide: { dir: 1, span: 1.05 }, stirs: true,
    html: (p) => `<div class="paper">${full(p, 'trace')}${full(p, 'c0')}${full(p, 'c1')}${full(p, 'fly')}</div><button type="button" class="signed" data-side="1">${cv(p, 'sig', 74, 44)}</button>`,
    made(p) { paintSide($1(p.stage, '.trace'), TRACE, Infinity, null, 0); const z = p.w > 500 ? 1.5 : 1, b = $1(p.stage, '.signed'); b.style.transform = `scale(${z})`; signed($1(b, '.sig')); },
    leave(p) { p.T = threads(DRAWN, WRITTEN, p.at[0], wrote(p)); if (!p.typed) p.at[1] = END[1]; p.painted[1] = -1; p.paint(); },
    set(p, s) {
      const go = s > 0 && s < 1; show(p.c[0], s === 0); show(p.c[1], s === 1); $1(p.stage, '.trace').style.opacity = clamp(s * 7); const f = $1(p.stage, '.fly'); show(f, go);
      if (go) { const c = at816(p, f); weave(c, p.T || [], s, .42); } toggle(p, $1(p.stage, '.signed'), s);
    } },

  /* ---- 10. Behind the door ---- */
  door: { ms: 1500, ease: inout, whole: false,
    html: (p) => `<div class="paper">${full(p, 'c0')}${full(p, 'c1')}${full(p, 'fly')}</div><button type="button" class="door" data-side="1"></button><button type="button" class="out" data-side="0" aria-label="${p.names[0]}, step back out"></button>`,
    made(p) { const k = p.w / U, b = $1(p.stage, '.door'); b.style.cssText = `left:${380 * k - 24}px;top:${373 * k - 26}px;width:48px;height:52px`; },
    paint(p, k) {
      if (!k) { const c = at816(p, p.c[0]); lit(c, { z: 1, tx: 0, ty: 0, sx: 0, sy: 0 }, 0, part(p.at[0], 6100, 7000)); paintOver(c, DRAWN, p.at[0]); return; }
      const c = at816(p, p.c[1]); inside(c, p, 1);
    },
    set(p, s) { const go = s > 0 && s < 1; show(p.c[0], s === 0); show(p.c[1], s === 1); const f = $1(p.stage, '.fly'); show(f, go); if (go) inside(at816(p, f), p, s); $1(p.stage, '.out').style.display = s === 1 ? '' : 'none'; $1(p.stage, '.door').style.display = s === 0 ? '' : 'none'; $1(p.stage, '.door').setAttribute('aria-label', 'Bloob, its words, behind the door'); } },

  /* ---- 11. The pen goes on ---- */
  pen: { ms: 1150, ease: sine, plays: true, goes: true, bar: true,
    html: (p) => `<div class="paper lt"><i class="lt-back"></i>${full(p, 'trace')}${full(p, 'c0')}${full(p, 'c1')}<i class="nib"></i></div><button type="button" class="waits" data-side="1"></button>`,
    made(p) { paintSide($1(p.stage, '.trace'), recolour(DRAWN, { '#7c5cff': '#e4dcff', '#ff6f91': '#ffdde5' }, '#dcd4f7'), Infinity, null, 0); },
    spot(p, s) {      // where the pen is: on the line it draws; waiting where the words begin; crossing; on the words
      const home = [WRITTEN[0][1][0], WRITTEN[0][1][1]], tip = (S, t) => { let q = null; for (const [, a] of S) { if (a[3] > t) break; for (let i = 0; i < a.length && a[i + 3] <= t; i += 4) q = a, q.i = i; } return q ? [q[q.i], q[q.i + 1]] : null; };
      const d = tip(DRAWN, p.at[0]) || [DRAWN[0][1][0], DRAWN[0][1][1]], w = p.at[1] > 0 && tip(WRITTEN, p.at[1]) || home;
      if (s <= 0) return p.at[0] >= END[0] ? home : d; if (s >= 1) return p.at[1] >= END[1] ? [w[0] + 16, w[1]] : w;
      const a = p.crossFrom || home, b = p.side === 1 ? w : home, q = smooth(s), h = 60 * Math.sin(Math.PI * q); return p.side === 1 ? [mix(home[0], b[0], q), mix(home[1], b[1], q) - h] : [mix(a[0], home[0], q), mix(a[1], home[1], q) - h];
    },
    leave(p) { p.crossFrom = p.at[0] >= END[0] && !p.justDrew ? [WRITTEN[0][1][0], WRITTEN[0][1][1]] : this.spot(p, 0); p.justDrew = false; },
    set(p, s) {
      p.c[0].style.opacity = 1 - clamp(s * 1.5); $1(p.stage, '.trace').style.opacity = clamp(s * 1.6); $1(p.stage, '.lt-back').style.opacity = s; p.c[1].style.opacity = p.side === 1 ? clamp(s * 1.6 - .5) : s < 1 ? 0 : 1;
      this.nib(p, s); toggle(p, $1(p.stage, '.waits'), s);
    },
    nib(p, s) { const [x, y] = this.spot(p, s), k = p.w / U; $1(p.stage, '.nib').style.opacity = p.typed && s === 1 ? 0 : 1; $1(p.stage, '.nib').style.transform = `translate(${(x * k).toFixed(2)}px,${(y * k).toFixed(2)}px)`; $1(p.stage, '.waits').style.transform = `translate(${(x * k).toFixed(2)}px,${(y * k).toFixed(2)}px)`; },
    tick(p) { this.nib(p, p.s); } },

  /* ---- 12. A line goes for a walk ---- */
  walk: { ms: 1500, ease: sine, slide: { dir: -1, span: 1 },
    html: (p) => `<div class="paper long">${full(p, 'c0')}${full(p, 'c1')}${full(p, 'fly')}</div><button type="button" class="tail r" data-side="1">${cv(p, 'tl', 16, 14)}</button><button type="button" class="tail l" data-side="0">${cv(p, 'tl', 16, 14)}</button>`,
    made(p) { const k = p.w / U; p.stage.querySelectorAll('.tail').forEach((b, i) => { b.style.top = ((i ? 428 : 432) * k - 22).toFixed(1) + 'px'; tail($1(b, '.tl'), i); }); p.road = road(); },
    set(p, s) {
      const x = -s * p.w; p.c[0].style.transform = `translate3d(${x.toFixed(2)}px,0,0)`; p.c[1].style.transform = `translate3d(${(x + p.w).toFixed(2)}px,0,0)`;
      const e = $1(p.stage, '.fly'), c = at816(p, e); show(e, s > 0); if (s > 0) { c.translate(-s * U, 0); const R = p.road, to = part(s, 0, .9) * (R.length - 1); c.lineCap = 'round'; c.strokeStyle = '#1f1b2e'; for (let i = 1; i <= to; i++) { c.lineWidth = R[i][2]; c.beginPath(); c.moveTo(R[i - 1][0], R[i - 1][1]); c.lineTo(R[i][0], R[i][1]); c.stroke(); } }
      const [r, l] = p.stage.querySelectorAll('.tail'); r.style.opacity = 1 - part(s, 0, .12); r.style.pointerEvents = s < .5 ? '' : 'none'; l.style.opacity = part(s, .9, 1); l.style.pointerEvents = s > .5 ? '' : 'none'; r.setAttribute('aria-label', 'Bloob, its words'); l.setAttribute('aria-label', p.names[0] + ', the drawing');
    } },

  /* ---- 13. A wash of colour ---- */
  wash: { ms: 1500, ease: (x) => mix(x, sine(x), .7), whole: true, paints: true, leave(p) { if (!p.side && p.under !== p.at[0]) { p.under = p.at[0]; this.paint(p, 1); } },
    html: (p) => `<div class="paper">${full(p, 'c0')}${full(p, 'fly')}</div><button type="button" class="dab" data-side="1">${cv(p, 'db', 44, 44)}</button>`,
    made(p) {
      const mk = () => { const e = document.createElement('canvas'); e.width = p.cw; e.height = p.ch; return e; }; p.look = mk(); p.body = mk(); p.c[1] = mk(); p.hand = [];
      const b = $1(p.stage, '.dab'); b.style.transform = `scale(${p.w > 500 ? 1.4 : 1})`; brushDab($1(b, '.db')); p.path = sweeps(p.typed ? 3 : 4, p.typed); p.long = p.path.reduce((a, q) => a + q.x1 - q.x0 + 60, 0);
    },
    paint(p, k) {
      if (!k) return paintSide(p.c[0], DRAWN, p.at[0], null, 0);
      const c = at816(p, p.look), g = c.createLinearGradient(0, 120, U, 470); g.addColorStop(0, '#6a47ec'); g.addColorStop(.5, '#6f4df0'); g.addColorStop(1, '#5f3ce0'); c.fillStyle = g; c.fillRect(0, 0, U, V);
      c.lineWidth = 2.6; c.lineCap = 'round'; for (const q of p.path) for (let h = 0; h < HAIRS; h += 1) { const d = NOISE[(h * 7 + q.n * 13) % 64] - .5; if (Math.abs(d) < .2) continue; c.strokeStyle = d > 0 ? 'rgba(255,255,255,.085)' : 'rgba(38,8,130,.16)'; hair(c, q, h, q.x0 - 60, q.x1 + 60); c.stroke(); }
      paintOver(c, recolour(DRAWN, { '#7c5cff': '#7d5ef4', '#ff6f91': '#9a55d8' }, '#4b2cc0'), p.under == null ? Infinity : p.under); paintOver(c, recolour(WRITTEN, {}, '#fffdf8'), wrote(p)); if (p.typed) caret(c, '#e2d9ff'); if (p.s) this.set(p, p.s);
    },
    /* Only what the brush has just gone over is painted, and only what it goes back over is lifted. */
    set(p, s) {
      const f = $1(p.stage, '.fly'), used = p.hand.length > 1, any = s > 0 || used; show(f, any); toggle(p, $1(p.stage, '.dab'), s); const B = p.body.getContext('2d');
      if (!any) { if (p.did || p.laid) { at816(p, p.body); p.did = p.laid = 0; } return; }
      B.setTransform(p.cw / U, 0, 0, p.cw / U, 0, 0); B.lineCap = 'round'; B.strokeStyle = '#000'; const was = p.did || 0; p.did = s;
      if (s !== was) {
        const back = s < was; B.globalCompositeOperation = back ? 'destination-out' : 'source-over'; B.lineWidth = back ? 7 : 4.1; let gone = 0; const all = p.path.map((q) => { const w = q.x1 - q.x0 + 60, r = [q, w, gone]; gone += w; return r; }); if (back) all.reverse();
        for (const [q, w, from] of all) {
          const g = (v) => clamp((p.long * v - from) / w), a = g(Math.min(s, was)), b = g(Math.max(s, was)); if (a === b) continue;
          for (let h = 0; h < HAIRS; h++) { const l = q.x0 - 22 * NOISE[(h * 5 + q.n * 11) % 64], r = q.x1 + 26 * NOISE[(h * 3 + q.n * 17 + 9) % 64], [x0, x1] = q.n % 2 ? [mix(r, l, b), mix(r, l, a)] : [mix(l, r, a), mix(l, r, b)]; hair(B, q, h, x0 - (back ? 0 : 1), x1 + (back ? 0 : 1)); B.stroke(); }
          if (back && q.n) { const u = p.path[q.n - 1]; B.globalCompositeOperation = 'source-over'; B.lineWidth = 4.1; for (let h = HAIRS - 4; h < HAIRS; h++) { hair(B, u, h, u.x0 - 22 * NOISE[(h * 5 + u.n * 11) % 64], u.x1 + 26 * NOISE[(h * 3 + u.n * 17 + 9) % 64]); B.stroke(); } B.globalCompositeOperation = 'destination-out'; B.lineWidth = 7; }      // (the line above keeps its own foot)
        }
      }
      B.globalCompositeOperation = 'source-over'; B.lineWidth = 4.9; for (let i = Math.max(1, p.laid || 1); i < p.hand.length; i++) for (let h = 0; h < HAIRS; h++) { if (i < 1 + 3 * NOISE[(h * 5) % 64]) continue; const v = (h / (HAIRS - 1) - .5) * 104; B.beginPath(); B.moveTo(p.hand[i - 1][0] + v * .2, p.hand[i - 1][1] + v); B.lineTo(p.hand[i][0] + v * .2, p.hand[i][1] + v); B.stroke(); } p.laid = p.hand.length;
      f.style.opacity = p.side === 1 && used ? part(s, 0, .35) : p.dry == null ? 1 : p.dry;
      const c = f.getContext('2d'); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, f.width, f.height); c.drawImage(p.body, 0, 0); c.globalCompositeOperation = 'source-in'; c.drawImage(p.look, 0, 0); c.globalCompositeOperation = 'source-over';
    } }
};

function paintOver(c, S, at) { c.lineCap = c.lineJoin = 'round'; for (const [col, p] of S) { if (p[3] > at) break; c.strokeStyle = c.fillStyle = col; c.beginPath(); c.arc(p[0], p[1], p[2] / 2, 0, 7); c.fill(); for (let i = 4; i < p.length && p[i + 3] <= at; i += 4) { c.lineWidth = (p[i + 2] + p[i - 2]) / 2; c.beginPath(); c.moveTo(p[i - 4], p[i - 3]); c.lineTo(p[i], p[i + 1]); c.stroke(); } } }
function caret(c, col) { let t = null; for (const [, p] of WRITTEN) { if (p[3] > 7100) break; for (let i = 0; i < p.length && p[i + 3] <= 7100; i += 4) t = p[i]; } c.fillStyle = col; c.fillRect(t + 12, 314, 4.4, 48); }

/* A name, signed once with a finger, small and a little aslant, and the stroke under it. */
function signed(e) {
  const c = e.getContext('2d'), r = +e.dataset.r; c.setTransform(r, 0, 0, r, 0, 0); c.clearRect(0, 0, 74, 44); c.translate(37, 21); c.rotate(-.1); const k = .238; c.scale(k, k); c.lineCap = c.lineJoin = 'round'; c.strokeStyle = '#5d3ce0';
  for (const s of SIGN.name) for (let i = 1; i < s.length; i++) { const f = i / s.length; c.lineWidth = 5.4 + 2.6 * Math.sin(Math.PI * f); c.beginPath(); c.moveTo(...s[i - 1]); c.lineTo(...s[i]); c.stroke(); }
  for (let i = 1; i < SIGN.under.length; i++) { const a = SIGN.under[i - 1], b = SIGN.under[i]; c.lineWidth = Math.max(3.4, (a[2] + b[2]) / 2 * .8); c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke(); }
}

/* There is a light on behind the door. */
const DOOR = { x: 380.2, y: 372.5, z: 35.5 }, INNER = [[369.4, 353.2], [390.9, 353.2], [391.4, 398.5], [369, 398.5]], GLOW = [rgb('#d6c6ff'), rgb('#f5f1ff')];
function lit(c, v, s, a) { if (a <= 0) return; c.globalAlpha = a; c.fillStyle = shade(GLOW[0], GLOW[1], s); c.beginPath(); INNER.forEach(([x, y], i) => { const X = (x - v.tx) * v.z + v.sx, Y = (y - v.ty) * v.z + v.sy; if (i) c.lineTo(X, Y); else c.moveTo(X, Y); }); c.closePath(); c.fill(); c.globalAlpha = 1; }
function inside(c, p, s) {
  const z = Math.pow(DOOR.z, s), f = (z - 1) / (DOOR.z - 1), g = mix(s, f, .5), v = { z, tx: DOOR.x, ty: DOOR.y, sx: mix(DOOR.x, U / 2, g), sy: mix(DOOR.y, V / 2, g) };
  c.fillStyle = PAPER; c.fillRect(0, 0, U, V); lit(c, v, smooth(part(s, .3, 1)), part(p.at[0], 6100, 7000)); near(c, DRAWN, p.at[0], v, U, V);
  if (z > 3 && p.at[1] > 0) { const k = z / DOOR.z; near(c, WRITTEN, p.at[1], { z: k, tx: 346, ty: 303, sx: v.sx, sy: v.sy }, U, V); if (p.typed && s === 1) { c.save(); c.translate(U / 2 - 346, V / 2 - 303); caret(c, '#7c5cff'); c.restore(); } }
}

/* The line that walks: from where the ground ends, off the paper, on to the next, and up into the first letter. */
function road() {
  const g = DRAWN[0][1], n = g.length, a = [g[n - 4], g[n - 3]], b = [U + WRITTEN[0][1][0], WRITTEN[0][1][1]], C = [[a, [818, 438], [846, 446], [858, 420]], [[858, 420], [868, 398], [866, 366], [853, 330]], [[853, 330], [838, 288], [836, 236], [852, 208]], [[852, 208], [860, 196], [874, 192], b]], R = [];
  C.forEach((q, i) => { for (let j = i ? 1 : 0; j <= 60; j++) { const t = j / 60, m = 1 - t, f = (k) => m * m * m * q[0][k] + 3 * m * m * t * q[1][k] + 3 * m * t * t * q[2][k] + t * t * t * q[3][k], u = (i * 60 + j) / 240; R.push([f(0), f(1), mix(g[n - 2], 4, part(u, 0, .15)) + 2.6 * Math.sin(Math.PI * u) ** 2]); } }); return R;
}
function tail(e, left) { const c = e.getContext('2d'), r = +e.dataset.r; c.setTransform(r, 0, 0, r, 0, 0); if (left) { c.translate(16, 0); c.scale(-1, 1); } c.lineCap = 'round'; c.strokeStyle = '#6d4cf0'; for (let i = 1; i <= 24; i++) { const f = (t) => [1.5 + 11.5 * t, 7 + 2.6 * Math.sin(t * 5.2) * (1 - t * .3)], a = f((i - 1) / 24), b = f(i / 24); c.lineWidth = 3.1 - 1.9 * i / 24; c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke(); } }

/* A broad flat brush: its hairs, side by side, each a little longer or shorter than the next. A sweep of it lies over each line of the writing. */
const HAIRS = 23, NOISE = Array.from({ length: 64 }, (_, i) => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); });
function sweeps(lines, typed) { return Array.from({ length: lines }, (_, i) => { const L = LINES[i]; return { n: i, x0: L.x - 30, x1: L.x + (typed && i === 2 ? 128 : L.wide) + 24, y: L.y - 14 }; }); }
function hair(c, q, h, x0, x1) { const v = (h / (HAIRS - 1) - .5) * 71; c.beginPath(); for (let i = 0; i <= 18; i++) { const x = mix(x0, x1, i / 18), y = q.y + v + 2.6 * Math.sin(x * .011 + q.n * 1.7) + .7 * Math.sin(x * .05 + h * 2.1); if (i) c.lineTo(x, y); else c.moveTo(x, y); } }
function brushDab(e) { const c = e.getContext('2d'), r = +e.dataset.r; c.setTransform(r, 0, 0, r, 0, 0); c.lineCap = 'round'; c.lineWidth = 1.75; for (let h = 0; h < 9; h++) { const y = 19 + h * 1.5; c.strokeStyle = ['#6d4af0', '#5f3ce0', '#7452f2'][h % 3]; c.beginPath(); c.moveTo(11 + 4 * NOISE[h * 5 + 2], y + .8); c.quadraticCurveTo(23, y - 1.2, 32 + 4.5 * NOISE[h * 7 + 5], y - .4); c.stroke(); } }
const $ = (q, r) => (r || document).querySelector(q), $$ = (q, r) => [...(r || document).querySelectorAll(q)];
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, WORDS = 'Turn left where the moss begins. The door is never locked. She hears you on the path and puts the kettle on.';

class Piece {
  /* `o`: left, top, w, h, r, names; `plays`: its drawing draws itself; `typed`: the Pad's, its words half written; `told`: hears of every change */
  constructor(box, way, o) {
    Object.assign(this, { way, W: WAYS[way], told: () => {}, dark, still }, o); const W = this.W;
    this.dpr = this.desk ? Math.min(DPR, 2) : DPR; this.cw = Math.round(this.w * this.dpr); this.ch = Math.round(this.h * this.dpr); this.s = this.side = 0; this.moving = false; this.painted = [-1, -1];
    const plays = this.plays = !!(this.plays == null ? W.plays : this.plays) && !this.desk && !this.typed; this.at = [plays && !still ? END[0] - (this.box ? 7400 : 5200) : END[0], still || W.whole ? END[1] : this.typed ? 7100 : 0]; if (this.typed) this.at[1] = 7100; this.on = plays && !still;
    const e = document.createElement('div'); e.className = 'stage way-' + way; this.stage = e; e.style.cssText = `left:${this.left}px;top:${this.top}px;width:${this.w}px;height:${this.h}px;--h:${this.h}px;--r:${this.r}px`; e.innerHTML = W.html(this); box.append(e); this.c = [$('.c0', e), $('.c1', e)];
    if (W.made) W.made(this); [[this.c[0], 'A house on a hill, a tree and a small sun'], [this.c[1], WORDS]].forEach(([c, t]) => { if (c && c.isConnected) { c.setAttribute('role', 'img'); c.setAttribute('aria-label', t); } });
    this.paint(); W.set(this, 0); if (W.tick) W.tick(this); if (W.slide || W.paints) this.finger();
    e.addEventListener('click', (v) => {
      if (this.held) return; const b = v.target.closest('[data-side]'); if (b) return this.turn(+b.dataset.side); if (this.moving || this.typed) return;
      const k = this.side; if (W.whole && k) return this.turn(0); if (this.at[k] >= END[k]) { this.at[k] = 0; this.on = !still; if (still) this.at[k] = END[k]; } else this.on = !this.on;
    });
  }
  paint() {
    [0, 1].forEach((k) => {
      const to = this.at[k], was = this.painted[k]; if (was === to) return; this.painted[k] = to; if (this.W.paint) return this.W.paint(this, k);
      paintSide(this.c[k], SIDES[k], to, null, to < was ? 0 : Math.max(0, was)); if (this.typed && k) caret(this.c[1].getContext('2d'), '#7c5cff');
    });
  }
  put(s) { this.s = s; this.W.set(this, s); }
  turn(to, let_go) {
    this.hinted = true; if (this.stir) { cancelAnimationFrame(this.stir); this.stir = 0; } if (this.moving || to === this.side && this.s === to) return;
    const from = this.s, was = this.side, W = this.W, ms = W.ms * Math.max(.3, Math.abs(to - from)), ease = let_go ? sine : W.ease; this.on = false; if (W.leave && (to && from < .08 || !to && from === 1)) W.leave(this);
    const land = () => { this.moving = false; this.side = to; if (W.goes && !to) this.at[1] = 0; if (!to && this.hand) this.hand.length = 0; this.paint(); this.put(to); this.told(); this.on = !still && !this.typed && (to ? this.at[1] < END[1] : this.plays && this.at[0] < END[0]); };
    this.moving = true; if (to !== was) this.told(to); if (still || from === to) return land();
    let t0 = 0; const go = (now) => { if (!this.stage.isConnected) return; t0 = t0 || now; const x = Math.min(1, (now - t0) / ms); if (x < 1) { this.put(from + (to - from) * ease(x)); requestAnimationFrame(go); } else land(); }; requestAnimationFrame(go);
  }
  /* A finger drawn across: the way goes with it, and settles by itself once it is let go. */
  finger() {
    const e = this.stage, W = this.W; let id = null, x0 = 0, s0 = 0, far = 0, last = 0, v = 0, px = 0, py = 0;
    const at = (v_) => { const r = e.getBoundingClientRect(), k = U / r.width; return [(v_.clientX - r.left) * k, (v_.clientY - r.top) * k]; };
    e.addEventListener('pointerdown', (v_) => { if (this.moving) return; id = v_.pointerId; x0 = last = v_.clientX; s0 = this.stir ? 0 : this.s; far = v = 0; [px, py] = at(v_); });
    e.addEventListener('pointermove', (v_) => {
      if (v_.pointerId !== id) return; const d = v_.clientX - x0; far = Math.max(far, Math.abs(d)); if (far < 8) return; if (this.stir) { cancelAnimationFrame(this.stir); this.stir = 0; this.put(0); } if (!e.hasPointerCapture(id)) try { e.setPointerCapture(id); } catch (x) {}
      v = v_.clientX - last; last = v_.clientX; this.on = false;
      if (W.paints) { if (this.side) return; if (!this.hand.length) W.leave(this); const [x, y] = at(v_), l = Math.hypot(x - px, y - py), n = Math.ceil(l / 9); for (let i = 1; i <= n; i++) this.hand.push([mix(px, x, i / n), mix(py, y, i / n)]); px = x; py = y; W.set(this, 0); return; }
      const s = clamp(s0 + W.slide.dir * d / (e.getBoundingClientRect().width * W.slide.span)); if (s > 0 && this.s === 0 && W.leave) W.leave(this); this.put(s);
    });
    const up = (v_) => {
      if (v_.pointerId !== id) return; id = null; if (far < 8) return; this.held = true; setTimeout(() => { this.held = false; }, 0);
      if (W.paints) { if (this.side || !this.hand.length) return; const n = this.hand.length; if (n > 46) return this.turn(1, true); const t0 = performance.now(), dry = (now) => { const q = clamp((now - t0) / 380); if (q < 1) { $1(this.stage, '.fly').style.opacity = 1 - smooth(q); requestAnimationFrame(dry); } else { this.hand.length = 0; W.set(this, 0); $1(this.stage, '.fly').style.opacity = 1; } }; return requestAnimationFrame(dry); }
      const go = Math.abs(v) > 3 ? (v * W.slide.dir > 0 ? 1 : 0) : this.s > .4 ? 1 : 0; this.turn(go, true);
    };
    e.addEventListener('pointerup', up); e.addEventListener('pointercancel', up);
  }
  /* The end of the first line lifts a little, once, as if it had more to say. */
  hint() { this.hinted = true; if (still || this.side || this.moving || this.s) return; this.W.leave(this); let t0 = 0; const go = (now) => { t0 = t0 || now; const x = (now - t0) / 1500; if (x >= 1 || !this.stage.isConnected) { this.stir = 0; this.put(0); return; } this.put(.085 * Math.sin(Math.PI * smooth(x)) ** 2); this.stir = requestAnimationFrame(go); }; this.stir = requestAnimationFrame(go); }
  tick(d) {
    if (this.W.stirs && !this.hinted && !this.typed && !this.desk && !this.side && !this.moving && this.at[0] >= END[0]) { this.wait = (this.wait || 0) + d; if (this.wait > 900) this.hint(); }
    if (!this.on || this.moving) return; const k = this.side; this.at[k] = Math.min(END[k], this.at[k] + d); this.paint(); this.told(); if (this.W.tick) this.W.tick(this);
    if (this.at[k] >= END[k]) { this.on = false; if (this.W.goes && !k) { this.justDrew = true; this.turn(1); } }
  }
  /* One bar for both: the drawing's time, the pen's way across, the words' time. */
  seek(f) {
    if (this.moving) return; const a = PART[0], b = PART[1]; this.on = false; this.justDrew = true;
    if (f < a) { this.side = 0; this.at = [f / a * END[0], 0]; this.paint(); this.put(0); } else if (f < b) { this.side = 0; this.at = [END[0], 0]; this.paint(); this.crossFrom = this.crossFrom && this.s ? this.crossFrom : (() => { const p = DRAWN[DRAWN.length - 1][1]; return [p[p.length - 4], p[p.length - 3]]; })(); this.put((f - a) / (b - a)); } else { this.side = 1; this.at = [END[0], (f - b) / (1 - b) * END[1]]; this.paint(); this.put(1); }
    this.told();
  }
  let_go() { if (this.s > 0 && this.s < 1) return this.turn(1, true); this.on = !still; }
}
const PART = [.6, .655];


return { WAYS, Piece };
})();
