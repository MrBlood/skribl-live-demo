/* THE WIND, one of the ways a drawing's words can come once its maker's name is touched (FUTURE.md 6az; the owner's yes of Dec 28). (second draft) */
(function (global) {
  'use strict';
  var I = global.SkriblInkLift && global.SkriblInkLift.own, W = global.SkriblBloobWatch;
  if (!I || !W) return;
  var mix = I.mix, part = I.part, smooth = I.smooth, sin = Math.sin, PI = Math.PI;

  // The gust as it comes: how far over it bends what it has got to, in px, most at the paper's head. (x, y: shares of the paper.)
  function lean(x, y, s) {
    var a = smooth(part(s, 0.1 * x, 0.1 * x + 0.1)) * (1 - smooth(part(s, 0.88, 1)));
    return a * (0.35 + 0.65 * (1 - y)) * (6.5 + 1.6 * sin(x * 9 - s * 60));
  }
  // The air: how far up or down it carries what is in it, there and then, a share of its most. (x, y: px.)
  function wave(x, y, s) { return sin(2 * PI * (x / 172 - s * 6.2) + y * 0.013) + 0.42 * sin(2 * PI * (x / 73 - s * 9.4) + y * 0.021 + 1.3); }

  /* A PHOTO, OR A PAINTING, HAS LINES TO LET GO OF TOO: it is taken as fine strips, each in the colours that are there. */
  function strips(o, pic) {
    var R = 18, C = 5, N = 6, e = I.canvas(C * N, R), c = e.getContext('2d', { willReadFrequently: true }), d, out = [], w = o.size[0], h = o.size[1], r, k, j, pts, i;
    c.imageSmoothingQuality = 'high'; c.drawImage(pic, 0, 0, C * N, R);
    d = c.getImageData(0, 0, C * N, R).data;
    for (r = 0; r < R; r++) for (k = 0; k < C; k++) {
      i = (r * C * N + k * N + (r * 5 + k * 3) % N) * 4; pts = [];
      for (j = 0; j <= 14; j++) pts.push({ x: w * (k + j / 14) / C, y: h * (r + 0.5) / R, size: 0.2 });
      out.push({ color: 'rgb(' + d[i] + ',' + d[i + 1] + ',' + d[i + 2] + ')', pts: pts });
    }
    return out;
  }

  /* WHAT IS LEFT OF THE PICTURE once its lines have gone, blown off in strands (`a`: the picture as it was, `b`: with no lines in it). */
  var POINT = 'attribute vec2 p;varying vec2 v;void main(){v=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}';
  var DOT = [
    'precision highp float;varying vec2 v;uniform sampler2D a,b;uniform vec2 z;uniform vec3 g;uniform float s;',
    'float h(float n){return fract(sin(n*12.9898)*43758.5453);}',
    'float st(float x){x=clamp(x,0.,1.);return x*x*(3.-2.*x);}',
    'void main(){',
    '  vec2 q=v*z;float X=v.x,air=st((s-.1)/.2)*(1.-st((s-.8)/.2));',
    '  float l=st((s-.1*X)/.1)*(1.-st((s-.88)/.12))*(.35+.65*(1.-v.y))*(6.5+1.6*sin(X*9.-s*60.));',
    '  float w=sin(6.2832*(q.x/172.-s*6.2)+q.y*.013)+.42*sin(6.2832*(q.x/73.-s*9.4)+q.y*.021+1.3);',
    '  float y=q.y-8.*air*w, n=y/3.4+.9*sin(y*.21)+.6*sin(y*.083+2.), k=floor(n), f=abs(fract(n)-.5)*2.;',
    '  float t0=.1+.14*(.5+.3*sin(k*.31)+.2*sin(k*.83+1.))+.05*h(k), D=pow(clamp((s-t0)/.42,0.,1.),1.7)*z.x*1.25, x=q.x-l-D;',
    '  float thick=(1.-st((D/z.x-.02)/.55))*(1.-st((q.x/z.x-.72)/.28)*st(D/z.x*6.))*mix(1.,st(x/(34.+40.*h(k+9.))),st(D/6.));',
    '  float on=smoothstep(thick+.18,thick-.18,f)*step(.0005,thick)*step(0.,x+.5);',
    '  on=mix(1.,on,step(t0,s));',
    '  vec3 A=texture2D(a,v).rgb,B=texture2D(b,vec2(max(x,0.),y)/z).rgb;',
    '  gl_FragColor=vec4(s>.1*X?mix(g,B,on):A,1.);}'
  ].join('\n');
  function chip(e, a, b, z, g) {
    var gl = null, m, at = {};
    try { gl = e.getContext('webgl', { alpha: false, antialias: false, depth: false, stencil: false }); } catch (x) { /* (none) */ }
    if (!gl || gl.isContextLost() || Math.max(e.width, e.height) > gl.getParameter(gl.MAX_TEXTURE_SIZE)) return null;
    m = gl.createProgram();
    [[gl.VERTEX_SHADER, POINT], [gl.FRAGMENT_SHADER, DOT]].forEach(function (q) { var s = gl.createShader(q[0]); gl.shaderSource(s, q[1]); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) console.warn(gl.getShaderInfoLog(s)); gl.attachShader(m, s); });
    gl.linkProgram(m);
    if (!gl.getProgramParameter(m, gl.LINK_STATUS)) return null;
    gl.useProgram(m);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(gl.getAttribLocation(m, 'p'), 2, gl.FLOAT, false, 0, 0);
    [a, b].forEach(function (pic, i) {
      gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
      [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR]].forEach(function (q) { gl.texParameteri(gl.TEXTURE_2D, q[0], q[1]); });
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, pic);
      gl.uniform1i(gl.getUniformLocation(m, 'ab'.charAt(i)), i);
    });
    ['z', 'g', 's'].forEach(function (n) { at[n] = gl.getUniformLocation(m, n); });
    gl.viewport(0, 0, e.width, e.height);
    gl.uniform2f(at.z, z[0], z[1]); gl.uniform3f(at.g, g[0] / 255, g[1] / 255, g[2] / 255);
    return { put: function (s) { gl.uniform1f(at.s, s); gl.drawArrays(gl.TRIANGLES, 0, 3); }, end: function () { var x = gl.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); } };
  }
  // Where a line was cut out of a picture there is what is round it: smaller and smaller pictures of it, laid under it.
  function filled(e, ground) {
    var c = e.getContext('2d'), all = [], w = e.width, h = e.height, k, t;
    for (k = 1; k < 7; k++) { t = I.canvas(w >> k, h >> k); t.getContext('2d').drawImage(all[k - 2] || e, 0, 0, t.width, t.height); all.push(t); }
    c.globalCompositeOperation = 'destination-over';
    all.forEach(function (t) { c.drawImage(t, 0, 0, w, h); t.width = t.height = 0; });
    c.fillStyle = ground; c.fillRect(0, 0, w, h); c.globalCompositeOperation = 'source-over';
  }

  function dress(o, stage, w, h) {
    var wide = Math.max(300, o.wide || o.box.clientWidth), u = o.size[0] / wide, z = w / o.size[0], w0 = o.size[0], h0 = o.size[1], V = o.top || 0;
    var pic = I.canvas(w, h), said = I.canvas(w, h), bare = I.canvas(w, h), under = I.canvas(w, h, stage), out = I.canvas(w, h, stage), c = out.getContext('2d');
    var p = pic.getContext('2d'), i = said.getContext('2d'), b = bare.getContext('2d');
    p.fillStyle = o.ground; p.fillRect(0, 0, w, h); I.lay(p, o.picture, w, h);
    i.setTransform(z, 0, 0, z, 0, -V * z);
    W.paint(i, o.words, 0, o.wrote, V, V + h0);
    var full = I.covers(pic, o.ground), f = I.flock(o, function (mine) { return full ? mine.concat(strips(o, pic)) : mine; }), T = f.list, edge = 26 * u, span = w0 + 2 * edge, all = [];
    b.drawImage(pic, 0, 0); I.cut(b, f.mine, z, 3); filled(bare, o.ground);
    var gl = chip(under, pic, bare, [wide, h0 / u], I.rgba(o.ground));

    /* THE STRANDS: a drawn line lets go from its end and all along it, whatever words it is cut into; what of it is written on one line flies as one. */
    var S = [], last = null, run = null;
    T.forEach(function (t) {
      var far = last && Math.hypot(last.x0[last.n - 1] - t.x0[0], last.y0[last.n - 1] - t.y0[0]) > 1.5, row = last && Math.abs(last.by[last.n - 1] - t.by[0]) > 0.7 * o.words.cap;
      if (!last || far) run = { all: 0, x: 0, n: 0, k: S.length };
      if (!last || far || row) S.push({ run: run, x0: [], y0: [], w0: [], x1: [], y1: [], w1: [], bx: [], by: [], u: [], to: [], gap: [], at: [], col: [] });
      var q = S[S.length - 1], j, n;
      for (j = 0; j < t.n; j++) {
        n = q.x0.length;
        if (n || !j) { if (n) run.all += Math.hypot(t.x0[j] - q.x0[n - 1], t.y0[j] - q.y0[n - 1]); }
        ['x0', 'y0', 'w0', 'x1', 'y1', 'w1', 'bx', 'by', 'u', 'to'].forEach(function (a) { q[a].push(t[a][j]); });
        q.gap.push(j ? t.gap[j] : n ? 1 : 0); q.at.push(run.all); q.col.push(t.col);
        run.x += t.x0[j]; run.n++;
      }
      last = t;
    });
    S.forEach(function (q) {
      var n = q.n = q.x0.length, j, l = 0, go = 0, r = q.run;
      q.xc = q.yc = 0; q.l = [0];
      for (j = 0; j < n; j++) { if (j) q.l.push(l += Math.hypot(q.x0[j] - q.x0[j - 1], q.y0[j] - q.y0[j - 1])); q.xc += q.x0[j] / n; q.yc += q.y0[j] / n; go += (q.bx[j] - q.x0[j]) / n; }
      q.long = Math.max(56 * u, Math.min(1.2 * l, Math.max(250 * u, 0.6 * w0))); q.line = 0; for (j = 0; j < n; j++) q.line += q.by[j] / n; q.over = go < 0.3 * w0 ? span : 0;
      q.a = q.at.map(function (at) { return 0.09 + 0.15 * r.x / r.n / w0 + 0.12 * (1 - at / (r.all || 1)) + 0.03 * ((r.k * 0.618) % 1); });
      q.b = q.u.map(function (v, j) { return 0.62 + 0.33 * v; });
      q.l = q.l.map(function (v) { return v / (l || 1); });
    });

    function weave(s) {
      c.lineCap = c.lineJoin = 'round';
      T.dots.forEach(function (d) {
        var q = d.q, k = q.x.length - 1, r = q.w[0] * smooth(part(s, 0.56 + 0.33 * d.u, 0.63 + 0.33 * d.u));
        if (r > 0.2) { c.strokeStyle = q.col; c.lineWidth = r; c.beginPath(); c.moveTo(q.x[0], q.y[0]); c.lineTo(q.x[k] + 0.01, q.y[k]); c.stroke(); }
      });
      S.forEach(function (t) {
        var px = 0, py = 0, pr = 0, pk = 0, ink = '', wd = -1, open = false, j;
        for (j = 0; j < t.n; j++) {
          var v = t.l[j], r = part(s, t.a[j], t.b[j]), E = smooth(r), fl = smooth(part(r, 0, 0.42)), air = sin(PI * Math.min(1, r * 1.06)), up = smooth(part(r, 0.7, 1));
          var ax = t.x0[j] + lean(t.x0[j] / w0, t.y0[j] / h0, s) * u * (1 - fl);
          var x = mix(mix(ax, t.xc + (v - 0.5) * t.long * (1 - 0.8 * part(r, 0.4, 0.85)), fl), t.bx[j] + t.over, E) + (t.x1[j] - t.bx[j]) * up;
          var y = mix(mix(t.y0[j], t.yc, fl), t.line, smooth(part(r, 0.12, 0.92))) - 26 * u * air + (t.y1[j] - t.line) * up;
          y += 8 * u * air * wave(x / u, y / u, s);
          var k = Math.floor((x + edge) / span);
          x -= k * span;
          if (j) {
            var m = (r + pr) / 2, tip = mix(1, Math.min(1, v / 0.12, (1 - v) / 0.08), sin(PI * m)), d = mix((t.w0[j] + t.w0[j - 1]) / 2, (t.w1[j] + t.w1[j - 1]) / 2, part(m, 0, 0.3)) * (t.gap[j] ? 1 - part(m, 0.6, 0.85) : 1) * tip;
            var col = I.shade(t.col[j], t.to[j], Math.round(part(m, 0.5, 0.92) * I.STEPS)), step = Math.max(0.35, d * 0.09);
            if (d < 0.15 || k !== pk) { if (open) c.stroke(); open = false; }
            else {
              if (!open || col !== ink || Math.abs(d - wd) > step) { if (open) c.stroke(); c.strokeStyle = ink = col; c.lineWidth = wd = d; c.beginPath(); c.moveTo(px, py); open = true; }
              c.lineTo(x, y);
            }
          }
          px = x; py = y; pr = r; pk = k;
        }
        if (open) c.stroke();
      });
    }
    return { all: [under, out, said, pic, bare], empty: !T.length,
      put: function (s) {
        if (gl) gl.put(s);
        c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.clearRect(0, 0, w, h);
        if (s > 0) {
          // (What the gust has not come to is the picture as it was: its lines are in it.)
          c.save(); c.beginPath(); c.rect(0, 0, Math.min(1, s / 0.1) * w + 1, h); c.clip();
          c.setTransform(z, 0, 0, z, 0, 0);
          weave(s);
          c.restore();
        }
        if (s > 0.96) { c.globalAlpha = part(s, 0.96, 1); c.drawImage(said, 0, 0); c.globalAlpha = 1; }
      },
      end: function () { if (gl) gl.end(); },
      rest: function () { return null; } };
  }

  global.SkriblWays = global.SkriblWays || {};
  global.SkriblWays.wind = { ms: 2600, back: 1, stir: 0.11, ease: function (x) { return x; }, dress: dress, at: 0.5, over: function (s) { return null; } };
})(window);
