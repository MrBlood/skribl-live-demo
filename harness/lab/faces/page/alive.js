/* A FACE THAT IS ALIVE (Dec 31), three ways, after it has drawn itself: it blinks, it is a Flip, its lines breathe. A trial: nothing here is Blooby's yet.
 * A face is its lines, as the Pad kept them, and for a blink the lines drawn once more over it, with which of the first ones went for them.
 *   const f = Alive(canvas, face, { size: 112, way: 'blinks' }); f.play(3)   it draws itself in three seconds, and lives
 *   f.press(), f.release()   a finger on it. f.stop(). Its clock is the page's own frames, so a page whose time is held can film it. */
const Alive = (() => {
  const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const ease = (t) => t < .5 ? 2 * t * t : 1 - 2 * (1 - t) * (1 - t), rnd = (a, b) => a + Math.random() * (b - a);

  /* A line is { c: colour, e: rubbed out, p: [x, y, width, ms, ...] } in a circle a thousand wide. */
  function line(g, l, to = l.p.length, from = 0) {
    const p = l.p; g.globalCompositeOperation = l.e ? 'destination-out' : 'source-over'; g.strokeStyle = g.fillStyle = l.e ? '#000' : l.c; g.lineCap = g.lineJoin = 'round';
    if (!from) { g.beginPath(); g.arc(p[0], p[1], p[2] / 2, 0, 7); g.fill(); }
    for (let i = Math.max(4, from); i < to; i += 4) { g.lineWidth = p[i + 2]; g.beginPath(); g.moveTo(p[i - 4], p[i - 3]); g.lineTo(p[i], p[i + 1]); g.stroke(); }
    g.globalCompositeOperation = 'source-over';
  }
  const lid = (n) => { const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d'); g.scale(n / 1000, n / 1000); return [c, g]; };
  function picture(lines, n) { const [c, g] = lid(n); lines.forEach((l) => line(g, l)); return c; }

  /* What a line drawn over a face takes the place of: every line it touches that is no bigger than it could be, and whatever lies inside those. */
  const box = (l) => { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (let i = 0; i < l.p.length; i += 4) { const r = l.p[i + 2] / 2; a = Math.min(a, l.p[i] - r); b = Math.min(b, l.p[i + 1] - r); c = Math.max(c, l.p[i] + r); d = Math.max(d, l.p[i + 1] + r); } return [a, b, c, d]; };
  function under(base, over) {
    const gone = new Set();
    over.filter((l) => !l.e).forEach((n) => {
      const N = box(n), w = Math.max(N[2] - N[0], N[3] - N[1]); if (w < 24) return; let U = null;
      base.forEach((l, i) => {
        const B = box(l); if (B[2] - B[0] > 1.9 * w || B[3] - B[1] > 1.9 * w || B[2] < N[0] || B[0] > N[2] || B[3] < N[1] - w * .6 || B[1] > N[3] + w * .3) return; let near = 1e9;
        for (let a = 0; a < l.p.length; a += 4) for (let b = 0; b < n.p.length; b += 8) near = Math.min(near, Math.hypot(l.p[a] - n.p[b], l.p[a + 1] - n.p[b + 1]) - (l.p[a + 2] + n.p[b + 2]) / 2);
        if (near < w * .05) { gone.add(i); U = U ? [Math.min(U[0], B[0]), Math.min(U[1], B[1]), Math.max(U[2], B[2]), Math.max(U[3], B[3])] : B; }
      });
      if (U) base.forEach((l, i) => { const B = box(l); if (B[0] >= U[0] - 3 && B[1] >= U[1] - 3 && B[2] <= U[2] + 3 && B[3] <= U[3] + 3) gone.add(i); });
    });
    return [...gone];
  }
  /* Where the two differ, as the places a lid comes down in: an eye each, not one band across them both. */
  function places(base, over, gone) {
    const all = over.concat(gone.map((i) => base[i])).filter((l) => l.p.length).map(box), out = [];
    all.forEach((b) => { let u = b; for (let k = 0; k < out.length;) { const o = out[k]; if (u[0] < o[2] + 8 && u[2] > o[0] - 8 && u[1] < o[3] + 8 && u[3] > o[1] - 8) { u = [Math.min(u[0], o[0]), Math.min(u[1], o[1]), Math.max(u[2], o[2]), Math.max(u[3], o[3])]; out.splice(k, 1); k = 0; } else k++; } out.push(u); });
    return out;
  }
  /* The same lines by the same hand a moment later: each strays a little, slowly, along itself. */
  function again(lines, k, far) {
    return lines.map((l, n) => { const p = l.p.slice(), a = n * 1.7 + k * 2.4, b = n * 2.9 + k * 4.1; let s = 0; for (let i = 0; i < p.length; i += 4) { if (i) s += Math.hypot(l.p[i] - l.p[i - 4], l.p[i + 1] - l.p[i - 3]);
      p[i] += far * (Math.sin(s / 62 + a) + .6 * Math.sin(s / 27 + b)); p[i + 1] += far * (Math.cos(s / 71 + b) + .6 * Math.sin(s / 31 + a)); p[i + 2] *= 1 + .05 * Math.sin(s / 45 + a + b); } return { c: l.c, e: l.e, p }; });
  }

  return Object.assign((canvas, face, o = {}) => {
    const D = Math.min(3, o.dpr || devicePixelRatio || 1), n = Math.round((o.size || 112) * D), g = canvas.getContext('2d'); canvas.width = canvas.height = n;
    let way = o.way || 'blinks', raf = 0, mode = '', t0 = 0, q = 0, held = false, next = 0, shut = 0, page = 0, turns = 0, twice = false, secs = 3, made = {};
    const get = (k, f) => made[k] || (made[k] = f()), base = () => way === 'moves' && face.pages ? face.pages[0] : face.base;
    const open = () => get('open' + (way === 'moves' ? 'm' : ''), () => picture(base(), n)), closed = () => get('shut', () => picture(face.base.filter((l, i) => !face.gone.includes(i)).concat(face.over), n));
    const put = (c) => { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, n, n); g.drawImage(c, 0, 0); };

    /* A lid, `v` of the way down: the shut one shows above its edge, the open one below it, and the line of the lashes rides on the edge to where it was drawn. */
    const flat = (l) => { const b = box(l); return !l.e && b[3] - b[1] < .5 * (b[2] - b[0]) && b[2] - b[0] > 40; };
    function lids(v) {
      if (v <= 0) return put(open()); if (v >= 1) return put(closed()); put(open()); const k = n / 1000, P = get('places', () => places(face.base, face.over, face.gone));
      const lash = get('lash', () => P.map(([a, , c]) => { const f = face.over.filter((l) => { const b = box(l); return flat(l) && b[0] >= a - 2 && b[2] <= c + 2 && b[2] - b[0] > .42 * (c - a); }); return f.filter((l) => l.c === f[f.length - 1].c); })), own = new Set(lash.flat());
      const bare = get('bare', () => picture(face.base.filter((l, i) => !face.gone.includes(i)).concat(face.over.filter((l) => !own.has(l))), n));
      P.forEach(([a, b, c, d], at) => {
        const h = d - b, w = c - a, y = b + h * v, bow = h * .34 * (1 - 2 * v); g.save(); g.scale(k, k); g.beginPath(); g.moveTo(a - 4, b - 4); g.lineTo(c + 4, b - 4); g.lineTo(c + 4, y + bow); g.quadraticCurveTo(a + w / 2, y - bow, a - 4, y + bow); g.closePath(); g.save(); g.clip();
        g.clearRect(a - 4, b - 4, w + 8, h + 8); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(bare, 0, 0); g.restore();
        lash[at].forEach((l) => { const p = l.p.slice(); for (let i = 0; i < p.length; i += 4) { const u = (p[i] - a) / w; p[i + 1] = Math.min(p[i + 1], y + bow * (1 - 4 * u * (1 - u))); } line(g, { c: l.c, p }); }); g.restore();
      });
    }

    /* It draws itself: every pause cut to a twentieth of a second, as a face's are, and the whole in `secs`. */
    function lay() {
      const pts = []; let t = 0, was = null; base().forEach((l, i) => { for (let j = 0; j < l.p.length; j += 4) { const at = l.p[j + 3]; if (was !== null && at > was) t += Math.min(50, at - was); was = at; pts.push([i, j, t]); } });
      const [c, cg] = lid(n); return { pts, all: t || 1, c, cg, i: 0 };
    }
    let run = null;
    function drawing(at) {
      const upto = Math.min(1, at / (secs * 1000)) * run.all; while (run.i < run.pts.length && run.pts[run.i][2] <= upto) { const [i, j] = run.pts[run.i++]; line(run.cg, base()[i], j + 4, j); } put(run.c); return at < secs * 1000;
    }

    /* What it does between: a blink every few seconds, now and then two; or its pages, twice through and now and then again; or its lines, always. */
    const wait = (t, first) => { next = t + (first ? 650 : way === 'moves' ? 6500 : rnd(3200, 7200)); };
    function blink(t, soft) { mode = 'down'; t0 = t; shut = soft ? 0 : 70; }
    function frame(t) {
      raf = 0;
      if (mode === 'start') { t0 = t; mode = 'draw'; }
      if (mode === 'draw') { if (!drawing(t - t0)) { mode = 'rest'; run = null; put(open()); wait(t, true); canvas.dispatchEvent(new Event('drawn')); } }
      else if (way === 'blinks' && face.over) {
        const DOWN = held ? 120 : 78, UP = held || shut === 0 ? 210 : 135;
        if (mode === 'rest' && t >= next) { twice = Math.random() < .2; blink(t); }
        if (mode === 'down') { q = Math.min(1, (t - t0) / DOWN); lids(ease(q)); if (q >= 1) { mode = 'shut'; t0 = t; } }
        else if (mode === 'shut') { if (!held && t - t0 >= shut) { mode = 'up'; t0 = t; } }
        else if (mode === 'up') { q = 1 - Math.min(1, (t - t0) / UP); lids(ease(q)); if (q <= 0) { mode = 'rest'; if (twice) { twice = false; next = t + 90; } else wait(t); } }
      } else if (way === 'moves' && face.pages) {
        if (mode === 'rest' && t >= next) { mode = 'pages'; t0 = t; turns = made.met ? 1 : 2; made.met = true; }
        if (mode === 'pages') { const i = Math.floor((t - t0) / 125), N = face.pages.length; if (i >= N * turns) { mode = 'rest'; put(open()); wait(t); } else if (i !== page) { page = i; put(get('p' + i % N, () => picture(face.pages[i % N], n))); } }
      } else if (way === 'breathes') {
        const i = Math.floor((t - next + 650) / 150); if (i !== page) { page = i; const k = ((i % 4) + 4) % 4; put(k ? get('b' + k, () => picture(again(face.base, k, 2.6), n)) : open()); }
      }
      if (mode && !(way === 'now' && mode === 'rest')) raf = requestAnimationFrame(frame);
    }
    const go = () => { if (!raf) raf = requestAnimationFrame(frame); };
    return {
      play(s) { secs = s || secs; held = false; made.met = false; page = -1; if (still()) { mode = ''; return put(open()); } run = lay(); mode = 'start'; go(); },
      live() { held = false; made.met = false; page = -1; put(open()); if (still()) { mode = ''; return; } mode = 'rest'; next = performance.now() + 650; go(); },      // drawn already: only the living
      way(w) { way = w; made.places = null; q = 0; },
      press() { if (!mode || mode === 'draw' || mode === 'start') return; if (way === 'blinks' && face.over) { held = true; if (mode === 'rest' || mode === 'up') { t0 = performance.now() - (mode === 'up' ? q * 120 : 0); mode = 'down'; shut = 0; } } else if (way === 'moves' && mode === 'rest') next = 0; },
      hello() { if (mode === 'rest') next = 0; },
      release() { if (held) { held = false; shut = 60; } },
      stop() { cancelAnimationFrame(raf); raf = 0; mode = ''; }, get mode() { return mode; }, lids, open, closed,
    };
  }, { under, places, picture, line, box, again });
})();
if (typeof window !== 'undefined') window.Alive = Alive;
