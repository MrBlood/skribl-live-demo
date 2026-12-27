/* FIVE WAYS TO GO FROM ONE SIDE TO THE OTHER, each told: the phone `p`, the side it is on and the side it goes to; `half`, which puts the
   other side, its tab and its play bar in place; `done`. `at(k)`: how far side k has been drawn; `paint(p, k, ms)`: the paper with side k drawn
   as far as ms; `bar(p, share)`: the play bar's own place. */
const easeIO = (x) => (1 - Math.cos(Math.PI * x)) / 2, easeOut = (x) => 1 - Math.pow(1 - x, 2.4), easeIn = (x) => Math.pow(x, 2.2);
function run(ms, step, done) { const t0 = performance.now(); (function f(now) { const x = Math.min(1, Math.max(0, (now - t0) / ms)); step(x); if (x < 1) requestAnimationFrame(f); else done(); })(t0); }
/* A sheet of its own for a moment: side k's ink, and only side k's tab. */
function leaf(p, k, up) {
  const d = document.createElement('div'), c = document.createElement('canvas'), s = p.sheet.querySelector('.pt-tabs').cloneNode(true); d.className = 'pt-sheet pt-leaf'; c.width = p.cv.width; c.height = p.cv.height;
  c.getContext('2d').drawImage(p.side[k], 0, 0); s.querySelectorAll('.pt-tab').forEach((t, i) => { t.style.visibility = i === k ? '' : 'hidden'; t.classList.toggle('pt-on', up); });
  d.append(c, Object.assign(document.createElement('div'), { className: 'pt-rim' }), Object.assign(document.createElement('div'), { className: 'pt-shade' }), s); p.sheet.parentElement.insertBefore(d, p.sheet); return d;
}
const WAYS = {
  // The whole paper goes round (tabs.js spin).
  turn: (p, from, to, x) => spin(p.sheet, to ? 1 : -1, 820, x.half, x.done),

  // The top sheet slips off to the side and tucks in behind the one that was under it. Both begin and end exactly where they rest, so no tab hops.
  shuffle(p, from, to, x) {
    const a = leaf(p, from, true), b = leaf(p, to, false), way = to ? -1 : 1; let under = false; b.style.zIndex = 1; a.style.zIndex = 2; p.sheet.style.visibility = 'hidden';
    run(620, (t) => {
      const e = easeIO(t), out = Math.sin(Math.PI * e), dip = Math.sin(Math.PI * Math.min(1, t / .7));
      if (e >= .5 && !under) { under = true; a.style.zIndex = 1; b.style.zIndex = 2; a.querySelectorAll('.pt-tab').forEach((q) => q.classList.remove('pt-on')); b.querySelectorAll('.pt-tab').forEach((q) => q.classList.add('pt-on')); x.half(); }
      a.style.transform = `translate(${(way * out * 64).toFixed(2)}%, ${(out * 3).toFixed(2)}%) rotate(${(way * out * 5).toFixed(2)}deg) scale(${(1 - .04 * out).toFixed(4)})`; a.style.setProperty('--turned', out.toFixed(3));
      b.style.transform = `scale(${(1 - .035 * dip).toFixed(4)})`; b.style.setProperty('--turned', (.6 * dip).toFixed(3));
    }, () => { p.sheet.style.visibility = ''; a.remove(); b.remove(); x.done(); });
  },

  // A folder's cover, hinged on the paper's left edge, swings shut over the one side and opens again on the other. ITS SHAPE IS DRAWN, NOT
  // LEFT TO THE BROWSER'S 3D: a plain sheet of colour is a shape with four corners, and one engine flattened it to a slant (Dec 27).
  folder(p, from, to, x) {
    const w = p.sheet.offsetWidth, h = p.sheet.offsetHeight, far = 1300, c = document.createElement('div'); c.className = 'pt-cover'; c.innerHTML = '<svg aria-hidden="true"><path/></svg>'; p.sheet.parentElement.insertBefore(c, p.sheet.nextSibling);
    const door = c.querySelector('path'), n = (v) => v.toFixed(2);
    const pose = (open) => {   // a quarter turn, 1 open and 0 shut: the free edge comes toward the eye, so it is taller
      const a = open * Math.PI / 2, s = far / (far - w * Math.sin(a)), W = w * Math.cos(a) * s, t = h / 2 * (1 - s), b = h / 2 * (1 + s), rx = 14 * Math.cos(a) * s, ry = 14 * s, k = t / (W || 1), l = Math.min(14 * Math.cos(a), W / 2);
      door.setAttribute('d', `M0 14Q0 0 ${n(l)} ${n(k * l)}L${n(W - rx)} ${n(k * (W - rx))}Q${n(W)} ${n(t)} ${n(W)} ${n(t + ry)}L${n(W)} ${n(b - ry)}Q${n(W)} ${n(b)} ${n(W - rx)} ${n(h - k * (W - rx))}L${n(l)} ${n(h - k * l)}Q0 ${n(h)} 0 ${n(h - 14)}Z`);
      c.style.setProperty('--turned', Math.sin(a).toFixed(3)); c.style.visibility = W < .5 ? 'hidden' : 'visible';
    };
    pose(1); p.sheet.classList.add('pt-shut');
    run(360, (t) => pose(1 - easeOut(t)), () => { p.sheet.classList.add('pt-glide'); x.half(); run(400, (t) => pose(easeIn(t)), () => { c.remove(); p.sheet.classList.remove('pt-shut'); setTimeout(() => p.sheet.classList.remove('pt-glide'), 60); x.done(); }); });
  },

  // The paper stays, and the two sides pass across it, side by side.
  slide(p, from, to, x) {
    const v = p.cv.parentElement, c = document.createElement('canvas'), way = to ? -1 : 1; c.width = p.cv.width; c.height = p.cv.height; c.getContext('2d').drawImage(p.side[from], 0, 0); v.append(c);
    p.sheet.classList.add('pt-glide'); x.half();
    run(420, (t) => { const e = easeIO(t); c.style.transform = `translateX(${(way * e * 104).toFixed(2)}%)`; p.cv.style.transform = `translateX(${(-way * (1 - e) * 104).toFixed(2)}%)`; }, () => { c.remove(); p.cv.style.transform = ''; setTimeout(() => p.sheet.classList.remove('pt-glide'), 200); x.done(); });
  },

  // The paper never moves. What is on it runs backwards off it, and the other side's comes: words write themselves from the start, a
  // drawing draws itself quickly up to where it was left.
  ink(p, from, to, x) {
    const was = x.at(from), will = x.at(to); p.sheet.classList.add('pt-glide'); tabOn(p.sheet, to);
    run(was ? 460 : 1, (t) => { const k = was * (1 - easeIO(t)); x.paint(p, from, k); x.bar(p, from, k); }, () => {
      x.half();
      run(will ? 460 : 1, (t) => { const k = will * easeIO(t); x.paint(p, to, k); x.bar(p, to, k); }, () => { p.sheet.classList.remove('pt-glide'); x.done(); });
    });
  }
};
