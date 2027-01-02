/* AN EVENING, one of the ways a drawing's words can come once its maker's name is touched (FUTURE.md 6az; the owner's yes of Dec 28, "evening first").
 * The sky goes through its colours over the paper and the drawing is a silhouette against it; as the night comes the stars are out, one for each line of the
 * writing, and each is written from its own, which goes out as it is. While the words are up it is night. Touched again the words go back to being stars, it
 * is morning, and the drawing is there as it was.
 *
 * ANY DRAWING. The sky is laid over its picture, as light is, and not under its lines: so paint, a photo, water and a paper of any colour have their evening
 * too, and it begins as the very picture that was there. What is drawn on a paper keeps its shape at night, in the night's own colours; a photo, which has no
 * paper to show through, is itself at night. Dark paper has the sky come up on it, and its lines stay light.
 *
 * lib/inklift.js runs it (its clock, turning round on the way, its landing); nothing here knows of a name, a page or a post.
 */
(function (global) {
  'use strict';
  var I = global.SkriblInkLift && global.SkriblInkLift.own, W = global.SkriblBloobWatch;
  if (!I || !W) return;
  var mix = I.mix, part = I.part, smooth = I.smooth, clamp = I.clamp;
  // The hours: how far along, and the sky over the paper's head, past its middle, and at its foot. It begins as light with no colour in it, which changes nothing.
  var HOURS = [[0, [255, 255, 255], [255, 255, 255], [255, 255, 255]], [0.26, [239, 230, 255], [255, 228, 226], [255, 234, 204]], [0.5, [146, 125, 246], [247, 158, 203], [255, 199, 150]],
               [0.72, [62, 43, 164], [130, 83, 214], [217, 138, 200]], [1, [21, 15, 62], [36, 24, 100], [59, 38, 150]]];
  var NIGHT = [59, 38, 150], STAR = [250, 244, 255], SOME = 44, DUSK = 0.62, WRITES = 0.55;      // (how many stars that are nobody's letter; by when it is night; and from when the words are written)

  // The same stars every time, and nobody's idea of a pattern.
  function any(i) { var v = Math.sin((i % 256) * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); }
  function hues(k, moon) {
    for (var i = 0; i < HOURS.length - 2 && k > HOURS[i + 1][0]; i++);
    var a = HOURS[i], b = HOURS[i + 1], f = part(k, a[0], b[0]), l = 1 + moon * part(k, 0.6, 1);
    return [1, 2, 3].map(function (n) { return a[n].map(function (v, j) { return Math.min(255, Math.round(mix(v, b[n][j], f) * l)); }); });
  }
  function rgb(c) { return 'rgb(' + c.join() + ')'; }
  function hour(k, moon) { return hues(k, moon).map(rgb); }
  // The same sky as a ground, for what shows of a paper's box round its picture.
  function edge(s, paper) {
    var k = part(s, 0, DUSK), dark = I.night(paper), left = dark ? 1 - smooth(part(k, 0, 0.3)) : day(k);
    return k ? 'linear-gradient(' + hues(dark ? Math.max(k, 0.5) : k, 0).map(function (c, n) { return rgb(c.map(function (v, j) { return Math.round(dark ? mix(v, paper[j], left) : v * mix(1, paper[j] / 255, left)); })) + (n === 1 ? ' 56%' : ''); }).join() + ')' : '';
  }
  // (`moon`: how much lighter the night is. A photo takes most of the light there is, and is still to be seen in it. `span`: where the sky begins and ends,
  // in heights of what is painted: a paper that has the whole screen has some of it.)
  function sky(c, w, h, k, moon, span) {
    var g = c.createLinearGradient(0, span[0] * h, 0, span[1] * h), q = hour(k, moon);
    g.addColorStop(0, q[0]); g.addColorStop(0.56, q[1]); g.addColorStop(1, q[2]);
    c.fillStyle = g; c.fillRect(0, 0, w, h);
  }
  // Nobody's stars: over the head of what is painted, and as many as it is tall.
  function some(w, h, z, n) { return [(20 * z + (w - 40 * z) * any(n * 3 + 1)), 14 * z + h * 0.54 * Math.pow(any(n * 5 + 2), 1.3), (0.8 + 0.9 * any(n * 2 + 9)) * z, 0.5 + 0.4 * any(n + 60)]; }
  function star(c, q, k, z, much) {
    var a = part(k, q[3], q[3] + 0.1), r = q[2], j, t, d;
    if (a * much <= 0.01) return;
    c.fillStyle = 'rgba(' + STAR.join() + ',' + (a * much).toFixed(2) + ')';
    c.beginPath();
    if (r > 2.6 * z) { r *= 2.3 * (2 - smooth(a)); for (j = 0; j < 8; j++) { t = j * Math.PI / 4; d = j % 2 ? r * 0.26 : j % 4 ? r * 0.72 : r; c[j ? 'lineTo' : 'moveTo'](q[0] + Math.sin(t) * d, q[1] - Math.cos(t) * d); } c.closePath(); }
    else c.arc(q[0], q[1], r, 0, 7);
    c.fill();
  }
  // How much of the picture's own light is left in it by then: on a paper, none once its shapes are there.
  function day(k, photo) { return photo ? 1 : 1 - part(smooth(part(k, 0.2, 0.95)), 0.6, 1); }
  /* WHAT IS DRAWN, AS IT IS AT NIGHT: all that is not the paper, a little of its own colour left in the night's; ink that has none is black against the sky,
     or, on dark paper, pale. No finer than it need be: reading it back is most of what a touch waits for. */
  function shapes(pic, ground, w, h) {
    var k = Math.min(1, Math.sqrt(9e5 / (w * h))), e = I.canvas(w * k, h * k), c = e.getContext('2d', { willReadFrequently: true }), at, d, i, r, g, b, far, drab;
    c.drawImage(pic, 0, 0, e.width, e.height);
    try { at = c.getImageData(0, 0, e.width, e.height); } catch (x) { return null; }
    d = at.data;
    for (i = 0; i < d.length; i += 4) {
      r = d[i]; g = d[i + 1]; b = d[i + 2];
      far = Math.abs(r - ground[0]) + Math.abs(g - ground[1]) + Math.abs(b - ground[2]);
      if (far < 16) { d[i + 3] = 0; continue; }
      drab = Math.max(r, g, b) - Math.min(r, g, b) < 58;
      if (!drab) { d[i] = r * 0.34 + 38; d[i + 1] = g * 0.34 + 26; d[i + 2] = b * 0.34 + 92; }
      else if (r + g + b < ground[0] + ground[1] + ground[2]) { d[i] = 10; d[i + 1] = 6; d[i + 2] = 40; }
      else { d[i] = 98; d[i + 1] = 86; d[i + 2] = 160; }
      d[i + 3] = Math.min(255, far * (drab ? 0.44 : 0.98));
    }
    c.putImageData(at, 0, 0);
    return e;
  }

  function dress(o, stage, w, h) {
    var L = o.words, z = w / o.size[0], V = o.top || 0, seen = V + o.size[1], ground = I.rgba(o.ground), dark;
    var pic = I.canvas(w, h), out = I.canvas(w, h, stage), ink = I.canvas(w, h), p = pic.getContext('2d'), c = out.getContext('2d'), i = ink.getContext('2d');
    p.fillStyle = o.ground; p.fillRect(0, 0, w, h);
    I.lay(p, o.picture, w, h);
    var photo = I.covers(pic, o.ground), at = photo ? null : shapes(pic, ground, w, h), stars = [], from = Infinity, to = 0;
    dark = !photo && I.night(ground);      // (a photo is its own light, whatever it lies on)
    // The words there are to see: those on the part of their paper that is up, up to where they had got.
    var mine = L.strokes.filter(function (q) { return q.y > V - 0.2 * L.cap && q.y - 1.2 * L.cap < seen && q.pts[0].t <= o.wrote; });
    mine.forEach(function (q, n) {
      for (var j = 1, l = 0; j < q.pts.length; j++) l += Math.hypot(q.pts[j].x - q.pts[j - 1].x, q.pts[j].y - q.pts[j - 1].y);
      from = Math.min(from, q.pts[0].t); to = Math.max(to, Math.min(o.wrote, q.pts[q.pts.length - 1].t));
      if (l > 0.14 * L.cap) stars.push([q.pts[0].x * z, (q.pts[0].y - V) * z, (1.5 + 2.1 * Math.pow(any(n), 2)) * z, 0.56 + 0.34 * any(n * 7), q.pts[0].t]);
    });
    // (Nobody's letters: over the head of the paper, and never on a photo, where they would be on whoever is in it.)
    var others = [], wrote = from, last = 0, seenBy = 1, soon = (to - from) * 0.05;
    if (!photo) for (var n = 0; n < Math.round(SOME * o.size[1] / 612); n++) others.push(some(w, h, z, n));

    function light(k) { others.forEach(function (q) { star(c, q, k, z, 0.62); }); }
    // (A letter's own is there until it is written; and again, as much as the words have gone.)
    function letters(k) { stars.forEach(function (q) { star(c, q, k, z, 1 - (wrote > q[4] ? seenBy * clamp((wrote - q[4]) / Math.max(1, Math.min(soon, to - q[4]))) : 0)); }); }
    // The sky, and the drawing against it.
    function night(k) {
      c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
      if (dark && k <= 0) { c.drawImage(pic, 0, 0); return; }
      sky(c, w, h, dark ? Math.max(k, 0.5) : k, photo ? 0.7 : 0, o.span || [0, 1]);
      var q = smooth(part(k, 0.2, 0.95)), left = day(k, photo);
      if (dark) {      // (the sky comes up on it from its own night: nothing is lighter than it was until the sky is)
        c.globalAlpha = 1 - smooth(part(k, 0, 0.3)); c.drawImage(pic, 0, 0);
      } else if (left) {      // (all of it there until its shape is: half of each is a drawing half gone)
        c.globalCompositeOperation = 'multiply'; c.globalAlpha = left; c.drawImage(pic, 0, 0);
      }
      c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1;
      light(k);
      if (at) { c.globalAlpha = dark ? smooth(part(k, 0, 0.3)) : part(q, 0, 0.6); c.drawImage(at, 0, 0, w, h); c.globalAlpha = 1; }
    }
    function said() { if (wrote > from) { c.globalAlpha = clamp(seenBy); c.drawImage(ink, 0, 0); c.globalAlpha = 1; } }
    return { all: [pic, out, ink].concat(at || []), empty: false,
      put: function (s) {
        var w1 = part(s, WRITES, 1), t = from + (to - from) * w1;
        if (w1 > 0 && t > wrote) { i.setTransform(z, 0, 0, z, 0, -V * z); W.paint(i, L, wrote, s >= 1 ? o.wrote : t, V, seen); wrote = t; }      // (to where they had got, held half way: the rest of them were there for a moment as it landed)
        // (Going back they are not unwritten: they go out as the sky does.)
        seenBy = s < last ? Math.min(seenBy, smooth(part(s, WRITES - 0.1, 0.98))) : Math.min(1, seenBy + (s - last) * 6);
        last = s;
        night(part(s, 0, DUSK));
        if (o.beyond) beyond(o.beyond, o.ground, s, photo);
        letters(part(s, 0, DUSK));
        said();
      },
      // (Made on the one that is up, which goes on showing its words as it goes.)
      rest: function () { var e = I.canvas(w, h); if (o.beyond) beyond(o.beyond, o.ground, 1, photo); night(1); e.getContext('2d').drawImage(out, 0, 0); said(); return e; } };
  }

  /* THE WHOLE SCREEN HAS ITS EVENING: where the paper is all there is on it, the sky goes on past its edges to the glass's, behind it and under whatever
     stands there. `s`, how far it has come; at 0 there is none. */
  function beyond(host, ground, s, photo) {
    var e = host._sky, k = part(s, 0, DUSK), a, d, g, dark, c, n;
    if (!(s > 0)) { if (e) { e.remove(); e.width = e.height = 0; host._sky = null; } return; }
    a = host.getBoundingClientRect(); d = Math.min(2, global.devicePixelRatio || 1); g = I.rgba(ground); dark = !photo && I.night(g);
    if (!e) { e = host._sky = I.canvas(1, 1); e.setAttribute('aria-hidden', 'true'); e.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;pointer-events:none'; host.insertBefore(e, host.firstChild); }
    if (e.width !== Math.round(a.width * d) || e.height !== Math.round(a.height * d)) { e.width = Math.round(a.width * d); e.height = Math.round(a.height * d); }
    c = e.getContext('2d'); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
    sky(c, e.width, e.height, dark ? Math.max(k, 0.5) : k, photo ? 0.7 : 0, [0, 1]);
    c.fillStyle = ground;
    if (dark) c.globalAlpha = 1 - smooth(part(k, 0, 0.3)); else { c.globalCompositeOperation = 'multiply'; c.globalAlpha = day(k, photo); }
    if (c.globalAlpha > 0) c.fillRect(0, 0, e.width, e.height);
    c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
    for (n = 0; n < Math.round(SOME * a.height / 460); n++) star(c, some(e.width, e.height, d, n + 101), k, d, 0.62);
  }

  global.SkriblWays = global.SkriblWays || {};
  /* ms, back, stir, ease and dress are lib/inklift.js's; `ink` is what the words are written in there, or their own. over(s, y, h, paper): what lies over the
     paper by then, `y` px down the `h` of it there is to see, for a name to be read on and, at 1, the words: here the night's own at its lightest (10 to 1),
     once it is dark enough; null, and it is the paper; false, the drawing.
     `at`: the moment that is its small picture. beyond(host, ground, s, photo) and edge(s, paper) are above. */
  global.SkriblWays.evening = { ms: 3100, back: 0.6, stir: 0.17, ease: function (x) { return x; }, dress: dress, ink: '#f8f3ff', over: function (s) { return s > 0.46 ? NIGHT : null; }, at: 0.74, beyond: beyond, edge: edge };
})(window);
