/* FROM THE DRAWING TO ITS WORDS, IN AN EDITOR. Seven ways, each mounted on the Pad's own phone `p`: its board, its paper (p.leaf), where the paper stands (p.g).
   go(side): how it stands, with nothing moving.  over(to, done): the way there.  A way with no over() lets the paper do its own quiet thing: the drawing goes pale under the words. */
const make = (tag, cls, html, css) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; if (css) e.style.cssText = css; if (tag === 'button') e.type = 'button'; return e; };
const run = (ms, step, done) => { let t0 = 0; const go = (t) => { t0 = t0 || t; const x = Math.min(1, (t - t0) / ms); if (step(x) === false) return; if (x < 1) requestAnimationFrame(go); else done && done(); }; requestAnimationFrame(go); };
/* The paper as it is this moment, laid over itself: what is left behind while the other side comes. */
function ghostOf(p) {
  const L = p.leaf, g = p.g, c = make('canvas'), x = c.getContext('2d'); c.width = L.cw; c.height = L.ch; x.fillStyle = L.d.ground; x.fillRect(0, 0, c.width, c.height); x.globalAlpha = +L.trace.style.opacity || 0; x.drawImage(L.trace, 0, 0); x.globalAlpha = 1; x.drawImage(L.base, 0, 0);
  if (!L.btn.hidden) x.drawImage(L.sigs[0], Math.round(L.btn.offsetLeft * DPR), Math.round(L.btn.offsetTop * DPR)); const e = make('div', 'ghost', '', `left:${g.x}px;top:${g.y}px;width:${g.w}px;height:${g.h}px;--r:${L.r}px`); e.append(c); return e;
}
/* The other side, there at once: whatever is over it is what moves. */
function there(p, to) { const L = p.leaf; L.side = L.s = to; L.plain = !!to; L.v = null; L.rest(); }
class Way_ {
  constructor(p) { this.p = p; this.at = p.el.querySelector('.tops-at'); this.made(); this.go(p.side); }
  other() { return this.p.names[this.p.side ? 0 : 1]; }
  fit() {} made() {}
  label(b, side) { b.dataset.side = side ? 0 : 1; b.setAttribute('aria-label', side ? this.p.names[0] + ', the drawing' : 'Bloob, its words'); }
}

/* ---- The sheet behind: two sheets of paper, and the one at the back is the other side ---- */
class Sheet extends Way_ {
  made() { const g = this.p.g; this.b = make('button', 'behind', '<span></span>', `left:${g.x + 12}px;top:${g.y - 24}px;width:${g.w - 24}px`); this.p.board.insertBefore(this.b, this.p.leaf.stage); }
  go(side) { this.b.firstChild.textContent = this.p.names[side ? 0 : 1]; this.label(this.b, side); }
  over(to, done) {      // the front one slips down out of the way, the one behind comes forward, and the first is tucked in at the back
    const p = this.p, s = p.leaf.stage, g = ghostOf(p), k = (p.g.w - 24) / p.g.w, w = make('div', 'veil', `<span style="font-size:calc(${(14 / k).toFixed(2)}px*var(--tz,1));line-height:calc(${(25 / k).toFixed(2)}px*var(--tz,1))">${this.b.textContent}</span>`), far = 812 - p.g.y + 40, b = this.b; there(p, to); g.classList.add('afloat'); p.board.append(g); s.append(w); b.style.visibility = 'hidden'; s.style.transformOrigin = '50% 0'; g.style.zIndex = 3; s.style.zIndex = 1;
    run(560, (x) => {
      if (!s.isConnected) return false; const a = smooth(part(x, .06, .84)), d = x < .5 ? 2 * x * x : 1 - (-2 * x + 2) ** 2 / 2; s.style.transform = `translateY(${mix(-24, 0, a).toFixed(2)}px) scale(${mix(k, 1, a).toFixed(4)})`; g.style.transform = `translateY(${(far * d).toFixed(2)}px) rotate(${(1.8 * d).toFixed(3)}deg)`; w.style.opacity = 1 - smooth(part(x, 0, .2));      // (it takes the paper's colour while it is still the one behind: lilac over paper is muddy)
    }, () => {
      g.remove(); w.remove(); s.style.transform = s.style.zIndex = s.style.transformOrigin = ''; b.style.transform = 'translateY(24px)'; b.style.visibility = ''; done(); run(220, (x) => { if (!b.isConnected) return false; b.style.transform = x < 1 ? `translateY(${(24 * (1 - x) ** 3).toFixed(2)}px)` : ''; });
    });
  }
}

/* ---- A real folder: the tab stands at the corner and is one with the edge, and the other half is a little taller behind it ---- */
class Folder extends Way_ {
  made() {
    const g = this.p.g, h = 28; this.back = make('div', 'fold-back', '', `left:${g.x}px;top:${g.y - 5}px;width:${g.w}px;--r:${this.p.leaf.r}px`); this.p.board.classList.add('is-folder'); this.p.board.insertBefore(this.back, this.p.leaf.stage);
    this.tabs = this.p.names.map((n, i) => { const b = make('button', 'fold-tab', `<svg aria-hidden="true"><path class="fb"/><path class="fl"/></svg><span>${n}</span>`); b.dataset.side = i; b.classList.toggle('two_', !!i); this.p.board.append(b); return b; }); const [a, z] = this.tabs, wa = Math.ceil(a.offsetWidth), wz = Math.ceil(z.offsetWidth), cut = (e, w, d, body) => { const v = e.firstChild; v.setAttribute('width', w); v.setAttribute('height', h + 30); v.setAttribute('viewBox', `0 0 ${w} ${h + 30}`); v.children[0].setAttribute('d', body); v.children[1].setAttribute('d', d); e.style.width = w + 'px'; };
    this.shape = [(low) => { const w = wa, H = h + low, f = 10, s = 3, r = 11; const top = `M.25 ${H + 24}V13Q.25 .25 13 .25H${w - f - s - r}C${w - f - s - 5} .25 ${w - f - s - 1.4} 4 ${w - f - 2.6} ${r}L${w - f - .9} ${H - f}C${w - f} ${H - 3} ${w - 6.2} ${H} ${w} ${H}`; cut(a, w, top, `${top}V${H + 1}H24V${H + 24}Z`); }, (low) => { const w = wz, d = tabShape(w, h + low); cut(z, w, d, d + `V${h + low + 1}H0Z`); }]; this.wa = wa; this.tabs.forEach((b, i) => { b.style.left = g.x + (i ? wa - 11 : 0) + 'px'; });
  }
  put(i, up) { this.shape[i](mix(6, .25, up)); this.tabs[i].style.top = (this.p.g.y - 33 + 5 * up).toFixed(2) + 'px'; }      // (the half behind stands five px taller, and every tab's foot stays on the paper's edge)
  go(side) { this.tabs.forEach((b, i) => { const on = i === side; b.classList.toggle('is-on', on); b.setAttribute('aria-pressed', on); b.setAttribute('aria-label', i ? 'Bloob, its words' : this.p.names[0] + ', the drawing'); this.put(i, on ? 1 : 0); }); this.p.leaf.stage.classList.toggle('squared', side === 0); }
  glide(to) { run(220, (x) => { if (!this.back.isConnected) return false; const e = smooth(x); this.put(to, e); this.put(1 - to, 1 - e); }); }
}

/* ---- The turned corner: a corner of the sheet folded over, with the other side's name on its back; touched, the sheet peels away from there ---- */
const crease = (w, h, c) => {      // (measured from the top right corner: x to the left, y down) what has been turned, where it lies now, and what is left of the sheet
  const A = [[0, 0]]; if (c <= w) A.push([c, 0]); else A.push([w, 0], [w, c - w]); if (c <= h) A.push([0, c]); else A.push([c - h, h], [0, h]);
  const P = c <= w ? [c, 0] : [w, c - w], Q = c <= h ? [0, c] : [c - h, h], B = [P]; if (c <= w) B.push([w, 0]); B.push([w, h]); if (c <= h) B.push([0, h]); B.push(Q); const out = (l) => l.map(([x, y]) => [w - x, y]); return { flap: out(A.map(([x, y]) => [c - y, c - x])), rest: out(B), P: out([P])[0], Q: out([Q])[0] };
};
const poly = (l) => `polygon(${l.map(([x, y]) => `${x.toFixed(2)}px ${y.toFixed(2)}px`).join(',')})`, pts = (l) => l.map((q) => q.map((v) => v.toFixed(2)).join(',')).join(' ');
class Corner extends Way_ {
  made() {
    const g = this.p.g, id = 'fg' + Math.random().toString(36).slice(2, 7); this.leg = 60; this.under = make('div', 'under-sheet', '', `left:${g.x}px;top:${g.y}px;width:${g.w}px;height:${g.h}px;--r:${this.p.leaf.r}px`); this.p.board.insertBefore(this.under, this.p.leaf.stage);
    this.top = make('div', 'fold-top', `<svg width="${g.w}" height="${g.h}" aria-hidden="true"><defs><linearGradient id="${id}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#bfaef6"/><stop offset=".22" stop-color="#dfd5ff"/><stop offset="1" stop-color="#efe9ff"/></linearGradient></defs><polygon fill="url(#${id})" stroke="#b5a3ec" stroke-width=".7" stroke-linejoin="round"/></svg><button type="button" class="fold-go"><span></span></button>`, `left:${g.x}px;top:${g.y}px;width:${g.w}px;height:${g.h}px;--r:${this.p.leaf.r}px`); this.p.board.append(this.top); this.svg = this.top.querySelector('polygon'); this.lin = this.top.querySelector('linearGradient'); this.b = this.top.querySelector('button'); this.fold(this.leg);
  }
  fold(c, what) {      // the sheet turned as far as c, from its corner
    const g = this.p.g, k = crease(g.w, g.h, c), e = what || this.p.leaf.stage.querySelector('.paper'); e.style.clipPath = e.style.webkitClipPath = poly(k.rest); this.svg.setAttribute('points', pts(k.flap)); const mx = (k.P[0] + k.Q[0]) / 2, my = (k.P[1] + k.Q[1]) / 2, l = Math.min(90, c * .72); this.lin.setAttribute('x1', mx); this.lin.setAttribute('y1', my); this.lin.setAttribute('x2', mx - l * .7071); this.lin.setAttribute('y2', my + l * .7071);
  }
  go(side) { this.b.firstChild.textContent = this.p.names[side ? 0 : 1]; this.label(this.b, side); }
  over(to, done) {
    const p = this.p, g = p.g, s = p.leaf.stage, old = ghostOf(p), all = g.w + g.h, paper = s.querySelector('.paper'); there(p, to); p.board.insertBefore(old, this.top); paper.style.clipPath = paper.style.webkitClipPath = ''; this.under.style.opacity = 0;
    run(720, (x) => { if (!s.isConnected) return false; const q = x < .5 ? 2 * x * x : 1 - (-2 * x + 2) ** 2 / 2; const c = mix(this.leg, all, q), d = (c - this.leg) / 2; this.fold(c, old); this.b.style.opacity = 1 - part(x, 0, .16); this.b.style.transform = `translate(${-d.toFixed(2)}px,${d.toFixed(2)}px)`; }, () => { old.remove(); this.b.style.opacity = 0; this.b.style.transform = ''; this.under.style.opacity = ''; run(200, (x) => { if (!s.isConnected) return false; this.fold(Math.max(.5, this.leg * (1 - (1 - x) ** 3))); this.b.style.opacity = x; }, () => { this.b.style.opacity = ''; }); done(); });
  }
}

/* ---- The lamp cord: pulled, the light comes on behind the paper, and the drawing can be written over ---- */
class Cord extends Way_ {
  made() {
    const g = this.p.g; this.light = make('i', 'lit-paper'); this.p.leaf.stage.querySelector('.paper').prepend(this.light); this.c = make('div', 'cord', '<i class="line"></i><button type="button" class="tag"><i></i><span></span></button>', `left:${g.x + g.w - 46}px;top:${g.y}px`); this.p.board.append(this.c); this.b = this.c.querySelector('button'); let id = null, y0 = 0, far = 0;
    this.b.addEventListener('pointerdown', (e) => { if (this.p.leaf.moving) return; id = e.pointerId; y0 = e.clientY; far = 0; this.swing = null; this.c.style.transition = 'none'; try { this.b.setPointerCapture(id); } catch (x) {} }); this.b.addEventListener('pointermove', (e) => { if (e.pointerId !== id) return; far = Math.max(0, Math.min(46, (e.clientY - y0) / (this.p.el.getBoundingClientRect().width / 402))); this.c.style.transform = `translateY(${far.toFixed(1)}px)`; });
    const up = (e) => { if (e.pointerId !== id) return; id = null; if (far < 4) { this.c.style.transform = ''; return; } this.p.held = true; setTimeout(() => { this.p.held = false; }, 0); if (still) { this.c.style.transform = ''; if (far > 14) this.p.go(this.p.side ? 0 : 1); return; } if (far > 14) { this.from = far; this.p.go(this.p.side ? 0 : 1); } else this.spring(far, 0); }; this.b.addEventListener('pointerup', up); this.b.addEventListener('pointercancel', up);
  }
  go(side) { this.b.lastChild.textContent = this.p.names[side ? 0 : 1]; this.label(this.b, side); this.light.style.opacity = side && !this.p.seeing ? 1 : 0; this.c.classList.toggle('is-lit', side === 1 && !this.p.seeing); }
  spring(from, turn) { const id = this.swing = {}; run(900, (x) => { if (!this.c.isConnected || this.swing !== id) return false; const e = Math.exp(-5.2 * x), y = from * e * Math.cos(x * 15), a = turn * e * Math.sin(x * 17); this.c.style.transform = `translateY(${y.toFixed(2)}px) rotate(${a.toFixed(2)}deg)`; }, () => { this.c.style.transform = ''; }); }
  pull(then) { if (this.moving) return; this.moving = true; this.swing = null; run(120, (x) => { if (!this.c.isConnected) return false; this.c.style.transform = `translateY(${(16 * smooth(x)).toFixed(2)}px)`; }, () => { this.moving = false; this.from = 16; then(); }); }      // (touched, it is drawn down first, and the light comes on at the bottom, as a lamp's does)
  glide() { const f = this.from || 16; this.from = 0; this.spring(f, 7); }
}

/* ---- Pick up the letters: nothing over the paper; what you hold is the side you are on ---- */
class Hold extends Way_ {
  made() {
    const t = dark ? 'dark' : 'light', flip = this.p.kind === 'flip', pic = (id, side) => { const i = ICONS[t + side].find((x) => x.id === id); return `<span class="ic_" data-id="${id}">${i.svg.map((s) => s[0]).join('')}</span>`; }, cut = (x) => `<span class="ic_" style="background:url(img/strip-${t}.webp) ${-(x - 22)}px -164.7px/402px auto no-repeat"></span>`;      // (Flip's own tools, out of its own picture: a chevron where the Pad has Shape)
    const row = () => `<div class="held"><i class="thumb"></i><button type="button" data-side="0" aria-label="${this.p.names[0]}, the drawing"><img src="img/pen-${t}.png" alt="" width="60" height="44"></button><button type="button" data-side="1" aria-label="Bloob, its words">${pic('blStyleBtn', 1)}</button></div><div class="rest_ r0">${flip ? [120.2, 178.8, 236.8, 294.8, 352.8].map(cut).join('') : ['eraserToolBtn', 'shapeToolBtn', 'undoBtn', 'redoBtn', 'mediaOpenBtn'].map((i) => pic(i, 0)).join('')}</div><div class="rest_ r1">${['blSizeBtn', 'blLineBtn', 'blUndoBtn', 'blRedoBtn', 'blInkBtn'].map((i) => pic(i, 1)).join('')}</div>`;
    this.rows = [make('div', 'holder', row(), `top:${flip ? 713 : 745}px`), make('div', 'holder up', row(), 'top:20px')]; this.p.el.querySelector('.d0').after(this.rows[0]); this.p.el.querySelector('.keys').append(this.rows[1]); this.p.el.classList.add('is-hold'); this.p.el.classList.toggle('is-flip', flip);
  }
  go(side) { this.rows.forEach((r) => { r.classList.toggle('over', side === 1); r.querySelectorAll('.held button').forEach((b, i) => b.setAttribute('aria-pressed', i === side)); }); }
}

/* ---- One word that changes: written by hand, and touched, its own lines become the other word ---- */
class Word extends Way_ {
  made() {
    const col = dark ? '#c1b2ff' : '#4c31c4'; this.col = col; const w = (t) => { const o = { rows: [t], hand: 'script', cap: 128, pitch: 1.7, weight: 17, ink: col, left: 0, top: 200, W: 9999 }, wide = HAND.write(t, o).wide[0], r = HAND.write(t, { ...o, left: 560 - wide / 2 }); return { s: r.words, wide }; };
    this.w = this.p.names.map(w); this.b = make('button', 'one-word', `<canvas width="${140 * DPR}" height="${38 * DPR}"></canvas>`); this.at.append(this.b); this.cv = this.b.firstChild;
  }
  paint(draw, wide) { const c = this.cv.getContext('2d'), k = this.cv.width / 1120; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, this.cv.width, this.cv.height); c.setTransform(k, 0, 0, k, 0, 0); draw(c); c.save(); c.translate(560, 214); c.rotate(-.02); c.scale(1.86, 1.86); c.lineCap = 'round'; c.strokeStyle = dark ? '#9d86ff' : '#7c5cff'; penLine(c, 0, -30, (wide + 60) / 1.86, 1); c.restore(); }
  go(side) { if (!this.moving) this.paint((c) => lines(c, this.w[side].s, Infinity), this.w[side].wide); this.label(this.b, side); }
  over(to, done) { const a = this.w[to ? 0 : 1], z = this.w[to], T = threads(a.s, z.s, Infinity); this.moving = true; this.p.leaf.quick(to, !!to, done); run(640, (x) => { if (!this.cv.isConnected) return false; const q = mix(x, smooth(x), .6); this.paint((c) => weave(c, T, Math.max(.001, Math.min(.999, q)), .5, rgb(this.col)), mix(a.wide, z.wide, smooth(x))); }, () => { this.moving = false; this.go(this.p.side); }); }
}

/* ---- Today's folder tabs ---- */
class Today extends Way_ {
  made() { this.e = make('div', 'tops is-tabs', tabs(this.p.names, 0)); this.at.append(this.e); cutTabs(this.e); this.e.querySelectorAll('.pt-tab').forEach((t) => { const w = parseFloat(t.style.width), h = t.offsetHeight, d = tabShape(w, h + .25), q = (s) => t.querySelector(s); q('.pt-body').setAttribute('d', d + `V${h + 1.2}H0Z`); q('.pt-ln').setAttribute('d', d); q('.pt-foot').setAttribute('d', `M0 ${h + .25}H${w}`); }); }
  go(side) { tabOn(this.e, side); }
}
/* ---- The pill: where the bar says blooby. The owner's own idea, and their picture of one: a piece of walnut in a groove, pushed from one word to the other ---- */
const PILL = { of: 'glass', len: 'long', x: 50, long: [144, 34], short: [99, 32] };      // (short: between the way back and the play button as they stand on a phone; long: with the settings button in the ⋯)
class Pill extends Way_ {
  made() {
    const p = this.p, f = this.f = p.f || 1, th = dark ? 'dark' : 'light', [W, H] = PILL[PILL.len], two = p.names.map((n) => `<span>${n}</span>`).join(''); this.W = W; this.H = H; this.half = (W - 4.6) / 2; p.el.classList.add('is-pill'); this.e = make('div', 'pill', `<img class="gr" alt="" src="img/pill/groove-${PILL.len}-${th}.webp" style="width:${(W + 12) * f}px;height:${(H + 12) * f}px"><div class="well"><img class="peg" alt="" src="img/pill/${PILL.of}-${PILL.len}-${th}.webp" style="width:${(this.half + 28) * f}px;height:${(H + 23.4) * f}px"></div><div class="in" aria-hidden="true">${two}</div><div class="in on" aria-hidden="true">${two}</div><button type="button" data-side="0"></button><button type="button" data-side="1"></button>`, `width:${W * f}px;height:${H * f}px`); Object.assign(this.e.dataset, { of: PILL.of, len: PILL.len }); this.e.setAttribute('role', 'group'); p.el.append(this.e);
    this.peg = this.e.querySelector('.peg'); this.on = this.e.querySelector('.on'); this.b = [...this.e.querySelectorAll('button')]; this.b.forEach((b, i) => { b.setAttribute('aria-label', i ? 'Bloob, its words' : p.names[0] + ', the drawing'); }); this.x = 0; this.to = null; let id = null, x0 = 0, last = 0, when = 0, v = 0, far = 0;
    this.e.addEventListener('pointerdown', (e) => { if (p.leaf.moving) return; id = e.pointerId; x0 = last = e.clientX; when = e.timeStamp; v = far = 0; this.pushed = false; });
    this.e.addEventListener('pointermove', (e) => {
      if (e.pointerId !== id) return; const k = this.e.getBoundingClientRect().width / this.W, to = p.side ? 0 : 1, d = (e.clientX - x0) / k * (to ? 1 : -1); far = Math.max(far, Math.abs(d)); if (far < 4) return; if (!this.pushed) { this.pushed = true; try { this.e.setPointerCapture(id); } catch (x) {} this.token = null; this.lay(to); p.ask.style.opacity = 0; }
      v = (e.clientX - last) / k * (to ? 1 : -1) / Math.max(1, e.timeStamp - when); last = e.clientX; when = e.timeStamp; this.x = Math.max(0, Math.min(1, d / this.half)); this.step(this.x);
    });
    const up = (e) => { if (e.pointerId !== id) return; id = null; if (!this.pushed) return; setTimeout(() => { this.pushed = false; }, 0); const to = this.to; if (this.x > .45 || v > .25) { p.leaf.moving = false; p.go(to); return; } const x = this.x; this.x = 0; run(still ? 1 : 180, (t) => { if (!this.e.isConnected) return false; this.step(x * (1 - t) ** 2); }, () => { this.land(false); p.set(); }); }; this.e.addEventListener('pointerup', up); this.e.addEventListener('pointercancel', up);
    this.e.addEventListener('click', (e) => { const b = e.target.closest('button'); if (b && !this.pushed && !p.leaf.moving && +b.dataset.side === p.side && !p.seeing && !still) this.nudge(); });      // (the word you are on, touched: it shows which way it goes)
  }
  stand(q) { this.q = q; const f = this.f, l = 2.3 + this.half * q, px = (v) => (v * f).toFixed(2) + 'px'; this.peg.style.transform = `translateX(${px(this.half * q)})`; this.on.style.clipPath = this.on.style.webkitClipPath = `inset(${px(2.3)} ${px(this.W - l - this.half)} ${px(2.3)} ${px(l)} round ${px((this.H - 4.6) / 2)})`; }
  go(side) { this.b.forEach((b, i) => b.setAttribute('aria-pressed', i === side)); if (this.q == null || still || this.q === side) return this.stand(side); const a = this.q, t = this.token = {}; run(260, (x) => { if (!this.e.isConnected || this.token !== t) return false; this.stand(mix(a, side, 1 - (1 - x) ** 3)); }); }
  nudge() { const s = this.p.side, t = this.token = {}; run(320, (x) => { if (!this.e.isConnected || this.token !== t) return false; const d = .13 * Math.sin(Math.PI * x) * (1 - x * .35); this.stand(s ? 1 - d : d); }, () => this.stand(this.p.side)); }
  /* The paper goes with it: the other side is laid down unseen, and comes as far as the wood has been pushed. */
  lay(to) { if (this.to === to) return; const L = this.p.leaf; this.to = to; L.moving = true; L.fly.width = L.cw; L.fly.height = L.ch; L.fly.style.opacity = 0; const c = L.ctx(L.fly); if (to) L.writing(c); else lines(c, L.pic(), L.upto()); this.t = +L.trace.style.opacity; this.l = +L.sigs[1].style.opacity || 0; }
  step(x) { const L = this.p.leaf, q = smooth(x); this.stand(this.to ? x : 1 - x); L.base.style.opacity = 1 - q; L.fly.style.opacity = q; L.trace.style.opacity = mix(this.t, this.to ? 1 : 0, q); L.lit(this.l * (1 - q)); }
  land(yes) { const L = this.p.leaf; if (yes) { L.side = L.s = this.to; L.plain = !!this.to; L.v = null; } this.to = null; this.x = 0; L.moving = false; L.rest(); }
  over(to, done) { const a = this.x; this.token = null; this.lay(to); run(90 + 210 * (1 - a), (t) => { if (!this.e.isConnected) return false; this.step(a + (1 - a) * (1 - (1 - t) ** 3)); }, () => { this.land(true); done(); }); }
}
/* The same one, close up and by itself: nothing goes with it but its words. */
class PillAlone extends Pill {
  constructor(el) { const p = { el, f: 2.3, side: 0, names: ['Pad', 'Bloob'], leaf: { moving: false }, ask: { style: {} }, set() {} }; super(p); p.go = (to) => { if (p.leaf.moving || to === p.side) return; p.side = to; this.b.forEach((b, i) => b.setAttribute('aria-pressed', i === to)); this.over(to, () => {}); }; el.addEventListener('click', (e) => { const b = e.target.closest('[data-side]'); if (b && !this.pushed) p.go(+b.dataset.side); }); }
  lay(to) { this.to = to; this.p.leaf.moving = true; } step(x) { this.stand(this.to ? x : 1 - x); } land() { this.to = null; this.x = 0; this.p.leaf.moving = false; }
}
const OVER = { pill: Pill, sheet: Sheet, folder: Folder, fold: Corner, cord: Cord, hold: Hold, word: Word, tabs: Today };
