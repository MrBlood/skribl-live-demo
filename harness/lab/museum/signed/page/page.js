/* The page: signed drawings to touch, a Home to scroll, five more ways, and a screen with the real pages under it. */
{
const $ = (q, r) => (r || document).querySelector(q), $$ = (q, r) => [...(r || document).querySelectorAll(q)];
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, WORDS = 'Turn left where the moss begins. The door is never locked. She hears you on the path and puts the kettle on.';
let dark = false;
const seen = new Set(), eye = new IntersectionObserver((list) => list.forEach((e) => { if (e.isIntersecting) seen.add(e.target); else seen.delete(e.target); }), { threshold: .35 });

/* ---- One of the five: a paper with a drawing and its words ---- */
class Piece {
  /* `o`: left, top, w, h, r, names; `plays`: its drawing draws itself; `typed`: the Pad's, its words half written; `told`: hears of every change */
  constructor(box, way, o) {
    Object.assign(this, { way, W: WAYS[way], told: () => {}, dark, still }, o);
    const W = this.W;
    this.dpr = this.desk ? Math.min(DPR, 2) : DPR; this.cw = Math.round(this.w * this.dpr); this.ch = Math.round(this.h * this.dpr);
    this.s = this.side = 0; this.moving = false; this.painted = [-1, -1]; this.inks = null; this.wait = 0;
    const plays = this.plays = !!this.plays && !this.desk && !this.typed;
    this.at = [plays && !still ? END[0] - 7400 : END[0], still || W.whole ? END[1] : 0]; if (this.typed) this.at[1] = 7100; this.on = plays && !still;
    const e = this.stage = document.createElement('div'); e.className = 'stage way-' + way;
    e.style.cssText = `left:${this.left}px;top:${this.top}px;width:${this.w}px;height:${this.h}px;--r:${this.r}px`; e.innerHTML = W.html(this); box.append(e);
    this.c = [$('.c0', e), $('.c1', e)]; if (W.made) W.made(this);
    [[this.c[0], 'A house on a hill, a tree and a small sun'], [this.c[1], WORDS]].forEach(([c, t]) => { c.setAttribute('role', 'img'); c.setAttribute('aria-label', t); });
    this.paint(); W.set(this, 0); if (W.slide) this.finger();
    e.addEventListener('click', (v) => {
      if (this.held) return;
      const b = v.target.closest('[data-side]');
      if (b) {
        if (W.anywhere && v.clientX) { const r = e.getBoundingClientRect(); this.touch = [(v.clientX - r.left) / r.width * U, (v.clientY - r.top) / r.height * V]; }
        return this.turn(+b.dataset.side);
      }
      if (this.moving || this.typed) return;
      const k = this.side; if (W.whole && k) return this.turn(0);
      if (this.at[k] >= END[k]) { this.at[k] = still ? END[k] : 0; this.on = !still; } else this.on = !this.on;
    });
  }
  paint() {
    [0, 1].forEach((k) => {
      const to = this.at[k], was = this.painted[k]; if (was === to) return; this.painted[k] = to;
      paintSide(this.c[k], k && this.inks || SIDES[k], to, null, to < was ? 0 : Math.max(0, was));
      if (this.typed && k) caret(this.c[1].getContext('2d'), this.inks ? '#c9b8ff' : '#7c5cff');
    });
  }
  put(s) { this.s = s; this.W.set(this, s); }
  turn(to, let_go) {
    this.hinted = true; if (this.stir) { cancelAnimationFrame(this.stir); this.stir = 0; }
    if (this.moving || to === this.side && this.s === to) return;
    const from = this.s, was = this.side, W = this.W, ms = W.ms * Math.max(.3, Math.abs(to - from)), ease = let_go ? sine : W.ease;
    this.on = false; if (W.leave && (from === 0 || from === 1)) W.leave(this);
    const land = () => { this.moving = false; this.side = to; this.paint(); this.put(to); this.told(); this.wait = 0; this.on = !still && !this.typed && (to ? this.at[1] < END[1] : this.plays && this.at[0] < END[0]); };
    this.moving = true; if (to !== was) this.told(to); if (still || from === to) return land();
    let t0 = 0;
    const go = (now) => { if (!this.stage.isConnected) return; t0 = t0 || now; const x = Math.min(1, (now - t0) / ms); if (x < 1) { this.put(from + (to - from) * ease(x)); requestAnimationFrame(go); } else land(); };
    requestAnimationFrame(go);
  }
  /* A finger drawn across: the way goes with it, and settles by itself once it is let go. */
  finger() {
    const e = this.stage, W = this.W; let id = null, x0 = 0, s0 = 0, far = 0, last = 0, v = 0, went = false;
    e.addEventListener('pointerdown', (p) => { if (this.moving) return; id = p.pointerId; x0 = last = p.clientX; s0 = this.stir ? 0 : this.s; far = v = 0; went = false; });
    e.addEventListener('pointermove', (p) => {
      if (p.pointerId !== id) return;
      const d = p.clientX - x0; far = Math.max(far, Math.abs(d)); if (far < 8) return;
      if (this.stir) { cancelAnimationFrame(this.stir); this.stir = 0; this.put(0); }
      if (!e.hasPointerCapture(id)) try { e.setPointerCapture(id); } catch (x) {}
      v = p.clientX - last; last = p.clientX; this.on = false; this.hinted = true;
      const s = clamp(s0 + W.slide.dir * d / (e.getBoundingClientRect().width * W.slide.span));
      if (!went) { if (s === s0) return; if (W.leave) W.leave(this); went = true; }
      this.put(Math.max(.001, Math.min(.999, s)));
    });
    const up = (p) => {
      if (p.pointerId !== id) return; id = null; if (far < 8) return; this.held = true; setTimeout(() => { this.held = false; }, 0);
      if (went) this.turn(Math.abs(v) > 3 ? (v * W.slide.dir > 0 ? 1 : 0) : this.s > .4 ? 1 : 0, true);
    };
    e.addEventListener('pointerup', up); e.addEventListener('pointercancel', up);
  }
  tick(d) {
    const W = this.W; if (W.idle) W.idle(this, d);
    if (!this.typed && !this.desk && !this.side && !this.moving && !this.s && !still && this.at[0] >= END[0]) {
      this.wait += d;
      if (W.drops && !this.dropped && !this.hinted && this.wait > 1100) W.drop(this);
      if (W.gusts && !this.stir && this.wait > (this.blew ? 6200 : 1000)) { this.wait = 0; this.blew = true; W.breath(this); }
    }
    if (!this.on || this.moving) return;
    const k = this.side; this.at[k] = Math.min(END[k], this.at[k] + d * (k && W.pace || 1)); this.paint(); this.told();
    if (this.at[k] >= END[k]) this.on = false;
  }
}

/* ---- Seven, signed ---- */
const named = (id) => id === 'house' ? HOUSE : SEVEN.find((x) => x.id === id), signed = new Map();
function sign(e) {
  if (signed.has(e)) return signed.get(e);
  const p = new Signed(e, named(e.dataset.sign), { w: +e.dataset.w, r: +e.dataset.r || 16, still, late: +e.dataset.late || 0 }); p.el = e; signed.set(e, p); return p;
}
const close_ = new IntersectionObserver((list) => list.forEach((e) => {
  if (e.isIntersecting) sign(e.target); else if (signed.has(e.target) && !signed.get(e.target).side) { signed.get(e.target).stage.remove(); signed.delete(e.target); }
}), { rootMargin: '700px 0px' });
function laySigned() {
  $$('.signs-at').forEach((e) => {
    const d = named(e.dataset.sign), room = Math.min(370, e.parentElement.clientWidth - (innerWidth < 420 ? 0 : 22)), w = d.H > d.W ? Math.round(room * .81) : room; if (+e.dataset.w === w) return;
    e.dataset.w = w; e.textContent = ''; signed.delete(e); e.style.cssText = `position:relative;width:${w}px;height:${Math.round(w * d.H / d.W)}px`; close_.unobserve(e); close_.observe(e); eye.observe(e);
  });
}

/* ---- Home, one after another ---- */
const FEED = ['cat', 'snail', 'house', 'jellyfish', 'skull', 'mirror', 'pug', 'footballer'], AGO = ['2m', '9m', '14m', '31m', '1h', '2h', '3h', '5h'];
function layFeed() {
  const el = $('#feed'), img = `background-image:url(img/home-${dark ? 'dark' : 'light'}.webp)`;
  $$('.slot', el).forEach((s) => { signed.delete(s); eye.unobserve(s); close_.unobserve(s); });
  el.innerHTML = '<div class="roll">' + FEED.map((id, i) => {
    const d = named(id), w = d.H > d.W ? 258 : 314, h = Math.round(w * d.H / d.W), foot = 66 + h;
    return `<article class="post" style="height:${foot + 60}px"><canvas class="face" width="${44 * DPR}" height="${44 * DPR}"></canvas><p class="line1"><b>${d.title}</b><i class="tag" style="${img}"></i></p>`
      + `<p class="who">${FULL[d.who]} · @${d.who.toLowerCase()} · ${AGO[i]} · 2 plays</p><div class="slot" data-sign="${id}" data-w="${w}" data-r="14" data-late="${i * 40}" style="width:${w}px;height:${h}px"></div>`
      + `<i class="acts" style="top:${foot + 5}px;${img}"></i><i class="rule" style="top:${foot + 45}px;${img}"></i></article>`;
  }).join('') + `<div style="height:104px"></div></div><div class="nav" style="${img}"></div>`;
  $$('.post', el).forEach((a, i) => { face($('.face', a), named(FEED[i])); const s = $('.slot', a); close_.observe(s); eye.observe(s); });
}

/* ---- The five, at full size: made as they are come to, put away once they are far behind ---- */
const made = new Map(); let wide = 0;
function make(e) {
  const way = e.dataset.way; if (made.has(way)) return made.get(way);
  const p = new Piece(e, way, { left: 0, top: 8, w: wide, h: Math.round(wide * .75), r: 16, names: ['Skribl', 'Bloob'] }); p.el = e; made.set(way, p); return p;
}
const near_ = new IntersectionObserver((list) => list.forEach((e) => {
  const way = e.target.dataset.way; if (e.isIntersecting) make(e.target); else if (made.has(way) && !made.get(way).side) { e.target.textContent = ''; made.delete(way); }
}), { rootMargin: '900px 0px' });
function lay() {
  const w = Math.min(370, $('.hold').parentElement.clientWidth - (innerWidth < 420 ? 0 : 22)); if (w === wide) return; wide = w; made.clear();
  $$('.hold').forEach((e) => { e.textContent = ''; e.style.cssText = `width:${w}px;height:${Math.round(w * .75) + 20}px`; near_.unobserve(e); near_.observe(e); eye.observe(e); });
}

/* ---- In their places ---- */
const PLACES = {
  home: { left: 72, top: 246, w: 314, h: 236, r: 14, cut: 488, foot: 713, said: 'Going by on Home.' },
  post: { left: 16, top: 142, w: 370, h: 278, r: 16, cut: 424, foot: 645, rail: 436.5, say: 462, plays: true, said: 'On a post, as the drawing finishes drawing itself.' },
  pad: { left: 12, top: 268, w: 378, h: 284, r: 24, typed: true, pad: true, said: 'In the Pad, half way through writing.' },
  desk: { desk: true, left: 272, top: 66, w: 756, h: 567, r: 20, said: 'A post on a computer.' }
};
const S = { way: 'night', place: 'post' }, UP = 22; let there = null;
const BARS = SIDES.map((s, k) => {
  const b = new Array(60).fill(0); for (const [, p] of s) for (let i = 4; i < p.length; i += 4) b[Math.min(59, Math.floor(p[i + 3] / END[k] * 60))] += Math.hypot(p[i] - p[i - 4], p[i + 1] - p[i - 3]);
  const m = Math.max(...b); return b.map((v) => 5 + 8 * Math.sqrt(v / m));
});
function rail(cv, side, f) {
  const c = cv.getContext('2d'), k = cv.width / 300; c.setTransform(k, 0, 0, k, 0, 0); c.clearRect(0, 0, 300, 18); c.save(); c.fillStyle = dark ? '#1a192f' : '#eae5fa'; c.beginPath(); c.roundRect(0, 0, 300, 18, 9); c.fill(); c.clip();
  BARS[side].forEach((h, i) => { c.fillStyle = (i + .5) / 60 <= f ? '#7c5cff' : dark ? '#3d317a' : '#c2b3fc'; c.fillRect(i * 5 + 1, 9 - h / 2, 3, h); }); c.restore();
  c.fillStyle = '#7c5cff'; c.beginPath(); c.roundRect(Math.min(298, f * 300), 1, 2, 16, 1); c.fill();
}
function setPlace() {
  const q = PLACES[S.place], th = dark ? 'dark' : 'light', el = $('#ph'), img = (n) => `background-image:url(img/${n}-${th}.webp)`;
  el.classList.toggle('desk', !!q.desk); $('#try').classList.toggle('desk', !!q.desk);
  if (q.desk) el.innerHTML = `<div class="slab" style="top:0;width:1440px;height:900px;background-size:1440px 900px;${img('desk')}"></div>`;
  else if (q.pad) el.innerHTML = `<div class="slab" style="top:0;height:812px;background-image:url(img/pad-${th}-0.webp)"></div><div class="slab other" style="top:0;height:812px;opacity:0;background-image:url(img/pad-${th}-1.webp)"></div>`;
  else {
    const m = -UP; el.innerHTML = `<div class="slab" style="top:0;height:${q.cut}px;${img(S.place)}"></div><div class="slab" style="top:${q.cut + m}px;height:${q.foot - q.cut}px;${img(S.place)};background-position:0 ${-q.cut}px"></div>`
      + (q.rail ? `<div class="slab other" style="top:${q.say + m}px;height:36px;opacity:0;background:url(img/say-${th}.webp) 0 0/402px 36px"></div><canvas class="rail" style="top:${q.rail + m}px" width="${300 * DPR}" height="${18 * DPR}"></canvas>` : '')
      + `<div class="slab" style="top:${q.foot + m}px;height:${-m}px;${img(S.place)};background-size:402px ${812 * 40}px;background-position:0 ${-(q.foot - 2) * 40}px"></div><div class="slab" style="top:${q.foot}px;height:${812 - q.foot}px;${img(S.place)};background-position:0 ${-q.foot}px"></div>`;
  }
  const other = $('.other', el), bar = $('.rail', el);
  there = new Piece(el, S.way, { left: q.left, top: q.top - (q.pad ? 0 : UP), w: q.w, h: q.h, r: q.r, names: [q.pad ? 'Pad' : 'Skribl', 'Bloob'], plays: q.plays, typed: q.typed, desk: q.desk,
    told(to) { const k = to == null ? this.side : to; if (other) other.style.opacity = k; if (bar) rail(bar, k, this.at[k] / END[k]); } });
  there.el = el; there.told(); eye.observe(el); fit(); $('#told').textContent = q.said;
  $$('#which button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.way === S.way)); $$('#where button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.place === S.place));
}
$('#which').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { S.way = b.dataset.way; setPlace(); } });
$('#where').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { S.place = b.dataset.place; setPlace(); } });

/* ---- Light and dark ---- */
function theme(d) {
  dark = d; document.documentElement.classList.toggle('dark', d); $$('#themes button').forEach((b) => b.setAttribute('aria-pressed', (b.dataset.th === 'dark') === d));
  wide = 0; lay(); setPlace(); layFeed();
}
$('#themes').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) theme(b.dataset.th === 'dark'); });

/* ---- Kept ---- */
const PAGES = ['https://claude.ai/artifact/PrPeL2wDHwhTjNsZRxfKAJ', 'https://claude.ai/artifact/WeAk18sMf8n3VhX3ZSHHRt', 'https://claude.ai/artifact/U8dCsKq4Gvfmk31qyd84BV'];
const KEPT = [['lamp', 'The lamp', 0], ['scroll', 'The scroll', 0], ['panel', 'The small picture', 0], ['label', '1 Label', 1], ['leaf', '2 Leaf', 1], ['violet', '3 Violet', 1], ['opera', '4 Opera', 1], ['seal', '5 Seal', 1], ['note', '6 Note', 1],
  ['panels', '7 Panels', 1], ['words', '8 Words', 1], ['sign', '9 Signature', 2], ['door', '10 Door', 2], ['pen', '11 Pen', 2], ['walk', '12 Walk', 2], ['wash', '13 Wash', 2]];
$('#kept').innerHTML = KEPT.map(([f, n, p]) => `<a href="${PAGES[p]}"><img src="img/kept-${f}.webp" width="360" height="282" loading="lazy" alt=""><span>${n}</span></a>`).join('');

/* ---- Contrast, as painted ---- */
const lum = (h) => { const v = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255).map((x) => x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return ((x + .05) / (y + .05)).toFixed(1); };
$('#nums').innerHTML = '<thead><tr><th>Way</th><th>The thing to touch</th><th>The words</th></tr></thead><tbody>' + [
  ['Signed, dark ink', ratio('#5d3ce0', PAPER), ratio('#1f1b2e', '#e2dbee')], ['Signed, violet ink', ratio('#5d3ce0', PAPER), ratio('#4b2fd0', '#e2dbee')], ['14 Evening', ratio('#6d4cf0', PAPER), ratio('#f8f3ff', '#5a43cc')],
  ['15 Water', 'the drawing itself', ratio('#1f1b2e', PAPER)], ['16 Tide', ratio('#7454f6', PAPER), ratio('#1f1b2e', PAPER)], ['17 Flipbook', 'its corner', ratio('#1f1b2e', PAPER)], ['18 Wind', ratio('#6d4cf0', PAPER), ratio('#1f1b2e', PAPER)],
  ['The tabs', ratio('#4527c4', '#e2d9ff'), ratio('#1f1b2e', PAPER)]
].map((r) => `<tr><th>${r[0]}</th><td class="num">${r[1]}</td><td class="num">${r[2]}</td></tr>`).join('') + '</tbody>';

/* ---- What can be seen goes on ---- */
function fit() {
  const f = $('#feedAt'), t = $('#try'), w = t.clientWidth;
  f.style.setProperty('--fit', innerWidth < 900 ? Math.min(1.08, f.clientWidth / 402) : 1); t.style.setProperty('--fit', PLACES[S.place].desk ? w / 1440 : innerWidth < 900 ? Math.min(1.08, w / 402) : 1);
}
laySigned(); theme(document.documentElement.dataset.theme ? document.documentElement.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches); fit();
addEventListener('resize', () => { lay(); laySigned(); fit(); });
let was = 0;
requestAnimationFrame(function tick(t) { const d = Math.min(100, t - (was || t)); was = t; for (const p of [...made.values(), there, ...signed.values()]) if (p && seen.has(p.el)) p.tick(d); requestAnimationFrame(tick); });
window.MOCK = { get: (way) => make($(`.hold[data-way="${way}"]`)), sign: (id, home) => sign($(`${home ? '#feed .slot' : '.signs-at'}[data-sign="${id}"]`)), get there() { return there; }, S, setPlace, theme };      // (for the checks that press it)
}
