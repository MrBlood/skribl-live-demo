/* THREE WAYS TO SHOW A DRAWING AND ITS WORDS, and the one there is now. Each is one picture for every moment between the two: set(p, s), s from 0, the
   drawing, to 1, the words. `up`: how far the paper stands above where it stands now; `more`: how much lower what is under it stands. */

const mix = (a, b, s) => a + (b - a) * s, clamp = (v) => Math.max(0, Math.min(1, v));
const DPR = Math.min(3, devicePixelRatio || 1);
const $1 = (e, q) => e.querySelector(q);
function sheet(p, cls) { return `<div class="paper ${cls || ''}"><canvas class="c0" width="${p.cw}" height="${p.ch}"></canvas><canvas class="c1" width="${p.cw}" height="${p.ch}"></canvas></div>`; }

/* ---- Light on something round: a silk roll, a gold rod ---- */
const SILK = [[0, '#8f80c4'], [.1, '#b3a6e2'], [.27, '#dcd4f8'], [.38, '#fbf9ff'], [.47, '#ebe5ff'], [.68, '#cbbff0'], [.9, '#a294d3'], [1, '#7f6fb8']], THREAD = 'rgba(109,76,240,.55)';
const GOLD = [[0, '#5d3f0a'], [.16, '#a97a20'], [.34, '#f3d583'], [.42, '#fff6d6'], [.52, '#eac56a'], [.78, '#a87519'], [1, '#54380a']];
function round(c, x, r, stops) { const g = c.createLinearGradient(x - r, 0, x + r, 0); stops.forEach((q) => g.addColorStop(q[0], q[1])); return g; }
function knob(c, r, y, up) {      // the end of the rod: a thin collar, a waist, a bead
  const d = up ? -1 : 1; c.fillStyle = round(c, 0, r, GOLD);
  c.beginPath(); c.roundRect(-r, up ? y - 1.2 : y, 2 * r, 1.2, .4); c.fill();
  c.beginPath(); c.moveTo(-r * .5, y + d * 1.1); c.quadraticCurveTo(-r * .3, y + d * 2.1, -r * .34, y + d * 3); c.lineTo(r * .34, y + d * 3); c.quadraticCurveTo(r * .3, y + d * 2.1, r * .5, y + d * 1.1); c.fill();
  const q = r * .7; c.fillStyle = round(c, 0, q, GOLD); c.beginPath(); c.ellipse(0, y + d * (2.6 + q * .92), q, q * .96, 0, 0, 7); c.fill();
}
/* The silk's own figure: the pen's wave, over and over, in a lighter thread. It goes round with the roll, so it is wide in the middle and closes up at the sides. */
function weave(c, r, turn, H, thread) {
  const round_ = 2 * Math.PI * 6.6, step = 15.7; c.lineWidth = .8; c.lineCap = 'round';
  for (let row = 0, y0 = 13; y0 < H - 10; y0 += step, row++) for (let n = 0; n < 2; n++) {
    let on = false; c.beginPath();
    for (let i = 0; i <= 16; i++) {
      const u = (i / 16 - .5) * 15, a = (u + n * round_ / 2 + (row % 2) * round_ / 4) / 6.6 + turn, z = Math.cos(a), x = r * Math.sin(a), y = y0 + 2 * Math.sin(i / 16 * 4 * Math.PI);
      if (z < .1) { on = false; continue; } if (on) c.lineTo(x, y); else c.moveTo(x, y); on = true;
    }
    c.strokeStyle = thread; c.stroke();
  }
}
function roll(cv, r, turn, H, thin, thick) {
  const c = cv.getContext('2d'); c.setTransform(DPR, 0, 0, DPR, 0, 0); c.clearRect(0, 0, 24, H + 32); c.translate(12, 16);
  const over = 3, m = clamp((r - thin) / (thick - thin) * 16);      // (the first turn of silk hides the rod)
  c.fillStyle = round(c, 0, thin, GOLD); c.fillRect(-thin, -over, 2 * thin, H + 2 * over);
  if (m) {
    c.globalAlpha = m; c.fillStyle = round(c, 0, r, SILK); c.fillRect(-r, -over, 2 * r, H + 2 * over);
    c.save(); c.beginPath(); c.rect(-r, -over, 2 * r, H + 2 * over); c.clip(); weave(c, r, turn, H, THREAD); c.restore();
    c.fillStyle = round(c, 0, r, GOLD); c.fillRect(-r, 3, 2 * r, 1.1); c.fillRect(-r, H - 4.1, 2 * r, 1.1);      // a gold thread near each end
    c.globalAlpha = 1;
  }
  const k = Math.max(2.7, r * .84); knob(c, k, -over, true); knob(c, k, H + over, false);
}

/* The drawing as it shows through: every line of it, in lilac. */
const FAINT = { '#1f1b2e': '#dcd4f7', '#7c5cff': '#e4dcff', '#ff6f91': '#ffdde5' }, GHOST = DRAWN.map(([c, p]) => [FAINT[c] || '#dcd4f7', p]);
const WAYS = {
  /* ---- Now ---- */
  now: { up: 0, more: 0, ms: 480,
    html: (p) => sheet(p) + tabs(p.names, 0),
    made(p) {
      cutTabs(p.stage); const g = $1(p.stage, '.pt-tabs'), both = [...g.querySelectorAll('.pt-tab')], wide = both[0].offsetWidth; p.tabAt = both.map((t) => t.offsetLeft);
      const m = document.createElement('div'); m.className = 'pt-move pt-on'; m.style.width = wide + 'px'; m.append($1(both[0], 'svg').cloneNode(true));
      m.insertAdjacentHTML('beforeend', `<div class="pt-lens"><div class="pt-said">${both.map((t, i) => `<span style="left:${p.tabAt[i]}px;width:${wide}px">${t.textContent}</span>`).join('')}</div></div>`); g.append(m); p.move = m;
    },
    set(p, s) {
      slide(p, s); const on = s <= 0 ? 0 : s >= 1 ? 1 : -1, x = mix(p.tabAt[0], p.tabAt[1], s); tabOn(p.stage, on);
      p.move.style.visibility = on < 0 ? '' : 'hidden'; p.move.style.transform = `translateX(${x.toFixed(2)}px)`; $1(p.move, '.pt-said').style.transform = `translateX(${(-x).toFixed(2)}px)`;
      p.stage.querySelectorAll('.pt-tab > svg').forEach((v, i) => { v.style.opacity = on === i ? 1 : clamp((i ? 1 - s : s) * 12); });
    } },

  /* ---- The scroll: one long paper, the drawing and then its words, a silk roll at the end that is still rolled up ---- */
  scroll: { up: 0, more: 0, ms: 900,
    html: (p) => sheet(p, 'sc-paper') + `<i class="sc-dark l"></i><i class="sc-dark r"></i><canvas class="sc-roll l"></canvas><canvas class="sc-roll r"></canvas>
      <i class="pull l"></i><i class="pull r"></i><button type="button" class="name l" data-side="0">${p.names[0]}</button><button type="button" class="name r" data-side="1">Bloob</button>`,
    made(p) { p.stage.querySelectorAll('.sc-roll').forEach((c) => { c.width = 24 * DPR; c.height = (p.h + 32) * DPR; c.style.cssText = `width:24px;height:${p.h + 32}px;top:-16px`; }); },
    set(p, s) {
      slide(p, s, 0);
      const thin = 2.1, thick = p.w > 500 ? 7.6 : 6.6, l = mix(thin, thick, s), r = mix(thick, thin, s), go = s * p.w / 5;
      const L = $1(p.stage, '.sc-roll.l'), R = $1(p.stage, '.sc-roll.r');
      roll(L, l, go, p.h, thin, thick); roll(R, r, go, p.h, thin, thick);
      L.style.left = -12 - l + 1.5 + 'px'; R.style.left = p.w - 12 + r - 1.5 + 'px';
      $1(p.stage, '.sc-dark.l').style.opacity = mix(.45, 1, s); $1(p.stage, '.sc-dark.r').style.opacity = mix(1, .45, s);
      names(p, s);
    } },

  /* ---- The panel: the small painting under the big one ---- */
  panel: { up: 22, more: 30, ms: 620, small: 44, gap: 8,
    html: (p) => `<div class="pl a"><canvas class="c0" width="${p.cw}" height="${p.ch}"></canvas><canvas class="mini"></canvas></div><div class="pl b"><canvas class="c1" width="${p.cw}" height="${p.ch}"></canvas><i class="rest"></i></div><button type="button" class="pl-press" data-side="1"></button>`,
    made(p) { const m = $1(p.stage, '.mini'), w = WAYS.panel.small / p.h * p.w; m.width = Math.round(w * DPR * 2); m.height = Math.round(WAYS.panel.small * DPR * 2); },
    drawn(p, side, at) { if (!side) paintSide($1(p.stage, '.mini'), DRAWN, at, PAPER, 0); },
    set(p, s) {
      const { small, gap } = WAYS.panel, a = $1(p.stage, '.pl.a'), b = $1(p.stage, '.pl.b'), ha = mix(p.h, small, s), hb = mix(small, p.h, s), k = p.w / 816, z = ha / p.h;
      a.style.transform = `scale(${z.toFixed(5)})`; a.style.borderRadius = mix(p.r, 5, s) / z + 'px'; a.style.setProperty('--e', .5 / z + 'px');      // (the drawing whole, paper and all: a small picture over the words)
      $1(a, '.mini').style.opacity = clamp((s - .5) * 3);
      b.style.top = ha + gap + 'px'; b.style.height = hb + 'px'; b.style.borderRadius = mix(11, p.r, s) + 'px';
      const y = -mix((LINES[0].y - 13) * k - small / 2, 0, s); $1(b, '.c1').style.transform = `translateY(${y.toFixed(2)}px)`;
      const r = $1(b, '.rest'), top = (LINES[0].y + 22) * k + y; r.style.top = top + 'px'; r.style.opacity = 1 - clamp(s * 5);      // (its first line alone, until it opens)
      const q = $1(p.stage, '.pl-press'), on = s > .5, w = on ? small / p.h * p.w + 24 : p.w; q.style.cssText = `top:${on ? -8 : p.h + gap - 4}px;height:${small + 10}px;width:${w}px;left:${(p.w - w) / 2}px`; q.dataset.side = on ? 0 : 1; q.setAttribute('aria-label', on ? p.names[0] + ', the drawing' : 'Bloob, the words');
    } },

  /* ---- Held to the light ---- */
  light: { up: 0, more: 0, ms: 900,
    html: (p) => `<div class="paper lt"><i class="lt-back"></i><canvas class="ghost" width="${p.cw}" height="${p.ch}"></canvas><canvas class="c0" width="${p.cw}" height="${p.ch}"></canvas><canvas class="c1" width="${p.cw}" height="${p.ch}"></canvas></div>
      <button type="button" class="lamp" data-side="1" aria-label="Hold it to the light"><i class="lp-arm"></i><i class="lp-bar"></i><i class="lp-lit"></i></button><button type="button" class="name l" data-side="0">${p.names[0]}</button><button type="button" class="name r" data-side="1">Bloob</button>`,
    made(p) { paintSide($1(p.stage, '.ghost'), GHOST, Infinity, null, 0); },      // (all of it, however far it has been drawn)
    
    set(p, s) {
      $1(p.stage, '.c0').style.opacity = 1 - clamp(s * 1.6); $1(p.stage, '.ghost').style.opacity = clamp(s * 2); $1(p.stage, '.c1').style.opacity = clamp(s * 2 - 1);
      $1(p.stage, '.lt-back').style.opacity = s; $1(p.stage, '.lp-lit').style.opacity = 1 - s;
      p.stage.classList.toggle('is-lit', s > .5); $1(p.stage, '.lamp').dataset.side = s > .5 ? 0 : 1; names(p, s);
    } }
};
/* The two papers side by side, going by. `gap`: what stands between them, as a share of one. */
function slide(p, s, gap = .04) { const w = 1 + gap; $1(p.stage, '.c0').style.transform = `translateX(${(-s * w * 100).toFixed(3)}%)`; $1(p.stage, '.c1').style.transform = `translateX(${((1 - s) * w * 100).toFixed(3)}%)`; }
function names(p, s) { const [a, b] = p.stage.querySelectorAll('.name'); a.classList.toggle('on', s < .5); b.classList.toggle('on', s >= .5); }
