/* THE PAD, AND FLIP, on the owner's phone: the real screens' own pieces, with the paper, the two words, the keyboard and the name alive on them. */
const GEO = {      // where the paper stands (as the real ones do), and its own measure
  tall: { x: 26, y: 98, w: 350, h: 623, W: 612, H: 1089 }, wide: { x: 12, y: 262, w: 378, h: 284, W: 816, H: 612 }, flip: { x: 12, y: 173, w: 378, h: 284, W: 816, H: 612 }
}, KEYS = 338, SAMPLE = { tall: "She isn't waiting for you. She just likes to sit here and face the door.", wide: "She isn't waiting for you. She just likes to sit here and face the door.", flip: "Hello. I've been waving since Tuesday. Wave back?" };
/* The pen's own stroke, as wide as what stands over it. */
function stroke(e, w, col) { e.width = Math.round((w + 6) * DPR); e.height = 11 * DPR; e.style.width = w + 6 + 'px'; const c = e.getContext('2d'); c.scale(DPR, DPR); c.translate((w + 6) / 2, 5.4); c.rotate(.045); c.scale(.29, .29); c.lineCap = 'round'; c.strokeStyle = col; penLine(c, 0, -53, w / .29, 1); }
const said = (names) => `<div class="two" role="group" aria-label="The drawing or its words">${names.map((n, i) => `<button type="button" data-side="${i}" aria-pressed="${!i}"${i ? '' : ' class="on"'}>${n}<canvas class="pen"></canvas></button>`).join('')}</div>`;      // (the one you are on is on from the first frame: nothing to wait for)

class Phone {
  constructor(el, o) {
    Object.assign(this, { el, look: 'two', kind: 'tall', text: '', side: 0, changed: () => {} }, o); this.build(); el.addEventListener('click', (e) => { if (!this.held) this.press(e.target); });
    addEventListener('pointerdown', (e) => { this.hot = el.contains(e.target); }, true); addEventListener('keydown', (e) => { if (!this.hot || !this.typing || e.metaKey || e.ctrlKey || e.altKey) return; const k = e.key === 'Backspace' ? '<' : e.key === 'Enter' ? '\n' : e.key.length === 1 ? e.key : ''; if (k) { e.preventDefault(); this.auto = 0; this.type(k, true); } });
  }
  build() {
    const g = this.g = { ...GEO[this.kind] }, flip = this.kind === 'flip', th = dark ? 'dark' : 'light', img = (n) => `background-image:url(img/${n}-${th}.webp)`; if (['hold', 'fold', 'pill'].includes(this.look) && this.kind === 'tall') Object.assign(g, { x: 18, y: 71, w: 366, h: 651 }); if (this.look === 'sheet' && this.kind === 'tall') Object.assign(g, { y: 97 });
    this.auto = 0; this.side = 0; this.typing = this.seeing = this.signed = false; this.names = [flip ? 'Flip' : 'Pad', 'Bloob']; const rows = [['qwertyuiop', 22.5, 39.55, 514], ['asdfghjkl', 41.8, 39.55, 568.5], ['zxcvbnm', 79.2, 40.4, 624]], key = (k, x, y, w, l) => `<button type="button" class="key" data-k="${k}" aria-label="${l || k}" style="left:${(x - w / 2).toFixed(1)}px;top:${y - KEYS - 22}px;width:${w}px"></button>`;
    this.el.innerHTML = `<div class="slab glow" style="top:0;height:95px;${img('bg')}"></div><div class="slab head" style="top:0;height:70px;${img(this.look === 'pill' ? (PILL.len === 'long' ? 'barl' : 'barp') : 'bar')}"></div>`
      + `<div class="slab dock d0" style="${flip ? `top:548px;height:264px;${img('strip')}` : `top:725px;height:87px;${img('dock0')}`}"></div><div class="slab dock d1" style="${flip ? `top:700px;height:112px;${img('flipdock')}` : `top:725px;height:87px;${img('dock1')}`}"></div>`
      + `<div class="board"><div class="tops-at" style="top:${g.y}px"></div><p class="ask" style="left:${g.x}px;width:${g.w}px">Write what it means to you</p><i class="caret"></i></div>`
      + `<div class="keys" style="top:${KEYS}px"><div class="slab" style="top:7px;height:467px;${img('keys')}"></div>${rows.map(([r, x, p, y]) => [...r].map((k, i) => key(k, x + i * p, y, 35)).join('')).join('')}${key('<', 374, 624, 44, 'Delete')}${key(' ', 201, 679.5, 194, 'Space')}${key('\n', 350, 679.5, 92, 'A new line')}<button type="button" class="ok" aria-label="Done writing"></button></div><i class="homebar"></i>`;
    const q = (s) => this.el.querySelector(s); this.board = q('.board'); this.ask = q('.ask'); this.caret = q('.caret'); this.leaf = new Leaf(this.board, this.doc(), { left: g.x, top: g.y, w: g.w, h: g.h, r: flip || this.kind === 'wide' ? 24 : 22, pad: true, nameless: true, bare: this.look === 'tabs' });      // (today’s tabs: nothing of the drawing under the words)
    this.leaf.writing = (c) => this.write(c);
    if (this.look === 'corner') { const b = document.createElement('button'); b.type = 'button'; b.className = 'cornered'; b.innerHTML = '<span></span><canvas class="pen"></canvas>'; this.leaf.stage.append(b); this.cornered = b; } else this.cornered = null;
    this.tops = new OVER[this.look](this); this.carry(); this.set(); this.sign();
  }
  /* The drawing on the paper: on a tall one it stands low, with room for words above it. */
  doc() { const g = this.g, flip = this.kind === 'flip', src = ME.drawn || DOCS.cat.drawn, drawn = this.kind === 'tall' ? src.map(([c, p]) => [c, p.map((v, i) => i % 4 === 3 ? v : i % 4 === 1 ? v * .75 + (ME.low == null ? 556 : ME.low) : v * .75)]) : src; return { id: 'mine', title: flip ? 'Blooby, waving' : ME.drawn ? 'Your drawing' : 'A cat', who: 'You', W: g.W, H: g.H, ground: PAPER, drawn, pages: flip ? WAVE : null, fps: 10, ...this.lay(), text: this.text, ink: '#1f1b2e', name: ME.name, place: ME.place, way: 'ink' }; }
  lay() { const g = this.g, k = g.w / g.W; let cap = 17 / k, r; for (;;) { r = HAND.write(this.text, { hand: 'skribl', cap, pitch: 2.02, weight: 2.25 / k, ink: '#1f1b2e', left: 30 / k, right: 22 / k, top: 86 / k, W: g.W }); if (r.base[r.base.length - 1] * k < g.h - 54 || cap * k < 8) return r; cap *= .93; } }
  /* Which of its states it is in: drawing, writing (with the keys or without), or seeing it as everybody will. */
  set() {
    const e = this.el, g = this.g, k = g.w / g.W, [cx, cy] = this.leaf.d.caret, y = g.y + cy * k, deep = Math.max(0, y - (KEYS - 30) - (g.y - (this.look === 'pill' ? 71 : this.look === 'hold' || this.look === 'fold' ? 12 : 39))); e.classList.toggle('typing', this.typing); e.classList.toggle('words', this.side === 1); e.classList.toggle('seeing', this.seeing); this.board.style.transform = this.typing ? `translateY(${Math.round(-(g.y - (this.look === 'pill' ? 71 : this.look === 'hold' || this.look === 'fold' ? 12 : 39)) - deep)}px)` : '';
    this.caret.style.left = g.x + cx * k + 2 + 'px'; this.caret.style.top = y - 21 + 'px'; const none = !this.text && this.side === 1 && !this.seeing && !this.quietly; this.ask.style.opacity = none ? 1 : 0; this.ask.style.top = (this.typing ? y - 21 : g.y + g.h / 2 - 12) + 'px'; this.ask.style.textAlign = this.typing ? 'left' : 'center'; this.ask.style.paddingLeft = this.typing ? '40px' : 0;
    if (!this.quietly) this.tops.go(this.side);
    if (this.cornered) { const b = this.cornered; b.hidden = !!this.text.trim(); b.firstChild.textContent = this.names[this.side ? 0 : 1]; if (!b.hidden) stroke(b.lastChild, b.firstChild.offsetWidth, '#7c5cff'); }
  }
  /* The name signs itself as soon as there are words, and its corner can be seen. */
  sign() {
    const L = this.leaf, any = !!this.text.trim() && this.look !== 'tabs'; if (!any) { this.signed = false; L.nameless = true; L.signing = null; return L.named(); } if (this.signed || this.kind === 'tall' && this.typing) return; this.signed = true; L.nameless = false; L.named(0, 0); clearTimeout(this.soon); this.soon = setTimeout(() => { if (this.signed) L.signIn(); }, still ? 0 : 360);
  }
  write(c) { const W = this.leaf.d.words, f = this.fresh; if (!f || f.q >= 1) return lines(c, W, Infinity); lines(c, W.slice(0, f.from), Infinity); let L = 0; const S = W.slice(f.from); for (const [, p] of S) L += p.length; let left = L * f.q; for (const [col, p] of S) { if (left <= 0) break; lines(c, [[col, p.slice(0, Math.max(4, Math.ceil(Math.min(p.length, left) / 4) * 4))]], Infinity); left -= p.length; } }
  type(k, real) {
    const was = this.leaf.d.words.length; let t = this.text; if (k === '<') t = t.slice(0, -1); else if (k === ' ' && / $/.test(t) && !/[.\n] $/.test(t) && t.trim()) t = t.trimEnd() + '. '; else t += /^$|[.!?]\s+$|\n$/.test(t) ? k.toUpperCase() : k; if (t.length > 220) return; this.text = t; this.wrote = true;
    Object.assign(this.leaf.d, this.lay(), { text: t }); this.leaf.v = null; const n = this.leaf.d.words.length, id = this.fresh = { from: Math.min(was, n), q: still || n <= was ? 1 : 0 }; let t0 = 0; const go = (now) => { if (this.fresh !== id) return; t0 = t0 || now; id.q = Math.min(1, (now - t0) / 190); if (this.leaf.plain && !this.leaf.moving) this.leaf.draw(); if (id.q < 1) requestAnimationFrame(go); }; if (id.q < 1) requestAnimationFrame(go); else if (this.leaf.plain && !this.leaf.moving) this.leaf.draw(); this.set(); this.sign(); this.changed();
  }
  go(to) { const L = this.leaf; if (L.moving || to === this.side && !this.seeing) return; if (this.tops.pull && !still && !this.tops.from) return this.tops.pull(() => this.go(to)); this.side = to; this.seeing = false; const write = !!to && !this.text.trim(); if (!this.tops.over || still) { this.typing = write; this.set(); if (this.tops.glide && !still) this.tops.glide(to); return L.quick(to, !!to, () => this.sign(), this.look === 'tabs'); }
    this.typing = false; const was = L.moving; L.moving = true; this.el.classList.toggle('typing', false); this.quietly = true; this.set(); L.moving = was; this.tops.over(to, () => { this.quietly = false; L.moving = false; this.tops.go(this.side); this.typing = write; this.set(); this.sign(); }); if (this.look !== 'word') L.moving = true; }      // (the paper goes over first, and the keyboard comes after)
  /* The name: the drawing is there, and becomes the words as everybody sees it do; touched again, it is the drawing and its tools. */
  see() { const L = this.leaf; if (L.moving || !this.text.trim()) return; this.typing = false; if (this.seeing) { this.side = 0; this.set(); return L.turn(0, false, () => { this.seeing = false; this.set(); }); } const play = () => L.turn(1, false); this.seeing = true; this.side = 1; this.set(); if (L.side) L.quick(0, false, () => setTimeout(play, still ? 0 : 260)); else play(); }
  press(t) {
    const b = t.closest('button'), k = b && b.classList; if (k && k.contains('key')) { this.auto = 0; return this.type(b.dataset.k); } if (this.auto) this.auto = 0; if (k && k.contains('ok')) { this.typing = false; this.set(); return this.sign(); }
    if (b && b.dataset.side) return this.go(+b.dataset.side); if (k && k.contains('signed')) return this.look === 'corner' && this.side && !this.seeing ? this.go(0) : this.see(); if (k && k.contains('cornered')) return this.go(this.side ? 0 : 1);
    if (t.closest('.paper') && this.side && !this.leaf.moving) { if (this.seeing) { this.seeing = false; this.typing = true; this.set(); this.leaf.quick(1, true); } else { this.typing = true; this.set(); } }
  }
  /* A maker puts their name where they like it. */
  carry() {
    const b = this.leaf.btn, L = this.leaf; let id = null, x0, y0, c, far; b.style.touchAction = 'none'; b.addEventListener('pointerdown', (e) => { if (L.moving) return; id = e.pointerId; x0 = e.clientX; y0 = e.clientY; far = 0; c = [b.offsetLeft + b.offsetWidth / 2, b.offsetTop + 22]; try { b.setPointerCapture(id); } catch (x) {} });
    b.addEventListener('pointermove', (e) => { if (e.pointerId !== id) return; const z = L.stage.getBoundingClientRect().width / L.w, dx = (e.clientX - x0) / z, dy = (e.clientY - y0) / z; far = Math.max(far, Math.hypot(dx, dy)); if (far < 9) return; const w = b.offsetWidth / 2; L.d.place = ME.place = [(Math.min(L.w - w, Math.max(w, c[0] + dx))) / L.w, (Math.min(L.h - 22, Math.max(22, c[1] + dy))) / L.h]; L.named(); b.style.touchAction = 'none'; });
    const up = (e) => { if (e.pointerId !== id) return; id = null; if (far >= 9) { this.held = true; setTimeout(() => { this.held = false; }, 0); L.v = null; this.changed(); } }; b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up);
  }
  /* The whole of it, by itself: over to the words, written, signed, and seen. */
  async perform() {
    const id = this.auto = Math.random() + 1, nap = (ms) => new Promise((ok) => setTimeout(ok, still ? Math.min(ms, 30) : ms)), on = () => this.auto === id && this.el.isConnected; if (this.leaf.moving) await nap(2000); if (this.text) { this.text = ''; Object.assign(this.leaf.d, this.lay(), { text: '' }); this.leaf.v = null; this.sign(); if (this.leaf.plain) this.leaf.draw(); this.set(); }
    if (!this.side) { this.go(1); await nap(300); while (on() && (this.leaf.moving || this.quietly || this.tops.moving)) await nap(60); await nap(420); } else if (this.seeing) { this.seeing = false; this.side = 1; this.typing = true; this.set(); this.leaf.quick(1, true); await nap(650); } else { this.typing = true; this.set(); await nap(420); }
    for (const ch of SAMPLE[this.kind]) { if (!on()) return; const b = this.el.querySelector(`.key[data-k="${CSS.escape(ch.toLowerCase())}"]`); if (b) { b.classList.add('hit'); setTimeout(() => b.classList.remove('hit'), 90); } this.text += ch; this.text = this.text.slice(0, -1); this.type(ch, true); await nap(52); }
    await nap(500); if (!on()) return; this.typing = false; this.set(); this.sign(); await nap(2300); if (!on()) return; this.see();
  }
}
