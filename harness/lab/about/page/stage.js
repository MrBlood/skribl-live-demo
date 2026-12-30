/* A STAGE: one of Blooby's own screens, 402 wide as a phone has it, and HIM on it, made of his own pictures (him.js: each where it was drawn, in his own units).
   A scene is a play of a few seconds: `await s.move(ms, f)` runs f(0..1), `await s.nap(ms)` waits, by a clock that stands still while nobody is looking. Left, or
   played again, whatever was going stops where it is. */
const DPR = Math.min(3, window.devicePixelRatio || 1), still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (x) => Math.max(0, Math.min(1, x)), mix = (a, b, t) => a + (b - a) * t;
const out = (t) => 1 - Math.pow(1 - t, 3), into = (t) => t * t * t, both = (t) => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const spring = (t) => t >= 1 ? 1 : 1 - Math.exp(-6.2 * t) * Math.cos(t * 9.4);      // (up past where he will be, and back)
const el = (tag, css, into_, cls) => { const e = document.createElement(tag); if (css) e.style.cssText = css; if (cls) e.className = cls; if (into_) into_.appendChild(e); return e; };

class Stage {
  constructor(host, name, dark) {
    this.name = name; this.dark = dark; this.W = 402; this.H = SCREENS[name].h; this.runs = []; this.t = 0; this.turn = 0;
    this.box = el('div', `width:402px;height:${this.H}px`, host, 'stage'); this.el = el('div', null, this.box, 'plane');
    this.at = SCREENS[name][dark ? 'dark' : 'light'] || SCREENS[name].light; if (SCREENS[name].plain) { this.el.style.background = SCREENS[name].plain; return; }
    this.back = el('img', 'left:0;top:0;width:402px', this.el); this.back.alt = ''; this.back.src = `screens/${name}-${dark ? 'dark' : 'light'}.webp`;
  }
  /* A piece of the same screen, laid over whatever stands behind it: the drawing he comes out from behind. */
  front(b, r) { const e = el('div', `left:${b.x}px;top:${b.y}px;width:${b.w}px;height:${b.h}px;border-radius:${r || 0}px;overflow:hidden`, this.el), i = el('img', `left:${-b.x}px;top:${-b.y}px;width:402px`, e); i.alt = ''; i.src = this.back.src; return e; }
  /* The page's own ground laid over a part of it, before `e` (or on top): what stood there is not there. */
  patch(b, e, col) { const d = el('div', `left:${b.x}px;top:${b.y}px;width:${b.w}px;height:${b.h}px;background:${col || this.at.ground}`); this.el.insertBefore(d, e || null); return d; }
  tick(d) { this.t += d; for (const r of [...this.runs]) if (this.t >= r.from) { const q = r.ms ? clamp((this.t - r.from) / r.ms) : 1; if (r.f) r.f(q); if (q >= 1) { this.runs.splice(this.runs.indexOf(r), 1); r.ok(); } } }
  move(ms, f) { const me = this.turn; return new Promise((ok, no) => this.runs.push({ from: this.t, ms: still ? 0 : ms, f, ok: () => me === this.turn ? ok() : no(GONE) })); }
  nap(ms) { return this.move(ms, null); }
  /* From the top, whatever was going. */
  play(f) { this.turn++; this.runs = []; f().catch((e) => { if (e !== GONE) console.error(e); }); }
  end() { this.turn++; this.runs = []; this.box.remove(); }
}
const GONE = {};

/* Him, standing at `x` across, his own unit `k` px long, with the line he looks over at `y` (`edge` in his units): what is over it is seen, what is under it is behind. */
class Him {
  constructor(s, o) {
    Object.assign(this, { s, k: .4, edge: 322, open: true }, o); const k = this.k, L = this.x - 372 * k, T = this.y - this.edge * k; this.L = L; this.T = T;
    this.clip = el('div', `left:0;top:-60px;width:402px;height:${(this.whole ? s.H : this.y) + 60}px;overflow:hidden`, o.under || s.el); this.rise = el('div', `left:${L}px;top:${T + 60}px;width:0;height:0`, this.clip); this.over = el('div', `left:${L}px;top:${T}px;width:0;height:0`, s.el); this.pics = {};
  }
  pic(n, where) { const b = HIM[n], k = this.k, i = el('img', `left:${b[0] * k}px;top:${b[1] * k}px;width:${b[2] * k}px;height:${b[3] * k}px`, where || this.rise); i.alt = ''; i.src = `him/${n}.webp`; this.pics[n] = i; return i; }
  up(q) { this.rise.style.transform = `translateY(${((1 - q) * (this.edge - 180) * this.k).toFixed(2)}px)`; }
  look(x, y) { ['eyes', 'shut', 'glad'].forEach((n) => { if (this.pics[n]) this.pics[n].style.transform = `translate(${(x * this.k).toFixed(2)}px,${((y || 0) * this.k).toFixed(2)}px)`; }); }
  face(n) { ['eyes', 'shut', 'glad'].forEach((m) => { if (this.pics[m]) this.pics[m].style.opacity = m === n ? 1 : 0; }); }
  async blink() { this.face('shut'); await this.s.nap(110); this.face('eyes'); }
  async glance(from, to) { await this.s.move(180, (q) => this.look(mix(from, to, both(q)))); }
}

/* His jump: seven pictures side by side, each 540 by 566. */
class Leap {
  constructor(s, o) { Object.assign(this, { s, w: 124 }, o); this.h = this.w * 566 / 540; this.clip = el('div', `left:0;top:-80px;width:402px;height:${this.y + 80}px;overflow:hidden`, o.under || s.el); this.e = el('div', `left:${this.x - this.w / 2}px;top:${this.y + 80 - this.h}px;width:${this.w}px;height:${this.h}px;background:url(him/jump.webp) 0 0/${this.w * 7}px ${this.h}px no-repeat`, this.clip); this.show(0); this.up(0); }
  show(i) { this.e.style.backgroundPositionX = -i * this.w + 'px'; }
  up(q) { this.e.style.transform = `translateY(${((1 - q) * this.h).toFixed(2)}px)`; }
}
