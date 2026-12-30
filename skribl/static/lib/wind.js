/* THE WIND, one of the ways a drawing's words can come once its maker's name is touched (FUTURE.md 6az; the owner's yes of Dec 28). A gust comes over the
 * paper from the left: what is drawn leans with it, lets go, and streams across as threads; and the threads come in again and settle as the words, a line of
 * writing at a time. Touched again the wind turns, and takes them back.
 *
 * ANY DRAWING, two things at once:
 *   ITS LINES, the ones there are to see (lib/inklift.js flock). Each lets go from its end and all along it, whatever words it is to be; what of it is written
 *     on one line of writing flies as one thread, and is in one word and the next only as it settles. Nothing goes against the wind: what has further to go
 *     than the paper is wide goes off it on the one side and comes in on the other.
 *   WHAT IS LEFT OF THE PICTURE once they are out of it: a photo, paint, the lines there were too many of. It comes off in strands, each as fine as a thread,
 *     sliding, thinning and gone: sums for every dot of it, so the screen's own chip does them (WebGL); where there is none to ask, it goes as it stands. A
 *     photo has threads of its own to give too, in the colours that are there, and they are the words.
 * It is measured in the screen's own px, so the air is the same over a small paper as over a large one; and in full screen it blows across the whole glass.
 * All of it is one sum of how far it has come, so a touch on the way turns it round where it is.
 *
 * lib/inklift.js runs it (its clock, turning round on the way, its landing); nothing here knows of a page or a post.
 */
(function (global) {
  'use strict';
  var I = global.SkriblInkLift && global.SkriblInkLift.own, W = global.SkriblBloobWatch;
  if (!I || !W) return;
  var mix = I.mix, part = I.part, smooth = I.smooth, sin = Math.sin, PI = Math.PI;
  // From when the gust has got to the paper's far side, and how long what it comes to takes to lean; from when the first of it lets go; by when the last of it is down.
  var CROSSES = 0.08, LEANS = 0.07, GOES = 0.1, DOWN = 0.95;
  // In px: how far over it bends what stands at the paper's head; how far up it carries it, and how far up and down; how thick a thread is in the air; and past an edge, how far.
  var BENDS = 7.5, LIFTS = 26, WAVES = 8, THREAD = 2.3, PAST = 10;

  // THE AIR, there and then: how far over it bends what has not let go, a share of BENDS (x, y: shares of the paper; the words, once they are down, as well);
  // and how far up or down it carries what has, a share of WAVES (x, y: px).
  function bend(x, y, s, words) { var q = words ? 1 - s : s, a = CROSSES * (words ? 1 - x : x); return smooth(part(q, a, a + LEANS)) * (0.35 + 0.65 * (1 - y)) * (1 + 0.24 * sin(x * 9 - s * 60)); }
  function wave(x, y, s) { return sin(2 * PI * (x / 172 - s * 6.2) + y * 0.013) + 0.42 * sin(2 * PI * (x / 73 - s * 9.4) + y * 0.021 + 1.3); }

  /* THE THREADS OF A PHOTO: from edge to edge of it, in the colours that are there; none where there is only paper. */
  function woven(pic, size, ground) {
    var R = 18, C = 5, N = 6, e = I.canvas(C * N, R), c = e.getContext('2d', { willReadFrequently: true }), out = [], d, r, k, i;
    c.imageSmoothingQuality = 'high'; c.drawImage(pic, 0, 0, C * N, R);
    d = c.getImageData(0, 0, C * N, R).data;
    for (r = 0; r < R; r++) for (k = 0; k < C; k++) {
      i = (r * C * N + k * N + (r * 5 + k * 3) % N) * 4;
      if (Math.abs(d[i] - ground[0]) + Math.abs(d[i + 1] - ground[1]) + Math.abs(d[i + 2] - ground[2]) > 40)
        out.push({ color: 'rgb(' + d[i] + ',' + d[i + 1] + ',' + d[i + 2] + ')', lent: true, pts: [0, 1].map(function (j) { return { x: size[0] * (k + j) / C, y: size[1] * (r + 0.5) / R, size: 0.2 }; }) });
    }
    return out;
  }
  // Where a line was taken out of a picture there is what is round it: smaller and smaller pictures of it, laid under it. And whether there is anything on it but its paper.
  function filled(e, ground) {
    var c = e.getContext('2d'), all = [e], k, t;
    for (k = 1; k < 7; k++) { t = I.canvas(e.width >> k, e.height >> k); t.getContext('2d').drawImage(all[k - 1], 0, 0, t.width, t.height); all.push(t); }
    c.globalCompositeOperation = 'destination-over';
    all.slice(1).forEach(function (t) { c.drawImage(t, 0, 0, e.width, e.height); t.width = t.height = 0; });
    c.fillStyle = 'rgb(' + ground.slice(0, 3).join() + ')'; c.fillRect(0, 0, e.width, e.height); c.globalCompositeOperation = 'source-over';
  }
  function anything(e, ground) {
    var t = I.canvas(96, 96 * e.height / e.width), c = t.getContext('2d', { willReadFrequently: true }), d, i;
    c.imageSmoothingQuality = 'high'; c.drawImage(e, 0, 0, t.width, t.height);
    try { d = c.getImageData(0, 0, t.width, t.height).data; } catch (x) { return true; }
    for (i = 0; i < d.length; i += 4) if (Math.abs(d[i] - ground[0]) + Math.abs(d[i + 1] - ground[1]) + Math.abs(d[i + 2] - ground[2]) > 18) return true;
    return false;
  }

  /* WHAT IS LEFT OF THE PICTURE, coming off in strands: `a` as it was, which is what there is where the gust has not come to yet; `b` with its lines taken
     out. A strand is some three px of it: it lets go when the lock it is in does, slides off drawing itself out, and thins to nothing. null, and there is no
     chip to ask. */
  var POINT = 'attribute vec2 p;varying vec2 v;void main(){v=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}';
  var DOT = 'precision highp float;varying vec2 v;uniform sampler2D a,b;uniform vec2 z,d;uniform vec3 g;uniform float e;float s=0.;' +
    'float S(float x){x=clamp(x,0.,1.);return x*x*(3.-2.*x);}float H(float n){return fract(sin(n*12.9898)*43758.5453);}' +
    'void main(){s=d.x;vec2 q=v*z;float X=v.x,air=S((s-.1)/.2)*(1.-S((s-.78)/.2))*S(min(q.y,z.y-q.y)/24.),' +
    'l=d.y*' + BENDS.toFixed(1) + '*S((s-' + CROSSES + '*X)/' + LEANS + ')*(.35+.65*(1.-v.y))*(1.+.24*sin(X*9.-s*60.)),' +
    'w=sin(6.2832*(q.x/172.-s*6.2)+q.y*.013)+.42*sin(6.2832*(q.x/73.-s*9.4)+q.y*.021+1.3),' +
    'y=q.y-' + WAVES.toFixed(1) + '*air*w,n=y/3.4+.9*sin(y*.21)+.6*sin(y*.083+2.),k=floor(n),' +
    't=(s-' + GOES + '-.07-.07*(.6*sin(k*.31)+.4*sin(k*.83+1.))-.018*H(k))/.42,D=pow(clamp(t,0.,1.),1.7)*1.25,' +
    'x=(q.x-D*z.x-l*(t>0.?1.-S(D*40.):1.))/(1.+2.4*D),' +
    'm=(1.-S((D-.02)/.55))*(1.-S((X-.68)/.3)*S(D*14.))*mix(1.,S(x/(34.+40.*H(k+9.))),S(D*60.));' +
    'vec3 o=texture2D(b,vec2(x,y)/z).rgb;' +
    'if(t>0.)o=mix(g,o,smoothstep(m+e,m-e,abs(fract(n)-.5)*2.)*S(m*4.));' +
    'gl_FragColor=vec4(s>' + CROSSES + '*X?o:texture2D(a,v).rgb,1.);}';

  function coming(e, a, b, z, ground) {
    var gl = null, g, at = {};
    try { gl = e.getContext('webgl', { alpha: false, antialias: false, depth: false, stencil: false }); } catch (x) { /* (none) */ }
    if (!gl || gl.isContextLost() || Math.max(e.width, e.height) > gl.getParameter(gl.MAX_TEXTURE_SIZE)) return null;
    g = gl.createProgram();
    [[gl.VERTEX_SHADER, POINT], [gl.FRAGMENT_SHADER, DOT]].forEach(function (q) { var s = gl.createShader(q[0]); gl.shaderSource(s, q[1]); gl.compileShader(s); gl.attachShader(g, s); });
    gl.linkProgram(g);
    if (!gl.getProgramParameter(g, gl.LINK_STATUS)) return null;
    gl.useProgram(g);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(gl.getAttribLocation(g, 'p'), 2, gl.FLOAT, false, 0, 0);
    [a, b].forEach(function (pic, i) {
      gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
      [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR]].forEach(function (q) { gl.texParameteri(gl.TEXTURE_2D, q[0], q[1]); });
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, pic);
      gl.uniform1i(gl.getUniformLocation(g, 'ab'.charAt(i)), i);
    });
    ['z', 'g', 'd', 'e'].forEach(function (s) { at[s] = gl.getUniformLocation(g, s); });
    gl.viewport(0, 0, e.width, e.height);
    gl.uniform2f(at.z, z[0], z[1]); gl.uniform3f(at.g, ground[0] / 255, ground[1] / 255, ground[2] / 255); gl.uniform1f(at.e, Math.max(0.12, 0.42 * z[0] / e.width));      // (its edge: half a dot of this screen)
    return {
      put: function (s, dir) { gl.uniform2f(at.d, s, dir); gl.drawArrays(gl.TRIANGLES, 0, 3); },
      // (A page may have a few of them at once and no more: it is given back as this one is done with.)
      end: function () { var x = gl.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); }
    };
  }

  function dress(o, stage, w, h) {
    var ground = I.rgba(o.ground), w0 = o.size[0], h0 = o.size[1], V = o.top || 0, z = w / w0, real = w0 / (o.box ? o.box.clientWidth : o.wide), u = w0 / Math.max(300, w0 / real);
    var pic = I.canvas(w, h), left = I.canvas(w, h), said = I.canvas(w, h), under = I.canvas(w, h, stage), out = I.canvas(w, h, stage), c = out.getContext('2d'), p = pic.getContext('2d'), q = left.getContext('2d'), i = said.getContext('2d');
    p.fillStyle = o.ground; p.fillRect(0, 0, w, h); I.lay(p, o.picture, w, h); q.drawImage(pic, 0, 0);
    i.setTransform(z, 0, 0, z, 0, -V * z); W.paint(i, o.words, 0, o.wrote, V, V + h0);
    var f = I.flock(o, function (any) { return !any || I.covers(pic, o.ground) ? woven(pic, o.size, ground) : []; }), S = strands(f.list);
    I.cut(q, f.ink, z, Math.max(3, 3 / z)); filled(left, ground);      // (in a small picture a line's edge is wider than the line)
    // (How much of the glass there is to cross, and where it begins: the paper's own, unless it has the whole screen.)
    var G = o.glass, from = (G ? G[0] * real : 0) - PAST * u, span = (G ? G[2] * real : w0) + 2 * PAST * u, dir = 0, chip = null, flat = null, cover = null, shown = 0;
    S.forEach(set);

    /* A thread is what of one drawn line is written on one line of writing; `run`, the whole of that drawn line, which lets go from its end. */
    function strands(list) {
      var all = [], last = null, run = null;
      list.forEach(function (t) {
        var other = !last || Math.hypot(last.x0[last.n - 1] - t.x0[0], last.y0[last.n - 1] - t.y0[0]) > 1.5;
        if (other) run = { all: 0, x: 0, n: 0, k: all.length };
        if (other || Math.abs(last.by[last.n - 1] - t.by[0]) > 0.7 * o.words.cap) all.push({ run: run, t: [], n: 0 });
        t.at = run.n; t.starts = other;
        all[all.length - 1].t.push(t); all[all.length - 1].n += t.n;
        for (var j = 0; j < t.n; j++) run.x += t.x0[j];
        run.n += t.n;
        last = t;
      });
      return all;
    }
    function set(q) {
      var F = function () { return new Float32Array(q.n); }, r = q.run, m = { x0: F(), y0: F(), w0: F(), x1: F(), y1: F(), w1: F(), bx: F(), l: F(), a: F(), b: F() }, n = 0, l = 0, go = 0, j;
      q.gap = new Uint8Array(q.n); q.col = []; q.to = []; q.xc = q.yc = q.line = q.pen = 0;
      q.t.forEach(function (t) {
        for (j = 0; j < t.n; j++, n++) {
          m.x0[n] = t.x0[j]; m.y0[n] = t.y0[j]; m.w0[n] = t.w0[j]; m.x1[n] = t.x1[j]; m.y1[n] = t.y1[j]; m.w1[n] = t.w1[j]; m.bx[n] = t.bx[j]; q.col[n] = t.col; q.to[n] = t.to[j]; q.gap[n] = j ? t.gap[j] : +(n > 0);
          if (n) l += Math.hypot(t.x0[j] - m.x0[n - 1], t.y0[j] - m.y0[n - 1]);
          m.l[n] = l; q.xc += t.x0[j]; q.yc += t.y0[j]; q.line += t.by[j]; q.pen = Math.max(q.pen, t.w1[j]); go += t.x1[j] - t.x0[j];
          m.a[n] = GOES + 0.15 * r.x / r.n / w0 + 0.12 * (1 - (t.at + j) / r.n) + 0.03 * ((r.k * 0.618) % 1);
          m.b[n] = mix(0.62, DOWN, t.u[j]);
        }
      });
      Object.keys(m).forEach(function (k) { q[k] = m[k]; });
      q.xc /= q.n; q.yc /= q.n; q.line /= q.n; q.pen = Math.min(q.pen, THREAD * u);
      for (j = 0; j < q.n; j++) q.l[j] /= l || 1;
      q.long = Math.max(56 * u, Math.min(1.2 * l, span)); q.over = go / q.n < 0.3 * w0 ? span : 0;
    }

    /* ALL OF THEM AT ONE MOMENT, on `c`, which is in the drawing's own units. r: how far each point of one has come, from the drawing to its letter. */
    function weave(c, s) {
      c.lineCap = c.lineJoin = 'round';
      f.list.dots.forEach(function (d) {
        var q = d.q, k = q.x.length - 1, r = q.w[0] * smooth(part(s, 0.56 + 0.33 * d.u, 0.63 + 0.33 * d.u)), x = dir * BENDS * u * bend(q.x[0] / w0, q.y[0] / h0, s, true);
        if (r > 0.2) { c.strokeStyle = q.col; c.lineWidth = r; c.beginPath(); c.moveTo(q.x[0] + x, q.y[0]); c.lineTo(q.x[k] + x + 0.01, q.y[k]); c.stroke(); }
      });
      S.forEach(function (t) {
        var px = 0, py = 0, pr = 0, pk = 0, ink = '', wide = -1, open = false, j, v, r, m, e, flat, up, air, x, y, k, d, col;
        for (j = 0; j < t.n; j++) {
          v = t.l[j]; r = part(s, t.a[j], t.b[j]); e = smooth(r); flat = smooth(part(r, 0, 0.42)); up = smooth(part(r, 0.7, 1)); air = sin(PI * Math.min(1, r * 1.06));
          x = mix(mix(t.x0[j], t.xc + (v - 0.5) * t.long * (1 - 0.8 * part(r, 0.4, 0.85)), flat), mix(t.bx[j], t.x1[j], up) + t.over, e);
          y = mix(mix(t.y0[j], t.yc, flat), mix(t.line, t.y1[j], up), smooth(part(r, 0.12, 0.92))); y += (WAVES * wave(x / u, y / u, s) - LIFTS) * u * air;
          x += dir * BENDS * u * (r < 1 ? bend(t.x0[j] / w0, t.y0[j] / h0, s) * (1 - flat) : 0) + dir * BENDS * u * up * bend(t.x1[j] / w0, t.y1[j] / h0, s, true);
          k = Math.floor((x - from) / span); x -= k * span;
          if (j) {
            m = (r + pr) / 2;
            d = mix(mix((t.w0[j] + t.w0[j - 1]) / 2, t.pen, part(m, 0, 0.3)), (t.w1[j] + t.w1[j - 1]) / 2, part(m, 0.7, 0.95)) * (t.gap[j] ? 1 - part(m, 0.6, 0.85) : 1) * mix(1, Math.min(1, v / 0.12, (1 - v) / 0.08), sin(PI * m));
            col = I.shade(t.col[j], t.to[j], Math.round(part(m, 0.5, 0.92) * I.STEPS));
            if (d < 0.15 || k !== pk) { if (open) c.stroke(); open = false; }
            else {
              if (!open || col !== ink || Math.abs(d - wide) > Math.max(0.35, d * 0.09)) { if (open) c.stroke(); c.strokeStyle = ink = col; c.lineWidth = wide = d; c.beginPath(); c.moveTo(px, py); open = true; }
              c.lineTo(x, y);
            }
          }
          px = x; py = y; pr = r; pk = k;
        }
        if (open) c.stroke();
      });
    }

    // Which side it leaves from is known as it is first put somewhere: the wind blows from the left to the words, and from the right back to the drawing.
    function begin(s) {
      dir = s > 0.5 ? -1 : 1;
      if (anything(left, ground)) chip = coming(under, pic, left, [w0 / u, h0 / u], ground);
      // (It has the two of them now. Until a chip has shown something its canvas is black, in some browsers: as it sets out what was there stays over it for its first frames.)
      if (chip) { if (s <= 0 || s >= 1) { cover = dir > 0 ? pic : said; cover.style.cssText = under.style.cssText; stage.insertBefore(cover, out); } [pic, left].forEach(function (e) { if (e !== cover) e.width = e.height = 0; }); }
      else if (!(flat = under.getContext('2d'))) { stage.removeChild(under); under = I.canvas(w, h, stage); stage.insertBefore(under, out); flat = under.getContext('2d'); }
    }
    return { all: [pic, left, said, under, out], empty: !S.length,
      put: function (s) {
        var x = Math.min(1, s / CROSSES) * w, a = 1 - smooth(part(s, GOES, 0.42));
        if (!dir) begin(s);
        if (chip) {
          chip.put(s, dir);
          if (cover && ++shown > 3) { stage.removeChild(cover); if (cover === pic) pic.width = pic.height = 0; cover = null; }
        } else {
          flat.globalAlpha = 1; flat.fillStyle = o.ground; flat.fillRect(0, 0, w, h);
          if (a > 0) { flat.globalAlpha = a; flat.drawImage(left, 0, 0); flat.globalAlpha = 1; }
          if (x < w) flat.drawImage(pic, x, 0, w - x, h, x, 0, w - x, h);
        }
        c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.clearRect(0, 0, w, h);
        // (What the gust has not come to is the picture as it was, its lines in it.)
        c.save(); c.beginPath(); c.rect(0, 0, x, h); c.clip(); c.setTransform(z, 0, 0, z, 0, 0); weave(c, s); c.restore();
        // (And at the end the words themselves: what no hand here has a letter for has no line to fly.)
        if (s > 0.955) { c.globalAlpha = part(s, 0.955, 1); c.drawImage(said, 0, 0); }
        if (o.beyond) beyond(o.beyond, o.ground, s, function (c, k) { c.setTransform(k / real, 0, 0, k / real, -G[0] * k, -G[1] * k); weave(c, s); });
      },
      end: function () { if (chip) chip.end(); },
      // (Nothing of its own under the words: a paper blown clean.)
      rest: function () { return null; } };
  }

  /* THE WHOLE SCREEN HAS ITS WIND: the same threads behind the paper, which has its own piece of them. */
  function beyond(host, ground, s, draw) {
    var e = host._sky, a, d, c;
    if (!(s > 0 && s < 1) || !draw) { if (e) { e.remove(); e.width = e.height = 0; host._sky = null; } return; }
    a = host.getBoundingClientRect(); d = Math.min(2, global.devicePixelRatio || 1);
    if (!e) { e = host._sky = I.canvas(1, 1); e.setAttribute('aria-hidden', 'true'); e.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;pointer-events:none'; host.insertBefore(e, host.firstChild); }
    if (e.width !== Math.round(a.width * d) || e.height !== Math.round(a.height * d)) { e.width = Math.round(a.width * d); e.height = Math.round(a.height * d); }
    c = e.getContext('2d'); c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, e.width, e.height);
    draw(c, e.width / a.width);
  }

  global.SkriblWays = global.SkriblWays || {};
  /* (What each of these is: lib/evening.js, at its foot; `turns`, lib/tide.js.) A name lies on what is left of the drawing until that has gone from under it. */
  global.SkriblWays.wind = { ms: 2600, back: 1, stir: 0.1, turns: 200, ease: function (x) { return x; }, dress: dress, at: 0.34, beyond: beyond,
    over: function (s, y, h, paper) { return s <= 0 || s >= 1 ? null : s > 0.4 ? paper : false; } };
})(window);
