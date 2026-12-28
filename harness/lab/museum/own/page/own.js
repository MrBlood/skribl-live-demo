/* FIVE MORE WAYS TO GO FROM A DRAWING TO ITS WORDS (Dec 28), each made of nothing but the drawing's own ink. set(p, s): every moment between the two,
   s from 0, the drawing, to 1, the words. `whole`: its words come whole, and do not write themselves. `slide`: a finger drawn across does it by hand. */
const DPR = Math.min(3, devicePixelRatio || 1), PAPER = '#f6f2ea', $1 = (e, q) => e.querySelector(q), SIDES = [DRAWN, WRITTEN], END = SIDES.map(endOf);
const SIGN = {"name":[[[-46.12,-49.35],[-47.74,-47.88],[-49.35,-46.41],[-50.35,-44.3],[-51.35,-42.18],[-52.35,-40.07],[-53.35,-37.95],[-54.35,-35.84],[-55.21,-33.42],[-56.07,-31],[-56.94,-28.58],[-57.8,-26.16],[-58.67,-23.74],[-59.53,-21.32],[-60.39,-18.9],[-61.26,-16.49],[-62.12,-14.07],[-62.99,-11.65],[-63.85,-9.23],[-64.71,-6.81],[-65.58,-4.39],[-66.44,-1.97],[-67.31,0.45],[-68.17,2.87],[-69.03,5.29],[-70.36,7.42],[-71.68,9.55],[-73,11.68],[-74.32,13.81],[-75.64,15.94],[-76.97,18.07],[-78.29,20.2],[-79.61,22.33],[-81.14,23.91],[-82.66,25.5],[-84.19,27.08],[-85.72,28.67],[-87.25,30.26],[-89.21,31.33],[-91.16,32.41],[-93.12,33.49],[-95.08,34.57],[-97.04,35.64],[-99,36.72],[-101.49,36.13],[-103.99,35.54],[-106.49,34.96],[-108.98,34.37],[-109.65,32.17],[-110.31,29.96],[-110.97,27.76],[-111.63,25.56],[-110.45,23.44],[-109.28,21.33],[-108.1,19.21],[-106.93,17.1],[-105.75,14.98],[-103.99,13.22],[-102.23,11.46],[-100.47,9.69],[-98.7,7.93],[-96.94,6.17],[-95.18,4.41],[-93.42,2.64],[-91.65,0.88],[-89.66,-0.41],[-87.66,-1.7],[-85.66,-3],[-83.66,-4.29],[-81.67,-5.58],[-79.56,-6.51],[-77.45,-7.44],[-75.35,-8.37],[-73.24,-9.3],[-71.14,-10.23],[-69.03,-11.16],[-66.86,-11.75],[-64.69,-12.34],[-62.51,-12.93],[-60.34,-13.51],[-58.16,-14.1],[-55.67,-14.61],[-53.17,-15.13],[-50.67,-15.64],[-48.18,-16.16]],[[-86.07,-19.98],[-87.83,-21.35],[-89.6,-22.72],[-91.36,-24.09],[-91.58,-26.51],[-91.8,-28.94],[-92.02,-31.36],[-92.24,-33.78],[-90.77,-35.54],[-89.3,-37.31],[-87.83,-39.07],[-86.37,-40.83],[-84.02,-41.52],[-81.67,-42.2],[-79.32,-42.89],[-76.97,-43.57],[-74.62,-44.26],[-72.26,-44.95],[-70.06,-45.14],[-67.86,-45.34],[-65.66,-45.53],[-63.45,-45.73],[-61.25,-45.92],[-59.05,-46.12],[-56.64,-45.77],[-54.23,-45.42],[-51.82,-45.06],[-49.41,-44.71],[-47,-44.36],[-45.24,-43.57],[-43.48,-42.79],[-41.71,-42.01]],[[-36.43,-6.17],[-37.84,-4.23],[-39.25,-2.29],[-40.66,-0.35],[-42.07,1.59],[-43.48,3.53],[-44.18,5.52],[-44.89,7.52],[-45.59,9.52],[-46.3,11.52],[-47,13.51],[-47.2,15.86],[-47.39,18.21],[-47.59,20.56],[-45.83,21.54],[-44.06,22.52],[-42.3,23.5],[-39.95,22.84],[-37.6,22.18],[-35.25,21.52],[-32.9,20.86],[-31.34,18.89],[-29.79,16.92],[-28.23,14.95],[-26.67,12.98],[-25.12,11.02],[-23.56,9.05],[-22,7.08],[-20.45,5.11],[-18.89,3.14],[-17.33,1.18],[-16.16,-0.83],[-14.98,-2.84],[-13.81,-4.85],[-12.63,-6.85],[-11.46,-8.86],[-10.28,-10.87],[-8.67,-10.43],[-7.05,-9.99],[-8.32,-7.87],[-9.6,-5.74],[-10.87,-3.62],[-12.14,-1.5],[-13.42,0.62],[-14.69,2.74],[-15.96,4.86],[-17.23,6.98],[-18.51,9.11],[-18.9,11.46],[-19.29,13.81],[-19.68,16.16],[-19.83,18.51],[-19.98,20.86],[-18.12,22.03],[-16.25,23.21],[-14.39,24.38],[-12.04,23.7],[-9.69,23.01],[-7.34,22.33],[-5.68,20.91],[-4.01,19.49],[-2.35,18.07],[-0.69,16.65],[0.98,15.23],[2.64,13.81],[3.97,12.12],[5.29,10.43],[6.61,8.74],[7.93,7.05]],[[27.03,-8.23],[26.21,-5.92],[25.39,-3.61],[24.57,-1.3],[23.75,1.01],[22.93,3.32],[22.12,5.62],[21.3,7.93],[20.48,10.24],[19.66,12.55],[18.84,14.86],[18.02,17.16],[17.21,19.47],[16.39,21.78],[15.57,24.09],[17.23,22.16],[18.9,20.24],[20.56,18.31],[22.23,16.39],[23.89,14.46],[25.56,12.53],[27.22,10.61],[28.89,8.68],[30.55,6.76],[32.12,5.09],[33.68,3.43],[35.25,1.76],[36.82,0.1],[38.38,-1.57],[39.95,-3.23],[41.64,-4.19],[43.33,-5.14],[45.02,-6.1],[46.71,-7.05],[48.37,-7.74],[50.04,-8.42],[51.7,-9.11],[52.44,-7.78],[53.17,-6.46],[52.04,-4.41],[50.92,-2.35],[49.79,-0.29],[48.67,1.76],[47.54,3.82],[46.41,5.88],[45.53,7.87],[44.65,9.87],[43.77,11.87],[42.89,13.87],[42.01,15.86],[42.11,17.82],[42.2,19.78],[42.3,21.74],[44.21,23.35],[46.12,24.97],[48.18,24.68],[50.23,24.38],[52.29,24.09],[53.98,22.91],[55.67,21.74],[57.36,20.56],[59.05,19.39],[60.73,17.7],[62.42,16.01],[64.11,14.32],[65.8,12.63],[66.98,10.77],[68.15,8.91],[69.33,7.05]],[[93.71,-9.11],[91.75,-10.09],[89.79,-11.06],[87.83,-12.04],[85.85,-10.72],[83.87,-9.4],[81.89,-8.08],[79.9,-6.76],[78.38,-5.05],[76.85,-3.35],[75.32,-1.65],[73.79,0.06],[72.26,1.76],[71.31,3.67],[70.36,5.58],[69.4,7.49],[68.45,9.4],[68.01,11.68],[67.56,13.95],[67.12,16.23],[66.68,18.51],[68.21,19.92],[69.74,21.33],[71.27,22.74],[72.79,24.15],[74.32,25.56],[76.67,24.75],[79.02,23.94],[81.37,23.13],[83.72,22.33],[85.43,20.86],[87.13,19.39],[88.83,17.92],[90.54,16.45],[92.24,14.98],[93.24,12.87],[94.24,10.75],[95.24,8.64],[96.24,6.52],[97.23,4.41],[97.82,2.5],[98.41,0.59],[98.41,-1.47],[98.41,-3.53],[96.35,-3.53]],[[90.48,9.69],[91.07,11.75],[91.65,13.81],[92.24,15.86],[94,17.33],[95.77,18.8],[97.82,18.65],[99.88,18.51],[101.35,17.33],[102.82,16.16],[104.28,14.98],[105.64,13.4],[106.99,11.81],[108.34,10.22],[109.69,8.64],[111.04,7.05]]],"under":[[-119.57,61.47,5.45],[-118.26,61.1,5.83],[-117.27,61.06,6.52],[-116.03,61.04,6.82],[-114.42,61.0,6.99],[-111.19,60.92,7.34],[-103.04,60.66,7.82],[-84.48,60.09,8.32],[-61.81,59.5,8.89],[-38.91,58.86,9.34],[-16.41,58.1,9.65],[5.19,57.26,9.74],[25.66,56.25,9.94],[45.08,55.06,10.31],[63.65,53.74,10.83],[79.85,52.38,11.46],[93.68,50.93,12.07],[103.87,49.58,12.62],[109.21,48.64,12.94],[112.6,47.85,12.98],[115.04,47.15,13.05],[117.0,46.52,13.21],[118.69,45.93,13.39],[120.33,45.35,13.51],[122.31,44.65,13.5]],"box":{"x0":-118.5664,"x1":118.5664,"y0":-53.35168,"y1":52.47039999999999}};
const cv = (p, cls, w, h) => `<canvas class="${cls}" data-r="${p.dpr}" width="${Math.round(w * p.dpr)}" height="${Math.round(h * p.dpr)}"></canvas>`;
const full = (p, cls) => `<canvas class="${cls}" width="${p.cw}" height="${p.ch}"></canvas>`;
/* A canvas cleared and set to the drawing's own measure. */
const at816 = (p, e) => { const c = e.getContext('2d'), k = p.cw / U; c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, e.width, e.height); c.setTransform(k, 0, 0, k, 0, 0); return c; };
const recolour = (S, m, d) => S.map(([c, q]) => [m[c] || d, q]);
const TRACE = recolour(DRAWN, { '#7c5cff': '#ece5fc', '#ff6f91': '#fbe6ea' }, '#e8e1f5'), show = (e, on) => { e.style.visibility = on ? 'visible' : 'hidden'; };
const toggle = (p, e, s) => { const on_ = s > .5; e.dataset.side = on_ ? 0 : 1; e.setAttribute('aria-label', on_ ? p.names[0] + ', the drawing' : 'Bloob, its words'); };
const wrote = (p) => p.typed ? 7100 : Infinity;

const WAYS = {
  /* ---- 9. The signature ---- */
  sign: { ms: 1750, ease: (x) => mix(x, smooth(x), .6), whole: true, slide: { dir: 1, span: 1.05 }, stirs: true,
    html: (p) => `<div class="paper">${full(p, 'trace')}${full(p, 'c0')}${full(p, 'c1')}${full(p, 'fly')}</div><button type="button" class="signed" data-side="1">${cv(p, 'sig', 74, 44)}</button>`,
    made(p) { paintSide($1(p.stage, '.trace'), TRACE, Infinity, null, 0); const z = p.w > 500 ? 1.5 : 1, b = $1(p.stage, '.signed'); b.style.transform = `scale(${z})`; signed($1(b, '.sig')); },
    leave(p) { p.T = threads(DRAWN, WRITTEN, p.at[0], wrote(p)); if (!p.typed) p.at[1] = END[1]; p.painted[1] = -1; p.paint(); },
    set(p, s) {
      const go = s > 0 && s < 1; show(p.c[0], s === 0); show(p.c[1], s === 1); $1(p.stage, '.trace').style.opacity = clamp(s * 7); const f = $1(p.stage, '.fly'); show(f, go);
      if (go) { const c = at816(p, f); weave(c, p.T || [], s, .42); } toggle(p, $1(p.stage, '.signed'), s);
    } },

  /* ---- 10. Behind the door ---- */
  door: { ms: 1500, ease: inout, whole: false,
    html: (p) => `<div class="paper">${full(p, 'c0')}${full(p, 'c1')}${full(p, 'fly')}</div><button type="button" class="door" data-side="1"></button><button type="button" class="out" data-side="0" aria-label="${p.names[0]}, step back out"></button>`,
    made(p) { const k = p.w / U, b = $1(p.stage, '.door'); b.style.cssText = `left:${380 * k - 24}px;top:${373 * k - 26}px;width:48px;height:52px`; },
    paint(p, k) {
      if (!k) { const c = at816(p, p.c[0]); lit(c, { z: 1, tx: 0, ty: 0, sx: 0, sy: 0 }, 0, part(p.at[0], 6100, 7000)); paintOver(c, DRAWN, p.at[0]); return; }
      const c = at816(p, p.c[1]); inside(c, p, 1);
    },
    set(p, s) { const go = s > 0 && s < 1; show(p.c[0], s === 0); show(p.c[1], s === 1); const f = $1(p.stage, '.fly'); show(f, go); if (go) inside(at816(p, f), p, s); $1(p.stage, '.out').style.display = s === 1 ? '' : 'none'; $1(p.stage, '.door').style.display = s === 0 ? '' : 'none'; $1(p.stage, '.door').setAttribute('aria-label', 'Bloob, its words, behind the door'); } },

  /* ---- 11. The pen goes on ---- */
  pen: { ms: 1150, ease: sine, plays: true, goes: true, bar: true,
    html: (p) => `<div class="paper lt"><i class="lt-back"></i>${full(p, 'trace')}${full(p, 'c0')}${full(p, 'c1')}<i class="nib"></i></div><button type="button" class="waits" data-side="1"></button>`,
    made(p) { paintSide($1(p.stage, '.trace'), recolour(DRAWN, { '#7c5cff': '#e4dcff', '#ff6f91': '#ffdde5' }, '#dcd4f7'), Infinity, null, 0); },
    spot(p, s) {      // where the pen is: on the line it draws; waiting where the words begin; crossing; on the words
      const home = [WRITTEN[0][1][0], WRITTEN[0][1][1]], tip = (S, t) => { let q = null; for (const [, a] of S) { if (a[3] > t) break; for (let i = 0; i < a.length && a[i + 3] <= t; i += 4) q = a, q.i = i; } return q ? [q[q.i], q[q.i + 1]] : null; };
      const d = tip(DRAWN, p.at[0]) || [DRAWN[0][1][0], DRAWN[0][1][1]], w = p.at[1] > 0 && tip(WRITTEN, p.at[1]) || home;
      if (s <= 0) return p.at[0] >= END[0] ? home : d; if (s >= 1) return p.at[1] >= END[1] ? [w[0] + 16, w[1]] : w;
      const a = p.crossFrom || home, b = p.side === 1 ? w : home, q = smooth(s), h = 60 * Math.sin(Math.PI * q); return p.side === 1 ? [mix(home[0], b[0], q), mix(home[1], b[1], q) - h] : [mix(a[0], home[0], q), mix(a[1], home[1], q) - h];
    },
    leave(p) { p.crossFrom = p.at[0] >= END[0] && !p.justDrew ? [WRITTEN[0][1][0], WRITTEN[0][1][1]] : this.spot(p, 0); p.justDrew = false; },
    set(p, s) {
      p.c[0].style.opacity = 1 - clamp(s * 1.5); $1(p.stage, '.trace').style.opacity = clamp(s * 1.6); $1(p.stage, '.lt-back').style.opacity = s; p.c[1].style.opacity = p.side === 1 ? clamp(s * 1.6 - .5) : s < 1 ? 0 : 1;
      this.nib(p, s); toggle(p, $1(p.stage, '.waits'), s);
    },
    nib(p, s) { const [x, y] = this.spot(p, s), k = p.w / U; $1(p.stage, '.nib').style.opacity = p.typed && s === 1 ? 0 : 1; $1(p.stage, '.nib').style.transform = `translate(${(x * k).toFixed(2)}px,${(y * k).toFixed(2)}px)`; $1(p.stage, '.waits').style.transform = `translate(${(x * k).toFixed(2)}px,${(y * k).toFixed(2)}px)`; },
    tick(p) { this.nib(p, p.s); } },

  /* ---- 12. A line goes for a walk ---- */
  walk: { ms: 1500, ease: sine, slide: { dir: -1, span: 1 },
    html: (p) => `<div class="paper long">${full(p, 'c0')}${full(p, 'c1')}${full(p, 'fly')}</div><button type="button" class="tail r" data-side="1">${cv(p, 'tl', 16, 14)}</button><button type="button" class="tail l" data-side="0">${cv(p, 'tl', 16, 14)}</button>`,
    made(p) { const k = p.w / U; p.stage.querySelectorAll('.tail').forEach((b, i) => { b.style.top = ((i ? 428 : 432) * k - 22).toFixed(1) + 'px'; tail($1(b, '.tl'), i); }); p.road = road(); },
    set(p, s) {
      const x = -s * p.w; p.c[0].style.transform = `translate3d(${x.toFixed(2)}px,0,0)`; p.c[1].style.transform = `translate3d(${(x + p.w).toFixed(2)}px,0,0)`;
      const e = $1(p.stage, '.fly'), c = at816(p, e); show(e, s > 0); if (s > 0) { c.translate(-s * U, 0); const R = p.road, to = part(s, 0, .9) * (R.length - 1); c.lineCap = 'round'; c.strokeStyle = '#1f1b2e'; for (let i = 1; i <= to; i++) { c.lineWidth = R[i][2]; c.beginPath(); c.moveTo(R[i - 1][0], R[i - 1][1]); c.lineTo(R[i][0], R[i][1]); c.stroke(); } }
      const [r, l] = p.stage.querySelectorAll('.tail'); r.style.opacity = 1 - part(s, 0, .12); r.style.pointerEvents = s < .5 ? '' : 'none'; l.style.opacity = part(s, .9, 1); l.style.pointerEvents = s > .5 ? '' : 'none'; r.setAttribute('aria-label', 'Bloob, its words'); l.setAttribute('aria-label', p.names[0] + ', the drawing');
    } },

  /* ---- 13. A wash of colour ---- */
  wash: { ms: 1500, ease: (x) => mix(x, sine(x), .7), whole: true, paints: true, leave(p) { if (!p.side && p.under !== p.at[0]) { p.under = p.at[0]; this.paint(p, 1); } },
    html: (p) => `<div class="paper">${full(p, 'c0')}${full(p, 'fly')}</div><button type="button" class="dab" data-side="1">${cv(p, 'db', 44, 44)}</button>`,
    made(p) {
      const mk = () => { const e = document.createElement('canvas'); e.width = p.cw; e.height = p.ch; return e; }; p.look = mk(); p.body = mk(); p.c[1] = mk(); p.hand = [];
      const b = $1(p.stage, '.dab'); b.style.transform = `scale(${p.w > 500 ? 1.4 : 1})`; brushDab($1(b, '.db')); p.path = sweeps(p.typed ? 3 : 4, p.typed); p.long = p.path.reduce((a, q) => a + q.x1 - q.x0 + 60, 0);
    },
    paint(p, k) {
      if (!k) return paintSide(p.c[0], DRAWN, p.at[0], null, 0);
      const c = at816(p, p.look), g = c.createLinearGradient(0, 120, U, 470); g.addColorStop(0, '#6a47ec'); g.addColorStop(.5, '#6f4df0'); g.addColorStop(1, '#5f3ce0'); c.fillStyle = g; c.fillRect(0, 0, U, V);
      c.lineWidth = 2.6; c.lineCap = 'round'; for (const q of p.path) for (let h = 0; h < HAIRS; h += 1) { const d = NOISE[(h * 7 + q.n * 13) % 64] - .5; if (Math.abs(d) < .2) continue; c.strokeStyle = d > 0 ? 'rgba(255,255,255,.085)' : 'rgba(38,8,130,.16)'; hair(c, q, h, q.x0 - 60, q.x1 + 60); c.stroke(); }
      paintOver(c, recolour(DRAWN, { '#7c5cff': '#7d5ef4', '#ff6f91': '#9a55d8' }, '#4b2cc0'), p.under == null ? Infinity : p.under); paintOver(c, recolour(WRITTEN, {}, '#fffdf8'), wrote(p)); if (p.typed) caret(c, '#e2d9ff'); if (p.s) this.set(p, p.s);
    },
    /* Only what the brush has just gone over is painted, and only what it goes back over is lifted. */
    set(p, s) {
      const f = $1(p.stage, '.fly'), used = p.hand.length > 1, any = s > 0 || used; show(f, any); toggle(p, $1(p.stage, '.dab'), s); const B = p.body.getContext('2d');
      if (!any) { if (p.did || p.laid) { at816(p, p.body); p.did = p.laid = 0; } return; }
      B.setTransform(p.cw / U, 0, 0, p.cw / U, 0, 0); B.lineCap = 'round'; B.strokeStyle = '#000'; const was = p.did || 0; p.did = s;
      if (s !== was) {
        const back = s < was; B.globalCompositeOperation = back ? 'destination-out' : 'source-over'; B.lineWidth = back ? 7 : 4.1; let gone = 0; const all = p.path.map((q) => { const w = q.x1 - q.x0 + 60, r = [q, w, gone]; gone += w; return r; }); if (back) all.reverse();
        for (const [q, w, from] of all) {
          const g = (v) => clamp((p.long * v - from) / w), a = g(Math.min(s, was)), b = g(Math.max(s, was)); if (a === b) continue;
          for (let h = 0; h < HAIRS; h++) { const l = q.x0 - 22 * NOISE[(h * 5 + q.n * 11) % 64], r = q.x1 + 26 * NOISE[(h * 3 + q.n * 17 + 9) % 64], [x0, x1] = q.n % 2 ? [mix(r, l, b), mix(r, l, a)] : [mix(l, r, a), mix(l, r, b)]; hair(B, q, h, x0 - (back ? 0 : 1), x1 + (back ? 0 : 1)); B.stroke(); }
          if (back && q.n) { const u = p.path[q.n - 1]; B.globalCompositeOperation = 'source-over'; B.lineWidth = 4.1; for (let h = HAIRS - 4; h < HAIRS; h++) { hair(B, u, h, u.x0 - 22 * NOISE[(h * 5 + u.n * 11) % 64], u.x1 + 26 * NOISE[(h * 3 + u.n * 17 + 9) % 64]); B.stroke(); } B.globalCompositeOperation = 'destination-out'; B.lineWidth = 7; }      // (the line above keeps its own foot)
        }
      }
      B.globalCompositeOperation = 'source-over'; B.lineWidth = 4.9; for (let i = Math.max(1, p.laid || 1); i < p.hand.length; i++) for (let h = 0; h < HAIRS; h++) { if (i < 1 + 3 * NOISE[(h * 5) % 64]) continue; const v = (h / (HAIRS - 1) - .5) * 104; B.beginPath(); B.moveTo(p.hand[i - 1][0] + v * .2, p.hand[i - 1][1] + v); B.lineTo(p.hand[i][0] + v * .2, p.hand[i][1] + v); B.stroke(); } p.laid = p.hand.length;
      f.style.opacity = p.side === 1 && used ? part(s, 0, .35) : p.dry == null ? 1 : p.dry;
      const c = f.getContext('2d'); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, f.width, f.height); c.drawImage(p.body, 0, 0); c.globalCompositeOperation = 'source-in'; c.drawImage(p.look, 0, 0); c.globalCompositeOperation = 'source-over';
    } }
};

function paintOver(c, S, at) { c.lineCap = c.lineJoin = 'round'; for (const [col, p] of S) { if (p[3] > at) break; c.strokeStyle = c.fillStyle = col; c.beginPath(); c.arc(p[0], p[1], p[2] / 2, 0, 7); c.fill(); for (let i = 4; i < p.length && p[i + 3] <= at; i += 4) { c.lineWidth = (p[i + 2] + p[i - 2]) / 2; c.beginPath(); c.moveTo(p[i - 4], p[i - 3]); c.lineTo(p[i], p[i + 1]); c.stroke(); } } }
function caret(c, col) { let t = null; for (const [, p] of WRITTEN) { if (p[3] > 7100) break; for (let i = 0; i < p.length && p[i + 3] <= 7100; i += 4) t = p[i]; } c.fillStyle = col; c.fillRect(t + 12, 314, 4.4, 48); }

/* A name, signed once with a finger, small and a little aslant, and the stroke under it. */
function signed(e) {
  const c = e.getContext('2d'), r = +e.dataset.r; c.setTransform(r, 0, 0, r, 0, 0); c.clearRect(0, 0, 74, 44); c.translate(37, 21); c.rotate(-.1); const k = .238; c.scale(k, k); c.lineCap = c.lineJoin = 'round'; c.strokeStyle = '#5d3ce0';
  for (const s of SIGN.name) for (let i = 1; i < s.length; i++) { const f = i / s.length; c.lineWidth = 5.4 + 2.6 * Math.sin(Math.PI * f); c.beginPath(); c.moveTo(...s[i - 1]); c.lineTo(...s[i]); c.stroke(); }
  for (let i = 1; i < SIGN.under.length; i++) { const a = SIGN.under[i - 1], b = SIGN.under[i]; c.lineWidth = Math.max(3.4, (a[2] + b[2]) / 2 * .8); c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke(); }
}

/* There is a light on behind the door. */
const DOOR = { x: 380.2, y: 372.5, z: 35.5 }, INNER = [[369.4, 353.2], [390.9, 353.2], [391.4, 398.5], [369, 398.5]], GLOW = [rgb('#d6c6ff'), rgb('#f5f1ff')];
function lit(c, v, s, a) { if (a <= 0) return; c.globalAlpha = a; c.fillStyle = shade(GLOW[0], GLOW[1], s); c.beginPath(); INNER.forEach(([x, y], i) => { const X = (x - v.tx) * v.z + v.sx, Y = (y - v.ty) * v.z + v.sy; if (i) c.lineTo(X, Y); else c.moveTo(X, Y); }); c.closePath(); c.fill(); c.globalAlpha = 1; }
function inside(c, p, s) {
  const z = Math.pow(DOOR.z, s), f = (z - 1) / (DOOR.z - 1), g = mix(s, f, .5), v = { z, tx: DOOR.x, ty: DOOR.y, sx: mix(DOOR.x, U / 2, g), sy: mix(DOOR.y, V / 2, g) };
  c.fillStyle = PAPER; c.fillRect(0, 0, U, V); lit(c, v, smooth(part(s, .3, 1)), part(p.at[0], 6100, 7000)); near(c, DRAWN, p.at[0], v, U, V);
  if (z > 3 && p.at[1] > 0) { const k = z / DOOR.z; near(c, WRITTEN, p.at[1], { z: k, tx: 346, ty: 303, sx: v.sx, sy: v.sy }, U, V); if (p.typed && s === 1) { c.save(); c.translate(U / 2 - 346, V / 2 - 303); caret(c, '#7c5cff'); c.restore(); } }
}

/* The line that walks: from where the ground ends, off the paper, on to the next, and up into the first letter. */
function road() {
  const g = DRAWN[0][1], n = g.length, a = [g[n - 4], g[n - 3]], b = [U + WRITTEN[0][1][0], WRITTEN[0][1][1]], C = [[a, [818, 438], [846, 446], [858, 420]], [[858, 420], [868, 398], [866, 366], [853, 330]], [[853, 330], [838, 288], [836, 236], [852, 208]], [[852, 208], [860, 196], [874, 192], b]], R = [];
  C.forEach((q, i) => { for (let j = i ? 1 : 0; j <= 60; j++) { const t = j / 60, m = 1 - t, f = (k) => m * m * m * q[0][k] + 3 * m * m * t * q[1][k] + 3 * m * t * t * q[2][k] + t * t * t * q[3][k], u = (i * 60 + j) / 240; R.push([f(0), f(1), mix(g[n - 2], 4, part(u, 0, .15)) + 2.6 * Math.sin(Math.PI * u) ** 2]); } }); return R;
}
function tail(e, left) { const c = e.getContext('2d'), r = +e.dataset.r; c.setTransform(r, 0, 0, r, 0, 0); if (left) { c.translate(16, 0); c.scale(-1, 1); } c.lineCap = 'round'; c.strokeStyle = '#6d4cf0'; for (let i = 1; i <= 24; i++) { const f = (t) => [1.5 + 11.5 * t, 7 + 2.6 * Math.sin(t * 5.2) * (1 - t * .3)], a = f((i - 1) / 24), b = f(i / 24); c.lineWidth = 3.1 - 1.9 * i / 24; c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke(); } }

/* A broad flat brush: its hairs, side by side, each a little longer or shorter than the next. A sweep of it lies over each line of the writing. */
const HAIRS = 23, NOISE = Array.from({ length: 64 }, (_, i) => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); });
function sweeps(lines, typed) { return Array.from({ length: lines }, (_, i) => { const L = LINES[i]; return { n: i, x0: L.x - 30, x1: L.x + (typed && i === 2 ? 128 : L.wide) + 24, y: L.y - 14 }; }); }
function hair(c, q, h, x0, x1) { const v = (h / (HAIRS - 1) - .5) * 71; c.beginPath(); for (let i = 0; i <= 18; i++) { const x = mix(x0, x1, i / 18), y = q.y + v + 2.6 * Math.sin(x * .011 + q.n * 1.7) + .7 * Math.sin(x * .05 + h * 2.1); if (i) c.lineTo(x, y); else c.moveTo(x, y); } }
function brushDab(e) { const c = e.getContext('2d'), r = +e.dataset.r; c.setTransform(r, 0, 0, r, 0, 0); c.lineCap = 'round'; c.lineWidth = 1.75; for (let h = 0; h < 9; h++) { const y = 19 + h * 1.5; c.strokeStyle = ['#6d4af0', '#5f3ce0', '#7452f2'][h % 3]; c.beginPath(); c.moveTo(11 + 4 * NOISE[h * 5 + 2], y + .8); c.quadraticCurveTo(23, y - 1.2, 32 + 4.5 * NOISE[h * 7 + 5], y - .4); c.stroke(); } }
