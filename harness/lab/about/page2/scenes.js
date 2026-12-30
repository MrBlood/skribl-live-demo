/* ROUND TWO: what the owner's note asked for. His shoes black, and a light behind him where a page is dark, three ways, each in the three places his shoes are seen; the end
   of Home with no legs; the first draw-back held still. */
const LIT = { lamp: { posted: ['lamp-posted', 220, 140, 121], home: ['lamp-home', 240, 200, 174], first: ['lamp-first', 380, 354, 316] }, glow: { posted: ['glow-posted', 210, 118, 118], home: ['glow-home', 230, 156, 126], first: ['glow-first', 400, 268, 268] }, moon: { posted: ['moon-posted', 116, 116], home: ['moon-home', 146, 146], first: ['moon-first', 248, 248] } };
/* The light, standing on `y` at `x`, in `into_`; a moon goes where he goes instead. on(q): how far up it is. */
function light(kind, place, x, y, into_) { const [n, w, h, floor] = LIT[kind][place], i = el('img', `left:${x - w / 2}px;top:${floor == null ? y : y - floor}px;width:${w}px;height:${h}px;opacity:0`, into_); i.alt = ''; i.src = `light/${n}.webp`; return { e: i, on: (q) => { i.style.opacity = q; } }; }
const often_ = async (s, once, gap) => { for (;;) { await once(); if (still) return; await s.nap(gap); } };

/* He leaps from behind the thing in front of him. */
function leaps(s, kind, o) {
  const behind = el('div', 'inset:0', s.el), beam = kind && kind !== 'moon' ? light(kind, o.place, o.x, o.y, behind) : null, j = new Leap(s, { x: o.x, y: o.y, w: o.w, under: behind }); let moon = null;
  if (kind === 'moon') { const d = LIT.moon[o.place][1]; moon = light('moon', o.place, o.x, 0, j.clip); j.clip.insertBefore(moon.e, j.e); moon.e.style.top = o.y + 80 - j.h + j.h * .57 - d / 2 + 'px'; moon.on(1); }
  s.front(o.over, o.r); const up = (q) => { j.up(q); if (moon) moon.e.style.transform = `translateY(${((1 - q) * j.h).toFixed(1)}px)`; }, T = o.t || 1;
  return () => often_(s, async () => { j.show(2); up(-.4); if (beam) beam.on(0); if (still) { j.show(3); up(o.top); if (beam) beam.on(1); return; }
    await s.nap(700); up(0); if (beam) { await s.move(90, (q) => beam.on(.55 * q)); await s.move(70, (q) => beam.on(.55 - .25 * q)); await s.move(200, (q) => beam.on(.3 + .7 * q)); await s.nap(260); }
    j.show(1); await s.move(150 * T, (q) => up(.45 * q)); j.show(2); await s.move(170 * T, (q) => up(mix(.45, o.top, out(q)))); j.show(3); await s.move(560 * T, (q) => up(o.top + .05 * Math.sin(Math.PI * q))); j.show(4); await s.move(270 * T, (q) => up(mix(o.top, 0, into(q)))); up(-.4); if (beam) { await s.nap(160); await s.move(320, (q) => beam.on(1 - q)); } }, 1900);
}

const PLACES = {
  posted: { screen: 'post', play: (s, kind) => leaps(s, kind, { place: 'posted', x: 312, y: s.at.paper.y, w: 128, top: .84, over: s.at.paper, r: 14 }) },
  first: { screen: 'first', play: (s, kind) => leaps(s, kind, { place: 'first', x: 201, y: s.at.bar.y, w: 262, top: .98, over: { x: 0, y: s.at.bar.y, w: 402, h: s.H - s.at.bar.y }, t: 1.2 }) },
  /* He sits on his own pen line. HE HAS NO LEGS: his shoes are right under him, over the edge of it, and tap. */
  home: { screen: 'caught', play: (s, kind) => {
    const k = .38, y = s.at.words.y - 27, lit = kind ? light(kind, 'home', 201, kind === 'moon' ? y + 19 - 146 : y, s.el) : null, h = new Him(s, { x: 201, y, k, whole: true, edge: 474 }); ['line', 'body', 'smile', 'eyes', 'shut', 'glad', 'sat', 'shoeL', 'shoeR'].forEach((n) => h.pic(n)); h.face('eyes'); if (lit) lit.on(1);
    const tap = (n, a) => { const b = HIM[n], i = h.pics[n]; i.style.transformOrigin = `${((n === 'shoeL' ? 338 : 408) - b[0]) * k}px ${(468 - b[1]) * k}px`; i.style.transform = `rotate(${a.toFixed(2)}deg)`; };
    const feet = async () => { for (;;) { for (const n of ['shoeL', 'shoeR', 'shoeL', 'shoeR']) { const d = n === 'shoeL' ? 1 : -1; await s.move(150, (q) => tap(n, 17 * d * out(q))); await s.move(120, (q) => tap(n, 17 * d * (1 - into(q)))); await s.nap(130); } await s.nap(1100); } };
    return async () => { tap('shoeL', 0); tap('shoeR', 0); if (still) return; feet().catch(() => {}); for (;;) { await s.nap(1500); await h.blink(); await s.nap(900); await h.glance(0, -7); await s.nap(1100); await h.glance(-7, 6); await s.nap(900); h.look(0, 0); h.face('glad'); await s.nap(1700); h.face('eyes'); } };
  } }
};
const THREE = [['posted', 'It’s posted'], ['home', 'The end of Home'], ['first', 'The first drawing']], TWO = [['light', 'Light'], ['dark', 'Dark']];
const light_ = (id, name, what, but, pick) => ({ id: 'light-' + id, name, what, but, pick, chips: THREE, dim: () => true, screen: (c) => PLACES[c].screen, play: (s, d, c) => PLACES[c].play(s, id) });

const HELLO = { id: 'hello', dim: () => true, screen: () => 'caught', play: (s) => PLACES.home.play(s, 'lamp') };
const IDEAS = [
  light_('lamp', 'The spotlight', 'The lamp he already has when the app opens. It comes on a moment before he does, and his black shoes stand in the pool of it.', 'It’s the brightest of the three.', true),
  light_('glow', 'The glow', 'Light coming up from under him, as on your app icon.', 'It’s the softest, and the easiest to miss.'),
  light_('moon', 'The moon', 'A small one behind him, that goes where he goes.', 'It’s a thing of its own, so there’s one more thing on the screen.'),
  { id: 'home-2', name: 'The end of Home', what: 'No legs. His shoes are right under him, over the edge of his line, and they tap.', but: 'In the dark he’s under whichever light you pick. This one is the spotlight.', chips: TWO, first: (d) => d ? 'dark' : 'light', dim: (d, c) => c === 'dark', screen: () => 'caught', play: (s, d, c) => PLACES.home.play(s, c === 'dark' ? 'lamp' : null) },
  { id: 'drawback-2', name: 'The first draw-back', what: 'He comes up with it, and holds it still.', chips: TWO, first: (d) => d ? 'dark' : 'light', dim: (d, c) => c === 'dark', screen: () => 'activity', play(s) {
    const f = s.at.card, k = .68, card = el('div', `left:${f.x}px;top:${f.y}px;width:${f.w}px;height:${f.h}px;border-radius:18px;overflow:hidden`, s.el), h = new Him(s, { x: f.w / 2, y: 0, k, whole: true, under: card, edge: 330 }); h.clip.style.cssText = `left:0;top:0;width:${f.w}px;height:${f.h}px;overflow:hidden`; h.rise.style.left = f.w / 2 - 372 * k + 'px'; h.rise.style.top = f.h - 18 - 147 - 330 * k + 'px';
    h.pic('face'); const paper = el('div', `left:${228 * k}px;top:${330 * k}px;width:${288 * k}px;height:147px;border-radius:12px;overflow:hidden;background:#f6f2ea;box-shadow:0 0 0 3px #1f1b2e`, h.rise), i = el('img', `left:0;top:0;width:${288 * k}px`, paper); i.alt = ''; i.src = 'screens/back.webp'; h.pic('hold'); const put = (q) => { h.rise.style.transform = `translateY(${((1 - q) * 262).toFixed(1)}px)`; };
    return () => often_(s, async () => { put(0); if (still) return put(1); await s.nap(500); await s.move(780, (q) => put(out(q))); await s.nap(4200); await s.move(460, (q) => put(1 - into(q))); }, 600);
  } }
];
