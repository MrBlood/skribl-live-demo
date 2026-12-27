/* TWO TABS ON THE PAPER'S TOP EDGE. The side you are on is the paper's own colour and joined to it; the other is lilac, stands a
   step behind, and is the one to press.
   EACH IS AS WIDE AS ITS OWN WORD NEEDS, in whatever face the phone draws: the word lays the tab out (paper.css, its padding),
   and only then is the shape cut to that size. Nothing about the letters is guessed. */
const PAPER = '#f6f2ea';
function tabs(names, side) {
  return `<div class="pt-tabs" role="group" aria-label="The two sides of the paper">${names.map((n, i) => `<button type="button" class="pt-tab${i === side ? ' pt-on' : ''}" data-side="${i}" aria-pressed="${i === side}"><svg aria-hidden="true"><path class="pt-body"/><path class="pt-hi"/><path class="pt-foot"/><path class="pt-ln"/></svg><span>${n}</span></button>`).join('')}</div>`;
}
/* A tab w by h: a foot that flares into the paper's edge, a side leaning a little, a round shoulder. */
function tabShape(w, h) {      // (its foot lands in the middle of the paper's own edge line, which stands half a pixel outside it)
  const f = h * .36, s = h * .1, r = h * .4, n = (v) => +v.toFixed(2);
  return `M0 ${n(h)}C${n(f * .62)} ${n(h)} ${n(f)} ${n(h - f * .3)} ${n(f + s * .3)} ${n(h - f)}L${n(f + s * .85)} ${n(r)}C${n(f + s + r * .12)} ${n(r * .36)} ${n(f + s + r * .45)} 0 ${n(f + s + r)} 0H${n(w - f - s - r)}C${n(w - f - s - r * .45)} 0 ${n(w - f - s - r * .12)} ${n(r * .36)} ${n(w - f - s * .85)} ${n(r)}L${n(w - f - s * .3)} ${n(h - f)}C${n(w - f)} ${n(h - f * .3)} ${n(w - f * .62)} ${n(h)} ${n(w)} ${n(h)}`;
}
function cutTabs(root) {
  // The two are one width, the wider word's: so the pair is the same seen from behind, and a half turn brings it back to its place.
  for (const g of (root || document).querySelectorAll('.pt-tabs')) {
    const both = [...g.querySelectorAll('.pt-tab')]; both.forEach((t) => { t.style.width = ''; });
    const w = Math.ceil(Math.max(...both.map((t) => t.offsetWidth))); if (!w) continue;
    for (const t of both) {
      t.style.width = w + 'px'; const h = t.offsetHeight, v = t.querySelector('svg'), d = tabShape(w, h - .25);
      v.setAttribute('viewBox', `0 0 ${w} ${h}`); v.setAttribute('width', w); v.setAttribute('height', h);
      t.querySelector('.pt-body').setAttribute('d', d + `V${h + .6}H0Z`); t.querySelector('.pt-ln').setAttribute('d', d); t.querySelector('.pt-hi').setAttribute('d', `M${h * .75} 1.1H${w - h * .75}`);
      t.querySelector('.pt-foot').setAttribute('d', `M0 ${h - .25}H${w}`);
    }
  }
}
/* Which of the two is on, said again: they are one width, so nothing moves. */
function tabOn(root, side) { root.querySelectorAll('.pt-tab').forEach((t, i) => { t.classList.toggle('pt-on', i === side); t.setAttribute('aria-pressed', i === side); }); }
/* THE TURN (one of ways.js's four): THE WHOLE PAPER, ITS TABS WITH IT, HALF WAY ROUND: 180 degrees. THERE IS ONE PAPER, NEVER TWO BACK TO BACK: as it is
   edge-on, when nothing of it can be seen, `half` puts on it what is on its other side, and it comes round from there. Two sheets,
   one hidden behind the other, showed through on an iPhone (Dec 27: the back's tabs, mirrored; then a frame of its ink).
   `way`: 1 or -1, so that the edge you press goes away from you. */
function spin(el, way, ms, half, done) {
  let over = false; const t0 = performance.now(), ease = (x) => (1 - Math.cos(Math.PI * x)) / 2;
  (function step(now) {
    const x = Math.min(1, Math.max(0, (now - t0) / ms)), a = 180 * ease(x), far = a >= 90;
    if (far && !over) { over = true; half(); }
    const deg = way * (far ? a - 180 : a);
    el.style.transform = x < 1 ? `perspective(1500px) rotateY(${deg.toFixed(2)}deg)` : '';
    el.style.setProperty('--turned', x < 1 ? Math.abs(Math.sin(a * Math.PI / 180)).toFixed(3) : '0');
    el.classList.toggle('pt-edge', x < 1 && Math.abs(a - 90) < 7);   // a sliver: plain paper, for the few frames in which a canvas may still show what it showed
    if (x < 1) requestAnimationFrame(step); else done();
  })(t0);
}
