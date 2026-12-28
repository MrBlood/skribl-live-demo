/* A LEAF: any drawing, or a flip's pages, with its words and its maker's name. The name is the way from the one to the other, whatever way they arrive. */
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, nameInk = (ground) => isDark(ground) ? '#d3c5ff' : '#5d3ce0';
const penLine = (c, x, y, wide, k) => { const U = SIGN.under, f = wide / 242, n = Math.max(1, Math.round(k * (U.length - 1))); for (let i = 1; i <= n; i++) { const a = U[i - 1], b = U[i]; c.lineWidth = Math.max(3.4, (a[2] + b[2]) / 2 * .8); c.beginPath(); c.moveTo(x + a[0] * f, y + a[1]); c.lineTo(x + b[0] * f, y + b[1]); c.stroke(); } };
/* A name, small and a little aslant, and the pen's own stroke under it. `k`: how much of it is written; `u`: how much of the stroke. */
function drawName(e, N, z, col, k = 1, u = 1) {
  const c = e.getContext('2d'), w = e.width / DPR, h = e.height / DPR, m = N.wide / 2; c.setTransform(DPR, 0, 0, DPR, 0, 0); c.clearRect(0, 0, w, h); c.translate(w / 2, h / 2 - 1); c.rotate(N.slant == null ? -.1 : N.slant); c.scale(z, z); c.lineCap = c.lineJoin = 'round'; c.strokeStyle = c.fillStyle = col;
  let all = 0; if (k < 1) for (const s of N.s) all += s.length; let left = k < 1 ? k * all : Infinity;
  for (const s of N.s) { if (left <= 0) break; if (s.length < 3) { c.beginPath(); c.arc(s[0][0] - m, s[0][1] + 30, 4.6, 0, 7); c.fill(); left -= s.length; continue; } for (let i = 1; i < s.length && i < left; i++) { c.lineWidth = s[i][2] || 5.6 + 2.6 * Math.sin(Math.PI * i / s.length); c.beginPath(); c.moveTo(s[i - 1][0] - m, s[i - 1][1] + 30); c.lineTo(s[i][0] - m, s[i][1] + 30); c.stroke(); } left -= s.length; }
  if (u > 0) penLine(c, 0, 0, N.wide, u);
}

class Leaf {
  /* `o`: w, left, top, r; `pad`: it lies in an editor, where a finger draws and only the name goes over; `nameless`; `told(side)`: hears where it is going */
  constructor(box, d, o) {
    Object.assign(this, { d, side: 0, s: 0, moving: false, on: false, wait: 0, painted: -1, pg: 0, pt: 0, plain: false, hinted: false, r: 16, left: 0, top: 0, told: () => {} }, o); this.h = this.h || Math.round(this.w * d.H / d.W); this.end = d.pages ? 0 : endOf(d.drawn); this.at = this.end;
    const W = this.cw = Math.round(this.w * DPR), H = this.ch = Math.round(this.h * DPR), e = this.stage = document.createElement('div'); e.className = 'stage' + (this.pad ? '' : ' signs'); e.style.cssText = `left:${this.left}px;top:${this.top}px;width:${this.w}px;height:${this.h}px;--r:${this.r}px`;
    e.innerHTML = `<div class="paper${isDark(d.ground) ? ' night' : ''}" style="background:${d.ground}">${d.paint ? `<img class="paint" src="${d.paint}" alt="">` : ''}<canvas class="trace" width="${W}" height="${H}"></canvas><canvas class="base" width="${W}" height="${H}"></canvas><canvas class="fly" width="1" height="1"></canvas></div><button type="button" class="signed"><canvas class="sig"></canvas><canvas class="sig"></canvas></button>`; box.append(e);
    this.trace = $1(e, '.trace'); this.base = $1(e, '.base'); this.fly = $1(e, '.fly'); this.btn = $1(e, '.signed'); this.paint_ = $1(e, '.paint'); this.sigs = [...e.querySelectorAll('.sig')]; if (this.way().margin) { const m = this.way().margin; this.over = document.createElement('canvas'); this.over.className = 'beyond'; this.over.width = this.over.height = 1; this.over.style.cssText = `left:${-m}px;top:${-m}px;width:${this.w + 2 * m}px;height:${this.h + 2 * m}px`; e.insertBefore(this.over, this.btn); } this.trace.base = this.base.base = this.fly.base = d.W; this.base.setAttribute('role', 'img'); this.tracing(); this.named(); this.rest(); if (!this.pad) this.finger();
    if (!this.pad) e.addEventListener('click', (v) => { if (this.held) return; if (v.target.closest('.signed')) return this.turn(this.side ? 0 : 1); if (this.moving || d.pages) return this.side && !this.moving ? this.turn(0) : 0; if (this.side) return this.turn(0); this.hinted = true; if (this.at >= this.end) { this.at = still ? this.end : 0; this.on = !still; } else this.on = !this.on; this.draw(); });
  }
  pic() { return this.d.pages ? this.d.pages[this.pg] : this.d.drawn; }
  upto() { return this.d.pages ? Infinity : this.at; }
  way() { return ARRIVE[this.d.way]; }
  tracing() { const g = this.d.ground; paintSide(this.trace, this.pic().map(([c, p]) => [pale(c, g), p]), Infinity, null, 0); }
  /* The name, in its corner or where its maker put it; not there at all while there are no words. */
  named(k, u) {
    const N = this.d.name, b = this.btn, there = !!(N && this.d.words.length && !this.nameless); b.hidden = !there; if (!there) return; const z = this.z = (this.w < 330 ? .2 : .225) * (N.wide > 250 ? .92 : 1), w = Math.round(N.wide * z + 14), h = 44, at = this.d.place;
    b.style.cssText = `width:${w}px;height:${h}px;` + (at ? `left:${Math.round(clamp(at[0] - w / 2 / this.w) * this.w)}px;top:${Math.round(clamp(at[1] - h / 2 / this.h) * this.h)}px` : 'right:8px;bottom:4px');
    if (this.way().beam && !this.pad) b.style.touchAction = 'none'; this.sigs.forEach((e, i) => { if (e.width !== w * DPR) { e.width = w * DPR; e.height = h * DPR; } drawName(e, N, z, i ? '#efe9ff' : nameInk(this.d.ground), k, u); });
  }
  signIn(ms = 900) { this.named(0, 0); if (still) return this.named(); const id = this.signing = {}; let t0 = 0; const go = (now) => { if (this.signing !== id || !this.stage.isConnected) return; t0 = t0 || now; const x = (now - t0) / ms; this.named(Math.min(1, x), clamp((x - 1) * 3.2)); if (x < 1.33) requestAnimationFrame(go); else { this.named(); this.signing = null; } }; requestAnimationFrame(go); }
  lit(v) { this.sigs[0].style.opacity = 1 - v; this.sigs[1].style.opacity = v; }
  /* A way that reaches past the paper's edge has a canvas of its own, with room around it. */
  wideCtx() { const m = this.way().margin * DPR, c = this.over.getContext('2d'), k = this.cw / this.d.W; if (this.over.width < 9) { this.over.width = this.cw + 2 * m; this.over.height = this.ch + 2 * m; } c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.clearRect(0, 0, this.over.width, this.over.height); c.setTransform(k, 0, 0, k, m, m); this.v.edge = m; return c; }
  ctx(e) { const c = e.getContext('2d'), k = this.cw / this.d.W; c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.clearRect(0, 0, this.cw, this.ch); c.setTransform(k, 0, 0, k, 0, 0); return c; }
  rest() {
    const A = this.way(); this.base.style.visibility = 'visible'; this.base.style.opacity = 1; if (this.over) this.over.width = this.over.height = 1; if (this.v) this.v.edge = 0; this.fly.width = this.fly.height = 1; this.fly.style.opacity = 1; this.painted = -1; this.trace.style.opacity = this.side && !this.bare && (this.plain || A.traced) ? 1 : 0; this.draw(); this.lit(this.side && !this.plain ? A.lit(1, false, this.v) : 0);
    this.btn.setAttribute('aria-label', this.side && !this.plain ? `${this.d.who}. Skribl, the drawing` : `${this.d.who}. Bloob, its words`); this.base.setAttribute('aria-label', this.side ? this.d.text : this.d.title);
  }
  draw() {
    if (this.side) { const c = this.ctx(this.base), A = this.way(); if (this.plain) (this.writing || (() => lines(c, this.d.words, Infinity)))(c); else { this.v = this.v || this.view(); (A.still || ((x, v) => A.draw(x, v, 1)))(c, this.v); } }
    else { const to = this.upto(); paintSide(this.base, this.pic(), to, null, this.d.pages || to < this.painted ? 0 : Math.max(0, this.painted)); this.painted = to; }
    if (this.paint_) this.paint_.style.opacity = this.side ? (this.plain ? .15 : this.way().under(1, false)) : part(this.at, 0, this.end * .62);
  }
  view() { const d = this.d, v = { W: d.W, H: d.H, drawn: this.pic(), at: this.side ? Infinity : this.upto(), words: d.words, ink: d.ink, ground: d.ground, base: d.base, wide: d.wide, left: d.left, cap: d.cap, pitch: d.pitch, back: this.side === 1, px: d.W / this.w, night: d.night }; washRows(v); const b = this.btn, k = this.w / d.W; v.touch = b.hidden ? [d.W - 40, d.H - 30] : [(b.offsetLeft + b.offsetWidth / 2) / k, (b.offsetTop + b.offsetHeight / 2) / k]; let gone = 0; if (!b.hidden) for (const q of v.path) { gone += q.x1 - q.x0 + 60; if ((q.y + v.high / 2) * k > b.offsetTop + 6 && (q.y - v.high / 2) * k < b.offsetTop + 38 && q.x1 * k > b.offsetLeft + 8 && q.x0 * k < b.offsetLeft + b.offsetWidth) { v.over = Math.max(.1, gone / v.long); break; } } return v; }
  leave() { if (this.d.pages && !this.side) this.tracing(); this.v = this.view(); if (this.side) this.at = this.end; this.fly.width = this.cw; this.fly.height = this.ch; }
  put(s) {
    this.s = s; if (s <= 0 || s >= 1) { this.side = s >= 1 ? 1 : 0; return this.rest(); } const A = this.way(); this.base.style.visibility = 'hidden'; this.trace.style.opacity = A.trace(s); if (this.paint_) this.paint_.style.opacity = A.under(s, this.v.back); A.draw(A.margin ? this.wideCtx() : this.ctx(this.fly), this.v, s); this.lit(A.lit(s, this.v.back, this.v));
  }
  quiet() { if (this.stir) { cancelAnimationFrame(this.stir); this.stir = 0; this.put(0); } }
  /* By the name, or a finger: what everybody sees. */
  turn(to, let_go, then) {
    this.hinted = true; this.quiet(); if (this.moving || to === this.side && this.s === to || !this.d.words.length) return; this.on = false; if (this.s === 0 || this.s === 1) this.leave(); this.told(to);
    const A = this.way(), from = this.s, ms = A.ms * (to ? 1 : A.back || 1) * Math.max(.3, Math.abs(to - from)), ease = let_go ? sine : A.ease, land = () => { this.moving = false; this.put(to); this.on = !to && !this.pad && this.at < this.end; if (then) then(); }; if (still || from === to) return land();
    this.moving = true; let t0 = 0; const go = (now) => { if (!this.stage.isConnected) return; t0 = t0 || now; const x = Math.min(1, (now - t0) / ms); if (x < 1) { this.put(Math.max(.0005, Math.min(.9995, from + (to - from) * ease(x)))); requestAnimationFrame(go); } else land(); }; requestAnimationFrame(go);
  }
  /* By a word at the top, in an editor: quick and quiet. The drawing goes pale under the words, or comes back; nothing is taken off it. `glide`: the tabs' own way. */
  quick(to, plain, then, glide) {
    if (this.moving) return; const done = () => { this.moving = false; this.side = this.s = to; this.plain = plain; this.v = null; this.base.style.transform = this.fly.style.transform = ''; this.rest(); if (then) then(); }; if (still) return done();
    this.moving = true; this.fly.width = this.cw; this.fly.height = this.ch; const c = this.ctx(this.fly); if (to) (this.writing && plain ? this.writing : (x) => lines(x, this.d.words, Infinity))(c); else lines(c, this.pic(), this.upto()); const t = +this.trace.style.opacity, lit = +this.sigs[1].style.opacity || 0; let t0 = 0; if (glide) this.fly.style.transform = `translateX(${(to ? 1 : -1) * 104}%)`; else this.fly.style.opacity = 0;      // (its first step at once: laid down now and faded from the next frame on, both sides stood there for one frame)
    const go = (now) => { if (!this.stage.isConnected) return; t0 = t0 || now; const x = Math.min(1, (now - t0) / (glide ? 480 : 260)), q = glide ? 1 - (1 - x) ** 3 : smooth(x), w = (to ? 1 : -1) * 104; if (glide) { this.trace.style.opacity = 0; this.base.style.transform = `translateX(${(-q * w).toFixed(2)}%)`; this.fly.style.transform = `translateX(${((1 - q) * w).toFixed(2)}%)`; } else { this.base.style.opacity = 1 - q; this.fly.style.opacity = q; this.trace.style.opacity = mix(t, to ? 1 : 0, q); this.lit(lit * (1 - q)); } if (x < 1) requestAnimationFrame(go); else done(); }; requestAnimationFrame(go);
  }
  finger() {
    const e = this.stage; let id = null, x0 = 0, s0 = 0, far = 0, last = 0, v = 0, went = false; if (this.way().beam) this.carried(); e.addEventListener('pointerdown', (p) => { if (this.moving || this.way().beam && p.target.closest('.signed')) return; id = p.pointerId; x0 = last = p.clientX; s0 = this.stir ? 0 : this.s; far = v = 0; went = false; });
    e.addEventListener('pointermove', (p) => { if (p.pointerId !== id || !this.d.words.length || this.moving) return; const d = p.clientX - x0; far = Math.max(far, Math.abs(d)); if (far < 8) return; this.quiet(); if (!e.hasPointerCapture(id)) try { e.setPointerCapture(id); } catch (x) {} v = p.clientX - last; last = p.clientX; this.on = false; this.hinted = true; const s = clamp(s0 + d / (e.getBoundingClientRect().width * 1.05)); if (!went) { if (s0 === 0 && s <= 0 || s0 === 1 && s >= 1) return; this.leave(); went = true; } this.put(Math.max(.001, Math.min(.999, s))); });
    const up = (p) => { if (p.pointerId !== id) return; id = null; if (far < 8) return; this.held = true; setTimeout(() => { this.held = false; }, 0); if (went) this.turn(Math.abs(v) > 3 ? (v > 0 ? 1 : 0) : this.s > .4 ? 1 : 0, true); }; e.addEventListener('pointerup', up); e.addEventListener('pointercancel', up);
  }
  /* The violet light, taken from the name and moved over the drawing; let go, it goes home. */
  carried() {
    const b = this.btn, A = this.way(); let id = null, x0 = 0, y0 = 0, far = 0, at = null; b.style.touchAction = 'none'; const spot = (p) => { const r = this.stage.getBoundingClientRect(), k = this.d.W / r.width; return [(p.clientX - r.left) * k, (p.clientY - r.top) * k]; }, show = (x, y, r) => A.beam(this.ctx(this.fly), this.v, x, y, r, true);
    b.addEventListener('pointerdown', (p) => { if (this.moving || this.side) return; id = p.pointerId; [x0, y0] = spot(p); far = 0; at = null; try { b.setPointerCapture(id); } catch (x) {} });
    b.addEventListener('pointermove', (p) => { if (p.pointerId !== id) return; const [x, y] = spot(p), u = this.d.W / this.w; far = Math.max(far, Math.hypot(x - x0, y - y0)); if (far < 9 * u) return; if (!at) { this.quiet(); this.hinted = true; this.v = this.view(); this.fly.width = this.cw; this.fly.height = this.ch; } at = [x, y - (p.pointerType === 'mouse' ? 0 : 44 * u), Math.min(58 * u, 30 * u + far)]; show(...at); });
    const up = (p) => { if (p.pointerId !== id) return; id = null; if (!at) return; this.held = true; setTimeout(() => { this.held = false; }, 0); this.moving = true; let t0 = 0; const [x, y, r] = at, h = this.v.touch, go = (t) => { t0 = t0 || t; const q = still ? 1 : clamp((t - t0) / 320), k = smooth(q); show(mix(x, h[0], k), mix(y, h[1], k), mix(r, 0, k)); if (q < 1 && this.stage.isConnected) requestAnimationFrame(go); else { this.moving = false; this.rest(); } }; requestAnimationFrame(go); }; b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up);
  }
  hint() { this.hinted = true; if (still || this.side || this.moving || this.s || !this.d.words.length) return; this.leave(); let t0 = 0; const go = (now) => { t0 = t0 || now; const x = (now - t0) / 1500; if (x >= 1 || !this.stage.isConnected) { this.stir = 0; return this.put(0); } this.put(Math.max(.001, .085 * Math.sin(Math.PI * smooth(x)) ** 2)); this.stir = requestAnimationFrame(go); }; this.stir = requestAnimationFrame(go); }
  tick(d) {
    if (this.d.pages) { if (this.side || this.moving || this.s || this.pad || still) return; this.pt += d; if (this.pt > 1000 / this.d.fps) { this.pt = 0; this.pg = (this.pg + 1) % this.d.pages.length; this.draw(); } return; }
    if (!this.hinted && !this.pad && !this.side && !this.moving && this.at >= this.end) { this.wait += d; if (this.wait > 900 + (this.late || 0)) this.hint(); } if (!this.on || this.moving) return; this.at = Math.min(this.end, this.at + d); this.draw(); if (this.at >= this.end) { this.on = false; this.hinted = false; this.wait = 300; }
  }
}
