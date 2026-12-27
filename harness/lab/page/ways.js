/* THREE WAYS TO GO FROM ONE SIDE TO THE OTHER, each told: the phone `p`, the side it is on and the side it goes to; `half`, which puts the
   other side, its tab and its play bar in place; `done`. `at(k)`: how far side k has been drawn; `paint(p, k, ms)`: the paper with side k drawn
   as far as ms; `bar(p, share)`: the play bar's own place. */
/* As a thing let go on a smooth table comes to rest: off at once, a long soft landing, no bounce. */
const settle = (x) => (1 - (1 + 7.5 * x) * Math.exp(-7.5 * x)) / (1 - 8.5 * Math.exp(-7.5));
const easeIO = (x) => (1 - Math.cos(Math.PI * x)) / 2, easeOut = (x) => 1 - Math.pow(1 - x, 2.4), easeIn = (x) => Math.pow(x, 2.2);
/* It sets out from the first frame that is drawn, not from the press: a phone that is late with that frame starts late, and does not jump. */
function run(ms, step, done) { let t0 = 0; step(0); requestAnimationFrame(function f(now) { t0 = t0 || now; const x = Math.min(1, (now - t0) / ms); step(x); if (x < 1) requestAnimationFrame(f); else done(); }); }
const WAYS = {
  // THE TAB ITSELF GLIDES. The paper's own tab slides along its edge to the word you press, the letters turning to ink exactly where it
  // passes, and the drawing moves aside with it. Nothing is covered and nothing is undone.
  glide(p, from, to, x) {
    const g = p.sheet.querySelector('.pt-tabs'), both = [...g.querySelectorAll('.pt-tab')], w = both[0].offsetWidth, at = both.map((t) => t.offsetLeft), way = to ? -1 : 1;
    const m = document.createElement('div'); m.className = 'pt-move pt-on'; m.style.width = w + 'px'; m.append(both[from].querySelector('svg').cloneNode(true));
    m.insertAdjacentHTML('beforeend', `<div class="pt-lens"><div class="pt-said">${both.map((t, i) => `<span style="left:${at[i]}px;width:${w}px">${t.textContent}</span>`).join('')}</div></div>`);
    // (The lilac one under it comes as it leaves and goes as it lands: two shapes laid edge on edge show a hairline round them.)
    const under = both.map((t) => t.querySelector('svg')), said = m.querySelector('.pt-said'), v = p.cv.parentElement, c = document.createElement('canvas'); c.width = p.cv.width; c.height = p.cv.height; c.getContext('2d').drawImage(p.side[from], 0, 0); v.append(c); g.append(m);
    x.half(); both.forEach((t) => t.classList.remove('pt-on'));   // both stand behind while the paper's own is on its way
    run(480, (t) => {
      const e = settle(t), left = at[from] + (at[to] - at[from]) * e;
      under[from].style.opacity = Math.min(1, e * 12).toFixed(3); under[to].style.opacity = Math.min(1, (1 - e) * 12).toFixed(3);
      m.style.transform = `translateX(${left.toFixed(2)}px)`; said.style.transform = `translateX(${(-left).toFixed(2)}px)`;
      c.style.transform = `translateX(${(way * e * 104).toFixed(3)}%)`; p.cv.style.transform = `translateX(${(-way * (1 - e) * 104).toFixed(3)}%)`;
    }, () => { c.remove(); m.remove(); under.forEach((u) => { u.style.opacity = ''; }); p.cv.style.transform = ''; tabOn(p.sheet, to); x.done(); });
  },

  // The paper never moves. What is on it runs backwards off it, and the other side's comes: words write themselves from the start, a
  // drawing draws itself quickly up to where it was left.
  ink(p, from, to, x) {
    const was = x.at(from), will = x.at(to); p.sheet.classList.add('pt-soft'); tabOn(p.sheet, to);
    run(was ? 460 : 1, (t) => { const k = was * (1 - easeIO(t)); x.paint(p, from, k); x.bar(p, from, k); }, () => {
      x.half();
      run(will ? 460 : 1, (t) => { const k = will * easeIO(t); x.paint(p, to, k); x.bar(p, to, k); }, () => { p.sheet.classList.remove('pt-soft'); x.done(); });
    });
  },

  // A folder's cover, hinged on the paper's left edge, swings shut over the one side and opens again on the other. ITS SHAPE IS DRAWN, NOT
  // LEFT TO THE BROWSER'S 3D: a plain sheet of colour is a shape with four corners, and one engine flattened it to a slant (Dec 27).
  folder(p, from, to, x) {
    const w = p.sheet.offsetWidth, h = p.sheet.offsetHeight, R = parseFloat(getComputedStyle(p.sheet).borderRadius), far = 1300, c = document.createElement('div'); c.className = 'pt-cover'; c.innerHTML = '<svg aria-hidden="true"><path/></svg>'; p.sheet.parentElement.insertBefore(c, p.sheet.nextSibling);
    const door = c.querySelector('path'), n = (v) => v.toFixed(2);
    const pose = (open) => {   // a quarter turn, 1 open and 0 shut: the free edge comes toward the eye, so it is taller
      const a = open * Math.PI / 2, s = far / (far - w * Math.sin(a)), W = w * Math.cos(a) * s, t = h / 2 * (1 - s), b = h / 2 * (1 + s), rx = R * Math.cos(a) * s, ry = R * s, k = t / (W || 1), l = Math.min(R * Math.cos(a), W / 2);
      door.setAttribute('d', `M0 ${R}Q0 0 ${n(l)} ${n(k * l)}L${n(W - rx)} ${n(k * (W - rx))}Q${n(W)} ${n(t)} ${n(W)} ${n(t + ry)}L${n(W)} ${n(b - ry)}Q${n(W)} ${n(b)} ${n(W - rx)} ${n(h - k * (W - rx))}L${n(l)} ${n(h - k * l)}Q0 ${n(h)} 0 ${n(h - R)}Z`);
      c.style.setProperty('--turned', Math.sin(a).toFixed(3)); c.style.visibility = W < .5 ? 'hidden' : 'visible';
    };
    pose(1); p.sheet.classList.add('pt-shut');
    run(360, (t) => pose(1 - easeOut(t)), () => { p.sheet.classList.add('pt-soft'); x.half(); run(400, (t) => pose(easeIn(t)), () => { c.remove(); p.sheet.classList.remove('pt-shut'); setTimeout(() => p.sheet.classList.remove('pt-soft'), 60); x.done(); }); });
  }
};
