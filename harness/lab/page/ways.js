/* As a thing let go on a smooth table comes to rest: off at once, a long soft landing, no bounce. */
const settle = (x) => (1 - (1 + 7.5 * x) * Math.exp(-7.5 * x)) / (1 - 8.5 * Math.exp(-7.5));
/* It sets out from the first frame that is drawn, not from the press: a phone that is late with that frame starts late, and does not jump. */
function run(ms, step, done) { let t0 = 0; step(0); requestAnimationFrame(function f(now) { t0 = t0 || now; const x = Math.min(1, (now - t0) / ms); step(x); if (x < 1) requestAnimationFrame(f); else done(); }); }
/* FROM ONE SIDE TO THE OTHER (the owner's pick, Dec 27: "Yes to all"). `p`: the phone; from, to: its sides; x.half puts the other side and what
   stands under it in place; x.done says it has landed. THE TAB ITSELF GLIDES: the paper's own tab slides along its edge to the word you press,
   the letters turning to ink exactly where it passes, and the drawing moves aside with it. Nothing is covered and nothing is undone. */
function glide(p, from, to, x) {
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
}
