/* STILL WATER, one of the ways a drawing's words can come once its maker's name is touched (FUTURE.md 6az; the owner's yes of Dec 28). The paper is water:
 * rings go out from the name, the drawing sways as they pass under it, and what they leave behind them is the words, which lie still as it calms. Touched
 * again, rings go out from it as they did, and leave the drawing.
 *
 * ANY DRAWING, since it asks nothing of its lines: it is the picture that sways, a photo as well as ink. Two things are painted at every moment:
 *   WHAT LIES UNDER THE WATER, the picture, and inside the third ring the words, each drawn where the water bends it to and tinted as far as the first one
 *     is: a few sums for every dot of it, so the screen's own chip does them (WebGL). Where there is none to ask, nothing sways, and all the rest is as it is.
 *   THE RINGS, over it, each a fine line with its light beside it. All that is seen is only so far from the name, so it is one gradient, and in full screen
 *     the glass has the very same water round the paper.
 * It is measured in the screen's own px, so a ring is as fine on a small paper as on a large one. Touched on the way the rings go back into the name; one
 * that has hardly set out goes on, and is gone (which is how the ink's first stir looks: a drop, and a ring or two of it).
 *
 * lib/inklift.js runs it (its clock, turning round on the way, its landing); nothing here knows of a page or a post.
 */
(function (global) {
  'use strict';
  var I = global.SkriblInkLift && global.SkriblInkLift.own, W = global.SkriblBloobWatch;
  if (!I || !W) return;
  var mix = I.mix, part = I.part, smooth = I.smooth;
  // From when the third ring sets out, and by when it has caught the others up; by when they are off the paper; from when to when it calms.
  var SHOWS = 0.13, CAUGHT = 0.38, OUT = 0.76, CALMS = [0.42, 0.97];
  // How far behind the first each ring is, in px, how plain and how wide: the third is where the drawing ends and the words begin.
  var RINGS = [[0, 0.95, 1.7], [23, 0.66, 1.35], [49, 0.8, 1.5], [78, 0.34, 1]];
  // Its lines and the light beside them, on light paper and on dark, where a white one would be grey; and what it tints a paper to, by how much.
  var LIGHT = { line: [108, 76, 246], shine: [255, 255, 255], gleam: 0.95, film: [234, 225, 255] }, DARK = { line: [186, 168, 255], shine: [140, 112, 255], gleam: 0.45, film: [124, 92, 255] };
  var going = 0;      // (which way the one that was put last is going: over, below, is asked straight after it)

  function rgb(c, a) { return 'rgba(' + c.map(Math.round).join() + ',' + Math.max(0, a).toFixed(3) + ')'; }
  // How far out the first ring is, in shares of the way to the furthest corner: quick as it leaves, slower as it goes.
  function reach(q) { return 1 - Math.pow(1 - part(q, 0, OUT), 1.75); }
  function calm(q) { return 1 - smooth(part(q, CALMS[0], CALMS[1])); }
  // (A paper with a colour of its own keeps more of it.)
  function wet(g) { var l = (g[0] * 2 + g[1] * 5 + g[2]) / 8, dark = I.night(g), F = dark ? DARK : LIGHT, m = dark ? 0.24 : mix(0.2, 0.8, part(l, 140, 232)); return { of: F, dark: dark, film: [0, 1, 2].map(function (n) { return mix(g[n], F.film[n], m); }) }; }
  // All of it that goes by the clock, for a glass whose furthest corner is `far` px away: `R` the first ring, `to` the third, `much` how much water there is.
  function now(q, u, far) { var R = far * reach(q); return { R: R, to: Math.max(0, R - RINGS[2][0]) * smooth(part(u, SHOWS, CAUGHT)), much: part(u, 0, 0.03) * calm(q) }; }

  // Its tint, and its rings, from `at`, in the canvas's own dots, `k` of them to a px.
  function tint(c, at, k, N, col) {
    var g = c.createRadialGradient(at[0], at[1], 0, at[0], at[1], (N.R + 0.6) * k);
    if (N.R <= 1) return;
    g.addColorStop(0, rgb(col, N.much * 0.55)); g.addColorStop(N.R / (N.R + 0.6), rgb(col, N.much)); g.addColorStop(1, rgb(col, 0));
    c.fillStyle = g; c.beginPath(); c.arc(at[0], at[1], (N.R + 0.6) * k, 0, 7); c.fill();
  }
  function rings(c, at, k, N, L) {
    RINGS.forEach(function (z, i) {
      var r = i < 2 ? N.R - z[0] : N.to - z[0] + RINGS[2][0], a = z[1] * N.much * part(r, 3, 16), t = z[2] / 2, top = r + t + 3.4, g;
      if (a <= 0.004) return;
      g = c.createRadialGradient(at[0], at[1], 0, at[0], at[1], top * k);
      [[r - 9, L.line, 0], [r - t - 0.55, L.line, a * 0.26], [r - t, L.line, a], [r + t, L.line, a], [r + t + 0.6, L.shine, a * L.gleam], [r + t + 1.7, L.shine, a * L.gleam * 0.5], [top, L.shine, 0]].forEach(function (s) { if (s[0] > 0) g.addColorStop(s[0] / top, rgb(s[1], s[2])); });
      c.lineWidth = Math.min(top, t + 12.4) * k; c.strokeStyle = g;
      c.beginPath(); c.arc(at[0], at[1], (top - Math.min(top, t + 12.4) / 2) * k, 0, 7); c.stroke();
    });
  }

  /* WHAT LIES UNDER IT: `a`, and `b` as far as the third ring, on `e`. A dot is looked for where the wave would have moved it to, towards the name and away
     from it; well behind the first ring, and a hair before it, there is none. Never so steep that two dots would be one, or ink goes to blots. And the tint
     is the paper's: ink stays as black on it, or as pale, as it was. null, and there is no chip to ask. */
  var POINT = 'attribute vec2 p;varying vec2 v;void main(){v=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}';
  var DOT = 'precision highp float;varying vec2 v;uniform sampler2D a,b;uniform vec2 z,c;uniform vec3 r,m,n;' +
    'void main(){vec2 q=v*z-c;float d=length(q),k=r.x-d;vec2 t=v+q/max(d,1.)*r.z*6.2*(k>0.?sin(k*.085-.5236)*exp(-k*.0112):-.5*exp(k*.11))/z;' +
    'vec3 o=mix(texture2D(a,t).rgb,texture2D(b,t).rgb,smoothstep(-.6,.6,r.y-d));' +
    'gl_FragColor=vec4(mix(o,o*m+n,r.z*mix(.55,1.,clamp(d/max(r.x,1.),0.,1.))*smoothstep(-.6,.6,k)),1.);}';
  function bent(e, a, b, z, m, n) {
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
    ['z', 'c', 'r', 'm', 'n'].forEach(function (s) { at[s] = gl.getUniformLocation(g, s); });
    gl.viewport(0, 0, e.width, e.height);
    gl.uniform2f(at.z, z[0], z[1]); gl.uniform3f(at.m, m[0], m[1], m[2]); gl.uniform3f(at.n, n[0], n[1], n[2]);
    return {
      put: function (c, N, to) { gl.uniform2f(at.c, c[0], c[1]); gl.uniform3f(at.r, N.R, to, N.much); gl.drawArrays(gl.TRIANGLES, 0, 3); },
      // (A page may have a few of them at once and no more: it is given back as this one is done with.)
      end: function () { var x = gl.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); }
    };
  }

  function dress(o, stage, w, h) {
    var wide = o.box ? o.box.clientWidth : 370, k = w / wide, G = o.glass || [0, 0, wide, h / k], z = w / o.size[0], V = o.top || 0, ground = I.rgba(o.ground), L = wet(ground);
    var pic = I.canvas(w, h), said = I.canvas(w, h), under = I.canvas(w, h, stage), i = said.getContext('2d'), n = [Infinity, Infinity, -Infinity, -Infinity];
    [pic, said].forEach(function (e) { var p = e.getContext('2d'); p.fillStyle = o.ground; p.fillRect(0, 0, w, h); if (e === pic) I.lay(p, o.picture, w, h); });
    i.setTransform(z, 0, 0, z, 0, -V * z);
    W.paint(i, o.words, 0, o.wrote, V, V + o.size[1]);
    // The middle of the name, which is where it is touched; and how far it is from there to the furthest corner of all the water there is.
    (o.source ? o.source(o.size) : []).forEach(function (l) { l.pts.forEach(function (p) { n = [Math.min(n[0], p.x), Math.min(n[1], p.y), Math.max(n[2], p.x), Math.max(n[3], p.y)]; }); });
    var at = n[0] < n[2] ? [(n[0] + n[2]) / 2 * wide / o.size[0], (n[1] + n[3]) / 2 * wide / o.size[0]] : [wide * 0.86, h / k * 0.9];
    var far = Math.hypot(Math.max(at[0] - G[0], G[0] + G[2] - at[0]), Math.max(at[1] - G[1], G[1] + G[3] - at[1])) + RINGS[2][0] + 12;
    // (What makes this paper that colour, and leaves black black; or, of a dark one, white white.)
    var much = [0, 1, 2].map(function (c) { return L.dark ? (255 - L.film[c]) / (255 - ground[c]) : L.film[c] / Math.max(1, ground[c]); }), more = much.map(function (m) { return L.dark ? 1 - m : 0; });
    var from = -1, u = 0, most = 0, q = 0, chip = null, flat = null, over, cover = null, shown = 0;
    function begin(s) {      // (which side it leaves from is known as it is first put somewhere)
      from = s > 0.5 ? 1 : 0;
      chip = bent(under, from ? said : pic, from ? pic : said, [wide, h / k], much, more);
      // (It has the two of them now. A flight setting out keeps the one that was there over it for its first frames: until a chip has shown something its canvas
      //  is black, in some browsers. And of a canvas a chip has been asked for nothing else can be had.)
      if (chip) {
        if (s === from) { cover = from ? said : pic; cover.style.cssText = under.style.cssText; stage.appendChild(cover); }
        [pic, said].forEach(function (e) { if (e !== cover) e.width = e.height = 0; });
      } else if (!(flat = under.getContext('2d'))) { stage.removeChild(under); flat = (under = I.canvas(w, h, stage)).getContext('2d'); }
      over = I.canvas(w, h, stage).getContext('2d');
    }
    return { all: [pic, said, under], empty: false,
      put: function (s) {
        if (from < 0) begin(s);
        var v = from ? 1 - s : s, d = v - u, N, to, name = [at[0] * k, at[1] * k];
        u = v; most = Math.max(most, u); going = from;
        // (How far the rings have come. Where the words have not set out yet they go on out, whatever becomes of it.)
        q = Math.max(0, q + (most < SHOWS ? Math.abs(d) : d));
        N = now(q, u, far); to = u >= 1 ? 1e5 : N.to - 1;
        if (chip) {
          chip.put(at, N, to);
          if (cover && ++shown > 3) { stage.removeChild(cover); cover.width = cover.height = 0; cover = null; }
        } else {
          flat.setTransform(1, 0, 0, 1, 0, 0); flat.drawImage(from ? said : pic, 0, 0);
          if (to > 0) { flat.save(); flat.beginPath(); flat.arc(name[0], name[1], to * k, 0, 7); flat.clip(); flat.drawImage(from ? pic : said, 0, 0); flat.restore(); }
          flat.globalCompositeOperation = L.dark ? 'screen' : 'multiply'; tint(flat, name, k, N, (L.dark ? more : much).map(function (m) { return 255 * Math.min(1, m); })); flat.globalCompositeOperation = 'source-over';
        }
        over.clearRect(0, 0, w, h);
        rings(over, name, k, N, L.of);
        if (o.beyond) beyond(o.beyond, o.ground, u > 0 && u < 1 ? s : 0, { at: [at[0] - G[0], at[1] - G[1]], N: N });
      },
      end: function () { if (chip) chip.end(); if (over) over.canvas.width = over.canvas.height = 0; },
      // (Nothing of its own under the words: it is calm, and the paper is the paper.)
      rest: function () { return null; } };
  }

  /* THE WHOLE SCREEN IS THE WATER where the paper has it: the same rings behind the paper, which has its own piece of them. */
  function beyond(host, ground, s, z) {
    var e = host._sky, a, d, c, k, at, L;
    if (!(s > 0 && s < 1) || !z) { if (e) { e.remove(); e.width = e.height = 0; host._sky = null; } return; }
    a = host.getBoundingClientRect(); d = Math.min(2, global.devicePixelRatio || 1);
    if (!e) { e = host._sky = I.canvas(1, 1); e.setAttribute('aria-hidden', 'true'); e.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;pointer-events:none'; host.insertBefore(e, host.firstChild); }
    if (e.width !== Math.round(a.width * d) || e.height !== Math.round(a.height * d)) { e.width = Math.round(a.width * d); e.height = Math.round(a.height * d); }
    c = e.getContext('2d'); k = e.width / a.width; at = [z.at[0] * k, z.at[1] * k]; L = wet(I.rgba(ground));
    c.clearRect(0, 0, e.width, e.height);
    tint(c, at, k, z.N, L.film); rings(c, at, k, z.N, L.of);
  }

  global.SkriblWays = global.SkriblWays || {};
  /* (What each of these is: lib/evening.js, at its foot; `turns`, lib/tide.js.) What a name lies on turns as the words come out from under it: their own
     paper on the way there, and the drawing on the way back (false: neither the water, which is clear, nor the paper, but what was under it). */
  global.SkriblWays.still = { ms: 2700, back: 1, stir: 0.1, turns: 160, ease: function (x) { return x; }, dress: dress, at: 0.34, beyond: beyond,
    over: function (s, y, h, paper) { var u = going ? 1 - s : s; return s <= 0 || s >= 1 ? null : (u > 0.19) !== !!going ? paper : false; } };
})(window);
