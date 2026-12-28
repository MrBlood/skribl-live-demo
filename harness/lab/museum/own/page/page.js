/* The page: a paper to touch for each way, and a screen with the real pages under it. */
{
const $ = (q, r) => (r || document).querySelector(q), $$ = (q, r) => [...(r || document).querySelectorAll(q)];
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, WORDS = 'Turn left where the moss begins. The door is never locked. She hears you on the path and puts the kettle on.';
let dark = false;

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

/* ---- Each way, at full size ---- */
const made = new Map(); let wide = 0;
const under = (e) => e.dataset.way === 'pen' ? 34 : 0;
function make(e) {
  const way = e.dataset.way; if (made.has(way)) return made.get(way); const h = Math.round(wide * .75); let bar = null;
  const p = new Piece(e, way, { left: 0, top: 8, w: wide, h, r: 16, names: ['Skribl', 'Bloob'], told(to) { if (bar) rail2(bar, this); } }); p.el = e; made.set(way, p);
  if (way === 'pen') { bar = document.createElement('canvas'); bar.className = 'bar2'; bar.width = wide * DPR; bar.height = 18 * DPR; bar.style.cssText = `top:${8 + h + 14}px;width:${wide}px;height:18px`; e.append(bar); seeks(bar, () => p); p.told(); } return p;
}
function lay() {
  const w = Math.min(370, $('.hold').parentElement.clientWidth - (innerWidth < 420 ? 0 : 22)); if (w === wide) return; wide = w; made.clear();
  $$('.hold').forEach((e) => { e.textContent = ''; e.style.cssText = `width:${w}px;height:${8 + Math.round(w * .75) + under(e) + 10}px`; near_.unobserve(e); near_.observe(e); });
}
const near_ = new IntersectionObserver((list) => list.forEach((e) => { const way = e.target.dataset.way; if (e.isIntersecting) make(e.target); else if (made.has(way) && !made.get(way).side) { made.get(way).stage.parentElement.textContent = ''; made.delete(way); } }), { rootMargin: '900px 0px' });
function seeks(cv, who) { let id = null; const at = (e) => { const r = cv.getBoundingClientRect(); return clamp((e.clientX - r.left) / r.width); }; cv.addEventListener('pointerdown', (e) => { id = e.pointerId; try { cv.setPointerCapture(id); } catch (x) {} who().seek(at(e)); }); cv.addEventListener('pointermove', (e) => { if (e.pointerId === id) who().seek(at(e)); }); const up = (e) => { if (e.pointerId === id) { id = null; who().let_go(); } }; cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); }

/* ---- In their places ---- */
const PLACES = {
  home: { left: 72, top: 246, w: 314, h: 236, r: 14, cut: 488, foot: 713, plays: false, said: 'Going by on Home.' },
  post: { left: 16, top: 142, w: 370, h: 278, r: 16, cut: 424, foot: 645, rail: 436.5, say: 462, plays: true, said: 'On a post, as the drawing finishes drawing itself.' },
  pad: { left: 12, top: 268, w: 378, h: 284, r: 24, typed: true, pad: true, said: 'In the Pad, half way through writing.' },
  desk: { desk: true, left: 272, top: 66, w: 756, h: 567, r: 20, said: 'A post on a computer.' }
};
const S = { way: 'sign', place: 'post' }, UP = 22; let there = null;
const BARS = SIDES.map((s, k) => { const b = new Array(60).fill(0); for (const [, p] of s) for (let i = 4; i < p.length; i += 4) b[Math.min(59, Math.floor(p[i + 3] / END[k] * 60))] += Math.hypot(p[i] - p[i - 4], p[i + 1] - p[i - 3]); const m = Math.max(...b); return b.map((v) => 5 + 8 * Math.sqrt(v / m)); });
function pill(c, x, w, bars, f) {
  c.save(); c.fillStyle = dark ? '#1a192f' : '#eae5fa'; c.beginPath(); c.roundRect(x, 0, w, 18, 9); c.fill(); c.clip(); const n = Math.round(w / 5); for (let i = 0; i < n; i++) { const h = bars[Math.floor(i / n * 60)]; c.fillStyle = (i + .5) / n <= f ? '#7c5cff' : dark ? '#3d317a' : '#c2b3fc'; c.fillRect(x + i * 5 + 1, 9 - h / 2, 3, h); } c.restore();
}
const head = (c, x) => { c.fillStyle = '#7c5cff'; c.beginPath(); c.roundRect(x, 1, 2, 16, 1); c.fill(); };
function rail(cv, side, f) { const c = cv.getContext('2d'), k = cv.width / 300; c.setTransform(k, 0, 0, k, 0, 0); c.clearRect(0, 0, 300, 18); pill(c, 0, 300, BARS[side], f); head(c, Math.min(298, f * 300)); }
function rail2(cv, p) {
  const W = cv.clientWidth || 300, c = cv.getContext('2d'), k = cv.width / W, a = PART[0] * W, b = PART[1] * W; c.setTransform(k, 0, 0, k, 0, 0); c.clearRect(0, 0, W, 18); const f0 = p.side || p.s > 0 ? 1 : p.at[0] / END[0], f1 = p.side ? p.at[1] / END[1] : 0; pill(c, 0, a, BARS[0], f0); pill(c, b, W - b, BARS[1], f1);
  c.strokeStyle = p.s > 0 ? '#7c5cff' : dark ? '#3d317a' : '#c2b3fc'; c.lineWidth = 2; c.lineCap = 'round'; c.beginPath(); c.moveTo(a + 4, 9); c.quadraticCurveTo((a + b) / 2, 4, b - 4, 9); c.stroke(); head(c, p.side ? Math.min(W - 2, b + f1 * (W - b)) : p.s > 0 ? mix(a, b, p.s) : Math.max(0, f0 * a - 1));
}
function setPlace() {
  const q = PLACES[S.place], th = dark ? 'dark' : 'light', el = $('#ph'), img = (n) => `background-image:url(img/${n}-${th}.webp)`; el.classList.toggle('desk', !!q.desk); $('#try').classList.toggle('desk', !!q.desk); const pen = S.way === 'pen';
  const at = { left: q.left, top: q.top - (q.pad ? 0 : UP), w: q.w, h: q.h };
  if (q.desk) el.innerHTML = `<div class="slab" style="top:0;width:1440px;height:900px;background-size:1440px 900px;${img('desk')}"></div>`;
  else if (q.pad) el.innerHTML = `<div class="slab" style="top:0;height:812px;background-image:url(img/pad-${th}-0.webp)"></div><div class="slab other" style="top:0;height:812px;opacity:0;background-image:url(img/pad-${th}-1.webp)"></div>`;
  else {
    const m = -UP; el.innerHTML = `<div class="slab" style="top:0;height:${q.cut}px;${img(S.place)}"></div><div class="slab" style="top:${q.cut + m}px;height:${q.foot - q.cut}px;${img(S.place)};background-position:0 ${-q.cut}px"></div>`
      + (q.rail ? `<div class="slab other" style="top:${q.say + m}px;height:36px;opacity:0;background:url(img/say-${th}.webp) 0 0/402px 36px"></div><canvas class="rail" style="top:${q.rail + m}px" width="${300 * DPR}" height="${18 * DPR}"></canvas>` : '')
      + `<div class="slab" style="top:${q.foot + m}px;height:${-m}px;${img(S.place)};background-size:402px ${812 * 40}px;background-position:0 ${-(q.foot - 2) * 40}px"></div><div class="slab" style="top:${q.foot}px;height:${812 - q.foot}px;${img(S.place)};background-position:0 ${-q.foot}px"></div>`;
  }
  const other = $('.other', el), bar = $('.rail', el);
  there = new Piece(el, S.way, { box: true, ...at, r: q.r, names: [q.pad ? 'Pad' : 'Skribl', 'Bloob'], plays: q.plays == null ? false : q.plays, typed: q.typed, desk: q.desk, told(to) { const k = to == null ? this.side : to; if (other) other.style.opacity = k; if (bar) { if (pen) rail2(bar, this); else rail(bar, k, this.at[k] / END[k]); } } });
  there.el = el; there.told(); if (pen && bar) { bar.style.touchAction = 'none'; bar.style.cursor = 'pointer'; seeks(bar, () => there); } eye.observe(el); fit(); $('#told').textContent = pen && S.place === 'post' ? 'On a post, one play bar for both. Slide along it.' : q.said;
  $$('#which button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.way === S.way)); $$('#where button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.place === S.place));
}
$('#which').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { S.way = b.dataset.way; setPlace(); } });
$('#where').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { S.place = b.dataset.place; setPlace(); } });

/* ---- Light and dark ---- */
function theme(d) { dark = d; document.documentElement.classList.toggle('dark', d); $$('#themes button').forEach((b) => b.setAttribute('aria-pressed', (b.dataset.th === 'dark') === d)); wide = 0; lay(); setPlace(); }
$('#themes').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) theme(b.dataset.th === 'dark'); });

/* ---- Kept ---- */
const KEPT = [['lamp', 'The lamp', 0], ['scroll', 'The scroll', 0], ['panel', 'The small picture', 0], ['label', '1 Label', 1], ['leaf', '2 Leaf', 1], ['violet', '3 Violet', 1], ['opera', '4 Opera', 1], ['seal', '5 Seal', 1], ['note', '6 Note', 1], ['panels', '7 Panels', 1], ['words', '8 Words', 1]], PAGES = ['https://claude.ai/artifact/PrPeL2wDHwhTjNsZRxfKAJ', 'https://claude.ai/artifact/WeAk18sMf8n3VhX3ZSHHRt'];
$('#kept').innerHTML = KEPT.map(([f, n, p]) => `<a href="${PAGES[p]}"><img src="img/kept-${f}.webp" width="360" height="282" loading="lazy" alt=""><span>${n}</span></a>`).join('');

/* ---- Contrast, as painted ---- */
const lum = (h) => { const v = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255).map((x) => x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return ((x + .05) / (y + .05)).toFixed(1); };
$('#nums').innerHTML = '<thead><tr><th>Way</th><th>The thing to touch</th><th>The poem</th></tr></thead><tbody>' + [['9 Signature', ratio('#5d3ce0', PAPER), ratio('#1f1b2e', '#e8e1f5')], ['10 Door', ratio('#1f1b2e', '#d6c6ff'), ratio('#1f1b2e', '#f5f1ff')], ['11 Pen', ratio('#6d4cf0', PAPER), ratio('#1f1b2e', '#dcd4f7')], ['12 Walk', ratio('#6d4cf0', '#f7f5fa') + ', dark ' + ratio('#8f75ff', '#0f1218'), ratio('#1f1b2e', PAPER)], ['13 Wash', ratio('#6d4af0', PAPER), ratio('#fffdf8', '#7350f4')], ['The tabs', ratio('#4527c4', '#e2d9ff'), ratio('#1f1b2e', PAPER)]].map((r) => `<tr><th>${r[0]}</th><td class="num">${r[1]}</td><td class="num">${r[2]}</td></tr>`).join('') + '</tbody>';

/* ---- What can be seen goes on ---- */
const seen = new Set(), eye = new IntersectionObserver((list) => list.forEach((e) => { if (e.isIntersecting) seen.add(e.target); else seen.delete(e.target); }), { threshold: .35 });
$$('.hold').forEach((e) => eye.observe(e));
function fit() { const t = $('#try'), w = t.clientWidth; t.style.setProperty('--fit', PLACES[S.place].desk ? w / 1440 : innerWidth < 900 ? Math.min(1.08, w / 402) : 1); }
theme(document.documentElement.dataset.theme ? document.documentElement.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches);
addEventListener('resize', () => { lay(); fit(); });
let was = 0; requestAnimationFrame(function tick(t) { const d = Math.min(100, t - (was || t)); was = t; for (const p of [...made.values(), there]) if (p && seen.has(p.el)) p.tick(d); requestAnimationFrame(tick); });
window.MOCK = { get: (way) => make($(`.hold[data-way="${way}"]`)), get there() { return there; }, S, setPlace, theme };      // (for the checks that press it)
}
