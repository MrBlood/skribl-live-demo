/* The page: a paper to press for each way, and a phone with the real pages under it. */
{
const $ = (q, r) => (r || document).querySelector(q), $$ = (q, r) => [...(r || document).querySelectorAll(q)];
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, SIDES = [DRAWN, WRITTEN], END = SIDES.map(endOf);
const EASE = {
  now: (x) => (1 - (1 + 7.5 * x) * Math.exp(-7.5 * x)) / (1 - 8.5 * Math.exp(-7.5)),
  panel: (x) => (1 - (1 + 7.5 * x) * Math.exp(-7.5 * x)) / (1 - 8.5 * Math.exp(-7.5)),
  scroll: (x) => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2,
  light: (x) => x * x * (3 - 2 * x)
};
let dark = false;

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
      if (this.W.drawn) this.W.drawn(this, k, to);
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
      h.addEventListener('pointerdown', (e) => { if (this.moving) return; id = e.pointerId; x0 = last = e.clientX; s0 = this.s; moved = v = 0; this.on = false; h.setPointerCapture(id); });
      h.addEventListener('pointermove', (e) => { if (e.pointerId !== id) return; const d = e.clientX - x0; moved = Math.max(moved, Math.abs(d)); v = e.clientX - last; last = e.clientX; if (moved > 5) this.put(clamp(s0 - d / k())); });
      const up = (e) => { if (e.pointerId !== id) return; id = null; this.pulled = true; setTimeout(() => { this.pulled = false; }, 0); if (moved <= 5) return this.turn(this.side ? 0 : 1); const to = Math.abs(v) > 3 ? (v < 0 ? 1 : 0) : this.s > .5 ? 1 : 0; if (this.s === to) { this.side = to; this.told(); this.on = !still && to && this.at[1] < END[1]; } else this.turn(to); };
      h.addEventListener('pointerup', up); h.addEventListener('pointercancel', up);
    });
  }
  tick(d) { if (!this.on || this.moving) return; const k = this.side; this.at[k] = Math.min(END[k], this.at[k] + d); this.paint(); this.told(); if (this.at[k] >= END[k]) this.on = false; }
}

/* ---- Each way, at full size ---- */
let pieces = [];
function lay() {
  const wide = Math.min(370, $('.hold').parentElement.clientWidth - (innerWidth < 420 ? 0 : 28)), h = Math.round(wide * .75);
  if (lay.wide === wide) return; lay.wide = wide; pieces = [];
  $$('.hold').forEach((e) => {
    const W = WAYS[e.dataset.way], over = W.up ? 12 : 38, under = W.up ? W.small + W.gap : 0; e.textContent = '';
    e.style.cssText = `width:${wide}px;height:${over + h + under + 8}px`;
    const p = new Piece(e, e.dataset.way, { left: 0, top: over, w: wide, h, r: 16, names: ['Skribl', 'Bloob'] }); p.el = e; pieces.push(p); eye.observe(e);
  });
}

/* ---- The phone ---- */
const PLACES = { home: { left: 72, top: 246, w: 314, h: 236, r: 14, cut: 488, foot: 713 }, post: { left: 16, top: 142, w: 370, h: 278, r: 16, cut: 424, foot: 645, rail: 436.5, say: 462, plays: true }, pad: { left: 12, top: 268, w: 378, h: 284, r: 24, typed: true, pad: true } };
const TOLD = {
  light: { home: 'On Home the lamp marks a drawing that has words. Nothing lies on the drawing.', post: 'On a post, the words write themselves over the drawing, and the play bar is theirs.', pad: 'In the Pad, you write with your drawing faint behind your words.' },
  scroll: { home: 'On Home, the silk says there’s more paper rolled up.', post: 'On a post, the paper rolls on and the words write themselves.', pad: 'In the Pad, the tools change as the paper rolls on.' },
  panel: { home: 'On Home, everyone reads your first line as they go by.', post: 'On a post, the rest is written once it opens.', pad: 'In the Pad, the line under your paper is where you write.' },
  now: { home: 'The tabs on Home.', post: 'The tabs on a post.', pad: 'The tabs in the Pad.' }
};
const S = { way: 'light', place: 'post' };
let phone = null;
const BARS = SIDES.map((s, k) => { const b = new Array(60).fill(0); for (const [, p] of s) for (let i = 4; i < p.length; i += 4) b[Math.min(59, Math.floor(p[i + 3] / END[k] * 60))] += Math.hypot(p[i] - p[i - 4], p[i + 1] - p[i - 3]); const m = Math.max(...b); return b.map((v) => 5 + 8 * Math.sqrt(v / m)); });
function rail(cv, side, f) {
  const c = cv.getContext('2d'), k = cv.width / 300; c.setTransform(k, 0, 0, k, 0, 0); c.clearRect(0, 0, 300, 18); c.fillStyle = dark ? '#1a192f' : '#eae5fa'; c.beginPath(); c.roundRect(0, 0, 300, 18, 9); c.fill(); c.save(); c.clip();
  BARS[side].forEach((h, i) => { c.fillStyle = (i + .5) / 60 <= f ? '#7c5cff' : dark ? '#3d317a' : '#c2b3fc'; c.fillRect(i * 5 + 1, 9 - h / 2, 3, h); }); c.restore();
  c.fillStyle = '#7c5cff'; c.beginPath(); c.roundRect(Math.min(298, f * 300), 1, 2, 16, 1); c.fill();
}
function setPhone() {
  const q = PLACES[S.place], W = WAYS[S.way], th = dark ? 'dark' : 'light', el = $('#ph'), up = q.pad ? (S.way === 'panel' ? 24 : 0) : W.up, more = q.pad ? 0 : W.more, img = (n) => `background-image:url(img/${n}-${th}.webp)`;
  el.innerHTML = q.pad ? `<div class="sl" style="top:0;height:812px;background-image:url(img/pad-${th}-0.webp)"></div><div class="sl other" style="top:0;height:812px;opacity:0;background-image:url(img/pad-${th}-1.webp)"></div>`
    : `<div class="sl" style="top:0;height:${q.cut}px;${img(S.place)}"></div><div class="sl" style="top:${q.cut + more}px;height:${q.foot - q.cut}px;${img(S.place)};background-position:0 ${-q.cut}px"></div>`
      + (q.rail ? `<div class="sl other" style="top:${q.say + more}px;height:36px;opacity:0;background:url(img/say-${th}.webp) 0 0/402px 36px"></div><canvas class="rail" style="top:${q.rail + more}px" width="${300 * DPR}" height="${18 * DPR}"></canvas>` : '')
      + `<div class="sl" style="top:${q.foot}px;height:${812 - q.foot}px;${img(S.place)};background-position:0 ${-q.foot}px"></div>`;
  // (In the Pad the scroll needs a little room each side for its rolls.)
  const at = q.pad && S.way === 'scroll' ? { left: 18, top: 272, w: 366, h: 276 } : { left: q.left, top: q.top - up, w: q.w, h: q.h };
  const other = $('.other', el), bar = $('.rail', el);
  phone = new Piece(el, S.way, { ...at, r: q.r, names: [q.pad ? 'Pad' : 'Skribl', 'Bloob'], plays: q.plays, typed: q.typed, told(to) {
    const k = to == null ? this.side : to; if (other) other.style.opacity = k; if (bar) rail(bar, k, this.at[k] / END[k]);
  } });
  phone.el = el; phone.told(); eye.observe(el);
  $('#told').textContent = TOLD[S.way][S.place];
  $$('#which button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.way === S.way)); $$('#where button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.place === S.place));
}
$('#which').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { S.way = b.dataset.way; setPhone(); } });
$('#where').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { S.place = b.dataset.place; setPhone(); } });

/* ---- Light and dark ---- */
function theme(d) { dark = d; document.documentElement.classList.toggle('dark', d); $$('#themes button').forEach((b) => b.setAttribute('aria-pressed', (b.dataset.th === 'dark') === d)); setPhone(); desks(); }
$('#themes').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) theme(b.dataset.th === 'dark'); });

/* ---- A computer ---- */
const DESKS = [['light-0', 'Held to the light, on a post: the drawing', 'A post on a computer, a brass lamp over its drawing'], ['light-1', 'The same post, on Bloob', 'The poem over the faint drawing'], ['scroll-0', 'The scroll', 'A post on a computer, its drawing on a silk scroll'], ['panel-0', 'The small picture', 'A post on a computer, the first line under its drawing']];
function desks() { const th = dark ? 'dark' : 'light'; $('#desks').innerHTML = DESKS.map(([n, cap, alt]) => `<figure><img src="img/desk-${n}-${th}.webp" width="1440" height="900" loading="lazy" alt="${alt}"><figcaption>${cap}</figcaption></figure>`).join(''); }

/* ---- Contrast, as painted ---- */
const lum = (h) => { const v = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255).map((x) => x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return ((x + .05) / (y + .05)).toFixed(1) + ' : 1'; };
$('#nums').innerHTML = '<thead><tr><th>Word on its ground</th><th>Light</th><th>Dark</th></tr></thead>' + [
  ['Now, the tab you’re on', ratio('#1f1b2e', '#f6f2ea'), ratio('#1f1b2e', '#f6f2ea')], ['Now, the tab to press', ratio('#4527c4', '#e2d9ff'), ratio('#4527c4', '#e2d9ff')],
  ['New, the name you’re on', ratio('#1f1b2e', '#f7f5fa'), ratio('#eef1f6', '#0f1218')], ['New, the name to press', ratio('#4c31c4', '#f7f5fa'), ratio('#c1b2ff', '#0f1218')],
  ['The poem over the faint drawing', ratio('#1f1b2e', '#dcd4f7'), ratio('#1f1b2e', '#dcd4f7')]
].map((r) => `<tr><td>${r[0]}</td><td>${r[1]}</td><td>${r[2]}</td></tr>`).join('');

/* ---- What can be seen goes on ---- */
const seen = new Set(), eye = new IntersectionObserver((list) => list.forEach((e) => { if (e.isIntersecting) seen.add(e.target); else seen.delete(e.target); }));
const fit = () => { const t = $('#try'), w = t.clientWidth; t.style.setProperty('--fit', innerWidth < 900 ? Math.min(1.08, w / 402) : 1); };
lay(); theme(document.documentElement.dataset.theme ? document.documentElement.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches); fit();
addEventListener('resize', () => { lay(); fit(); });
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { lay.wide = 0; lay(); });
let was = 0; requestAnimationFrame(function tick(t) { const d = Math.min(100, t - (was || t)); was = t; for (const p of pieces.concat(phone)) if (seen.has(p.el)) p.tick(d); requestAnimationFrame(tick); });
window.MOCK = { get pieces() { return pieces; }, get phone() { return phone; }, S, setPhone, theme };      // (for the checks that press it)
}
