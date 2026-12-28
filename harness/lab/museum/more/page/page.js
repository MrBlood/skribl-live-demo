/* The page: a paper to press for each way, and a screen with the real pages under it. */
{
const $ = (q, r) => (r || document).querySelector(q), $$ = (q, r) => [...(r || document).querySelectorAll(q)];
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
let dark = false;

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

/* ---- Each way, at full size: made as it is come to, put away once it is far behind ---- */
const made = new Map();
let wide = 0;
const more = (way, w) => { const m = WAYS[way].more; return typeof m === 'function' ? m(w) : m; };
function make(e) {
  const way = e.dataset.way; if (made.has(way)) return made.get(way); const W = WAYS[way], h = Math.round(wide * .75), over = way === 'words' ? 36 : W.up > 0 ? 8 : 32;
  const p = new Piece(e, way, { left: 0, top: over, w: wide, h, r: 16, names: ['Skribl', 'Bloob'] }); p.el = e; made.set(way, p); return p;
}
function lay() {
  const w = Math.min(370, $('.hold').parentElement.clientWidth - (innerWidth < 420 ? 0 : 22)); if (w === wide) return; wide = w; made.clear();
  $$('.hold').forEach((e) => { const W = WAYS[e.dataset.way], h = Math.round(w * .75), over = e.dataset.way === 'words' ? 36 : W.up > 0 ? 8 : 32, under = W.up > 0 ? Math.max(0, more(e.dataset.way, w) + 22) : 0; e.textContent = ''; e.style.cssText = `width:${w}px;height:${over + h + under + 10}px`; near.unobserve(e); near.observe(e); });
}
const near = new IntersectionObserver((list) => list.forEach((e) => { const way = e.target.dataset.way; if (e.isIntersecting) make(e.target); else if (made.has(way) && !made.get(way).side) { made.get(way).stage.remove(); made.delete(way); } }), { rootMargin: '900px 0px' });

/* ---- In their places ---- */
const PLACES = {
  home: { left: 72, top: 246, w: 314, h: 236, r: 14, cut: 488, foot: 713, plays: false, said: 'Going by on Home.' },
  post: { left: 16, top: 142, w: 370, h: 278, r: 16, cut: 424, foot: 645, rail: 436.5, say: 462, plays: true, said: 'On a post. The play bar is the drawing’s first, then the words’.' },
  pad: { left: 12, top: 268, w: 378, h: 284, r: 24, typed: true, pad: true, said: 'In the Pad, half way through writing.' },
  desk: { desk: true, left: 272, top: 66, w: 756, h: 567, r: 20, said: 'A post on a computer.' }
};
const S = { way: 'violet', place: 'post' };
let there = null;
const BARS = SIDES.map((s, k) => { const b = new Array(60).fill(0); for (const [, p] of s) for (let i = 4; i < p.length; i += 4) b[Math.min(59, Math.floor(p[i + 3] / END[k] * 60))] += Math.hypot(p[i] - p[i - 4], p[i + 1] - p[i - 3]); const m = Math.max(...b); return b.map((v) => 5 + 8 * Math.sqrt(v / m)); });
function rail(cv, side, f) {
  const c = cv.getContext('2d'), k = cv.width / 300; c.setTransform(k, 0, 0, k, 0, 0); c.clearRect(0, 0, 300, 18); c.fillStyle = dark ? '#1a192f' : '#eae5fa'; c.beginPath(); c.roundRect(0, 0, 300, 18, 9); c.fill(); c.save(); c.clip();
  BARS[side].forEach((h, i) => { c.fillStyle = (i + .5) / 60 <= f ? '#7c5cff' : dark ? '#3d317a' : '#c2b3fc'; c.fillRect(i * 5 + 1, 9 - h / 2, 3, h); }); c.restore();
  c.fillStyle = '#7c5cff'; c.beginPath(); c.roundRect(Math.min(298, f * 300), 1, 2, 16, 1); c.fill();
}
function setPlace() {
  const q = PLACES[S.place], W = WAYS[S.way], th = dark ? 'dark' : 'light', el = $('#ph'), img = (n) => `background-image:url(img/${n}-${th}.webp)`; el.classList.toggle('desk', !!q.desk); $('#try').classList.toggle('desk', !!q.desk);
  let at = { left: q.left, top: q.top - (q.pad ? 0 : W.up), w: q.w, h: q.h };
  if (q.desk) { if (S.way === 'opera') at = { left: 312, top: 44, w: 676, h: 507 }; el.innerHTML = `<div class="sl" style="top:0;width:1440px;height:900px;background-size:1440px 900px;${img('desk')}"></div>`; }
  else if (q.pad) el.innerHTML = `<div class="sl" style="top:0;height:812px;${img('pad')};background-image:url(img/pad-${th}-0.webp)"></div><div class="sl other" style="top:0;height:812px;opacity:0;background-image:url(img/pad-${th}-1.webp)"></div>`;
  else {
    const m = more(S.way, q.w);
    el.innerHTML = `<div class="sl" style="top:0;height:${q.cut}px;${img(S.place)}"></div><div class="sl" style="top:${q.cut + m}px;height:${q.foot - q.cut - Math.max(0, m)}px;${img(S.place)};background-position:0 ${-q.cut}px"></div>`
      + (q.rail ? `<div class="sl other" style="top:${q.say + m}px;height:36px;opacity:0;background:url(img/say-${th}.webp) 0 0/402px 36px"></div><canvas class="rail" style="top:${q.rail + m}px" width="${300 * DPR}" height="${18 * DPR}"></canvas>` : '')
      + (m < 0 ? `<div class="sl" style="top:${q.foot + m}px;height:${-m}px;${img(S.place)};background-size:402px ${812 * 40}px;background-position:0 ${-(q.foot - 2) * 40}px"></div>` : '')      // (what comes up from under the bar)
      + `<div class="sl" style="top:${q.foot}px;height:${812 - q.foot}px;${img(S.place)};background-position:0 ${-q.foot}px"></div>`;
  }
  const other = $('.other', el), bar = $('.rail', el);
  there = new Piece(el, S.way, { ...at, r: q.r, names: [q.pad ? 'Pad' : 'Skribl', 'Bloob'], plays: q.plays, typed: q.typed, desk: q.desk, told(to) {
    const k = to == null ? this.side : to; if (other) other.style.opacity = k; if (bar) rail(bar, k, this.at[k] / END[k]);
  } });
  there.el = el; there.told(); eye.observe(el); fit(); $('#told').textContent = q.said;
  $$('#which button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.way === S.way)); $$('#where button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.place === S.place));
}
$('#which').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { S.way = b.dataset.way; setPlace(); } });
$('#where').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { S.place = b.dataset.place; setPlace(); } });

/* ---- Light and dark ---- */
function theme(d) { dark = d; document.documentElement.classList.toggle('dark', d); $$('#themes button').forEach((b) => b.setAttribute('aria-pressed', (b.dataset.th === 'dark') === d)); wide = 0; lay(); setPlace(); }
$('#themes').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) theme(b.dataset.th === 'dark'); });

/* ---- Contrast, as painted: the word to press, and the poem where it crosses the drawing ---- */
const lum = (h) => { const v = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255).map((x) => x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return ((x + .05) / (y + .05)).toFixed(1); };
const INK = '#1f1b2e', WALL = ['#f7f5fa', '#0f1218'], GO = ['#4c31c4', '#c1b2ff'], both = (a, b) => [ratio(a, b), ratio(a, b)], wall = WALL.map((w, i) => ratio(GO[i], w));
$('#nums').innerHTML = '<thead><tr><th>Way</th><th>To press, light</th><th>To press, dark</th><th>The poem</th></tr></thead><tbody>' + [
  ['1 Label', ...both('#4527c4', '#fffefb'), ratio(INK, '#dcd4f7')], ['2 Leaf', ratio(GO[0], '#fffeff'), ratio(GO[1], '#262046'), ratio(INK, '#d3caf3')], ['3 Violet', ...wall, ratio('#f7f3ff', '#6a55c8')],
  ['4 Opera', ...both(INK, '#f6f2ea'), ratio(INK, '#dcd4f7')], ['5 Seal', ...both('#ffffff', '#6d4cf0'), ratio(INK, '#f6f2ea')], ['6 Note', ...both('#4527c4', '#e6dcff'), ratio(INK, '#f9f6ff')],
  ['7 Panels', ...wall, ratio(INK, '#f6f2ea')], ['8 Words', ...wall, ratio(INK, '#dcd4f7')], ['Now', ...both('#4527c4', '#e2d9ff'), ratio(INK, '#f6f2ea')]
].map((r) => `<tr><th>${r[0]}</th>${r.slice(1).map((v) => `<td class="num">${v}</td>`).join('')}</tr>`).join('') + '</tbody>';

/* ---- What can be seen goes on ---- */
const seen = new Set(), eye = new IntersectionObserver((list) => list.forEach((e) => { if (e.isIntersecting) seen.add(e.target); else seen.delete(e.target); }));
$$('.hold').forEach((e) => eye.observe(e));
function fit() { const t = $('#try'), w = t.clientWidth; t.style.setProperty('--fit', PLACES[S.place].desk ? w / 1440 : innerWidth < 900 ? Math.min(1.08, w / 402) : 1); }
theme(document.documentElement.dataset.theme ? document.documentElement.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches);
addEventListener('resize', () => { lay(); fit(); });
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { wide = 0; lay(); });
let was = 0; requestAnimationFrame(function tick(t) { const d = Math.min(100, t - (was || t)); was = t; for (const p of [...made.values(), there]) if (p && seen.has(p.el)) p.tick(d); requestAnimationFrame(tick); });
window.MOCK = { get: (way) => make($(`.hold[data-way="${way}"]`)), get there() { return there; }, S, setPlace, theme };      // (for the checks that press it)
}
