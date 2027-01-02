/* THE LAMP, the last of the six ways a drawing's words can come once its maker's name is touched (FUTURE.md 6az; the owner's yes of Dec 28). A light comes on
 * behind the paper, as on a table for tracing: it goes out from the middle to the edges, the drawing is faint in it, and the words write themselves over the
 * drawing. The light stays on while they are up. Touched again it goes down, the words with it, and the drawing is there as it was.
 *
 * ANY PAPER. Light through a light paper is the paper's own colour, lighter, and a little warm toward the edges; through a dark one it is an ember behind it,
 * and never so much that the words, which are light there, are any harder to read (`most`). A drawing that covers its paper, a photo, is a slide on that table.
 *
 * lib/inklift.js runs it (its clock, turning round on the way, its landing); nothing here knows of a name, a page or a post.
 */
(function (global) {
  'use strict';
  var I = global.SkriblInkLift && global.SkriblInkLift.own, W = global.SkriblBloobWatch;
  if (!I || !W) return;
  var mix = I.mix, part = I.part, smooth = I.smooth, clamp = I.clamp;
  // By when the light is all there, and from when the words are written; how much of the drawing is left in it, on light paper and on dark; how wide the light's own edge is as it goes out.
  var LIT = 0.34, WRITES = 0.27, FAINT = [0.17, 0.14, 0.34], SOFT = 0.9;
  // From the middle out, in parts of the way to a corner: how much lighter a light paper is there, and what the light takes of its red, green and blue; how much of the ember there is in a dark one, and how far its own colour goes down from it.
  var OUT = [0, 0.4, 0.72, 1, 1.45], MORE = [1, 0.86, 0.5, 0.14, 0], WARM = [[1, 1, 1], [1, 0.995, 0.968], [1, 0.968, 0.87], [1, 0.93, 0.755], [0.98, 0.87, 0.62]], EMBER = [1, 0.76, 0.4, 0.14, 0], DEEP = [0, 0.1, 0.32, 0.56, 0.72], GLOWS = [134, 104, 255], BULB = [255, 246, 226];

  function lum(c) { var v = [0, 1, 2].map(function (i) { var x = c[i] / 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); }); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; }
  function apart(a, b) { a = lum(a); b = lum(b); return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05); }
  function rgb(c) { return 'rgb(' + c.map(Math.round).join() + ')'; }

  // (The light as it was made for the words on this paper, for what else stands in it and has no words to give: their maker's name, and the edge of the box.)
  var made = {};
  function lamp(paper) { return made[paper.slice(0, 3)] || light(paper, []); }
  // The light in this paper at each of OUT: [r, g, b] five times. `inks`: what is written over it. `slide`: a photo lies on it, which has colours of its own for the light: it is white.
  function light(paper, inks, slide) {
    var dark = I.night(paper) || inks.length && lum(inks[0]) > lum(paper), most = 0.66, deep = 0, l, k, top = Math.max(paper[0], paper[1], paper[2]), own = top - Math.min(paper[0], paper[1], paper[2]) > 45;
    // (A dark paper with a colour of its own is that colour, lit; one with none has Blooby's violet behind it. And a light one that has one is not made warm, but for a little: pink is pink.)
    var hue = own ? [0, 1, 2].map(function (n) { return Math.min(255, paper[n] * 250 / top + 24); }) : GLOWS, tint = 1 - 0.8 * part(top - Math.min(paper[0], paper[1], paper[2]), 12, 40);
    function at(m) { return OUT.map(function (_, i) { return [0, 1, 2].map(function (n) { return dark ? mix(paper[n] * (1 - deep * DEEP[i]), hue[n], m * EMBER[i]) : slide ? 255 - 14 * (1 - MORE[i]) : mix(paper[n], 255, MORE[i]) * mix(1, WARM[i][n], tint); }); }); }
    l = at(most);
    // (Where a word goes over a line of the drawing too, which is the lightest there is under them: there as anywhere it reads.)
    for (k = 0; dark && k < 14 && inks.some(function (c) { return apart(c, l[0].map(function (v) { return v + (255 - v) * FAINT[1]; })) < Math.min(4.7, apart(c, paper)); }); k++) l = at(most *= 0.86);
    // (A blue that is nearly too light for its words already has next to no room for a light; so it is the room round it that is darker, as round any lamp.)
    if (dark) { deep = 1 - most / 0.66; l = at(most); }
    l.dark = dark; l.faint = FAINT[slide ? 2 : dark ? 1 : 0];
    // (...and with the paper faint in it, as it is on bare paper: what faint() does, in numbers.)
    l.bare = l.map(function (c) { return c.map(function (v, n) { return dark ? v + l.faint * paper[n] * (1 - v / 255) : v * (1 - l.faint * (1 - paper[n] / 255)); }); });
    if (inks.length) made[paper.slice(0, 3)] = l;
    return l;
  }
  // What is under a place on it, `u` and `v` of the way across what it shines on and down: what was seen there of the drawing as it was lit, or the light alone past its paper.
  function there(l, u, v) {
    var g = l.glass || [0, 0, 1, 1], a = Math.floor((u - g[0]) / g[2] * 12), b = Math.floor((v - g[1]) / g[3] * 9), k = (b * 12 + a) * 4, r, i, f;
    if (l.seen && a >= 0 && a < 12 && b >= 0 && b < 9) return [l.seen[k], l.seen[k + 1], l.seen[k + 2]];
    r = Math.hypot((u - 0.5) / 0.5, (v - 0.47) / 0.53) * Math.SQRT1_2;
    for (i = 0; i < OUT.length - 2 && r > OUT[i + 1]; i++);
    f = part(r, OUT[i], OUT[i + 1]);
    return [0, 1, 2].map(function (n) { return Math.round(mix(l.bare[i][n], l.bare[i + 1][n], f)); });
  }
  function sight(lit) {
    var t = I.canvas(12, 9), d = t.getContext('2d', { willReadFrequently: true }), q = null;
    try { d.drawImage(lit, 0, 0, 12, 9); q = d.getImageData(0, 0, 12, 9).data; } catch (x) { /* (a picture from elsewhere, which may not be read) */ }
    t.width = t.height = 0;
    return q;
  }
  /* ONE LIGHT, WHATEVER IT SHINES ON: `at`, [its middle across, and down, how far from there to a corner's reach across, and down], in the dots of what is
     painted; so a paper that has the whole screen is lit by the light that is behind all of it, and no edge of it shows. */
  function middle(w, h, x, y, z) { return [(x + w / 2) * z, (y + h * 0.47) * z, w / 2 * Math.SQRT2 * z, h * 0.53 * Math.SQRT2 * z]; }
  function round(c, at, g) { var w = c.canvas.width, h = c.canvas.height; c.save(); c.setTransform(at[2], 0, 0, at[3], at[0], at[1]); c.fillStyle = g; c.fillRect(-at[0] / at[2], -at[1] / at[3], w / at[2], h / at[3]); c.restore(); }
  function glow(c, l, at) {
    var g = c.createRadialGradient(0, 0, 0, 0, 0, OUT[4]);
    l.forEach(function (k, i) { g.addColorStop(OUT[i] / OUT[4], rgb(k)); });
    round(c, at, g);
  }
  // What is lit, `lit`, over what is not, `was`, as far out as the light has come, `k`: whole in the middle of it, and nothing past its edge; and that is no edge, it goes as a light does.
  function shine(c, lit, was, at, k) {
    var r = k * (1 + SOFT), g, w = c.canvas.width, h = c.canvas.height;
    c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, w, h);
    if (k > 0 && k < 1) {
      g = c.createRadialGradient(0, 0, 0, 0, 0, r);
      [1, 0.9, 0.65, 0.35, 0.1, 0].forEach(function (v, n) { g.addColorStop(clamp(1 - SOFT * (1 - n / 5) / r), 'rgba(0,0,0,' + (v * clamp(k * 3)).toFixed(3) + ')'); });
      round(c, at, g); c.globalCompositeOperation = 'source-in';
    }
    if (k > 0) c.drawImage(lit, 0, 0);
    c.globalCompositeOperation = 'destination-over';
    if (k < 1) { if (typeof was === 'string') { c.fillStyle = was; c.fillRect(0, 0, w, h); } else c.drawImage(was, 0, 0); }
    c.globalCompositeOperation = 'source-over';
  }
  // ...and faint in it, what is on the paper, or the paper itself where there is nothing (`of`, a picture or a colour).
  function faint(c, l, of) {
    c.globalCompositeOperation = l.dark ? 'screen' : 'multiply'; c.globalAlpha = l.faint;
    if (typeof of === 'string') { c.fillStyle = of; c.fillRect(0, 0, c.canvas.width, c.canvas.height); } else c.drawImage(of, 0, 0);
    c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
  }

  /* WHAT COVERS ITS PAPER, a photo or a painting, IS A SLIDE ON THE TABLE: its own colours with the light through them, or a brown table would be a dirty light.
     Laid over itself as light is, it is lighter each time and no greyer; so as often as it takes, and a bright one not at all. (On dark paper, whose words are light,
     it may not be light: it is there in the violet that is behind it.) */
  function slid(pic, w, h, dark) {
    var e = I.canvas(w, h), c = e.getContext('2d'), t, d, k, i, q, n;
    c.drawImage(pic, 0, 0);
    if (dark) { c.globalCompositeOperation = 'color'; c.fillStyle = rgb(GLOWS); c.fillRect(0, 0, w, h); return e; }
    t = I.canvas(16, 12); d = t.getContext('2d', { willReadFrequently: true });
    try {
      for (k = 0; k < 4; k++) {
        d.drawImage(e, 0, 0, 16, 12); q = d.getImageData(0, 0, 16, 12).data;
        for (i = n = 0; i < q.length; i += 4) n += q[i] * 2 + q[i + 1] * 5 + q[i + 2];
        if (n / (q.length / 4) / 8 > 150) break;
        c.globalCompositeOperation = 'screen'; c.drawImage(e, 0, 0);
      }
    } catch (x) { /* (a picture from elsewhere, which may not be read: as it is) */ }
    t.width = t.height = 0;
    return e;
  }

  function inksOf(L) { var out = [], had = {}; L.strokes.forEach(function (q) { if (!had[q.color] && out.length < 8) { had[q.color] = 1; out.push(I.rgba(q.color)); } }); return out.length ? out : [I.rgba(L.ink || '#1f1b2e')]; }

  function dress(o, stage, w, h) {
    var L = o.words, z = w / o.size[0], V = o.top || 0, seen = V + o.size[1], paper = I.rgba(o.ground), q = w / (o.glass ? o.box.clientWidth : w), at = o.glass ? middle(o.glass[2], o.glass[3], o.glass[0], o.glass[1], q) : middle(w, h, 0, 0, 1);
    var pic = I.canvas(w, h), lit = I.canvas(w, h), ink = I.canvas(w, h), out = I.canvas(w, h, stage);
    var p = pic.getContext('2d'), t = lit.getContext('2d'), i = ink.getContext('2d'), c = out.getContext('2d');
    p.fillStyle = o.ground; p.fillRect(0, 0, w, h); I.lay(p, o.picture, w, h);
    var covers = I.covers(pic, o.ground), l = light(paper, inksOf(L), covers), slide = covers ? slid(pic, w, h, l.dark) : pic;
    glow(t, l, at); faint(t, l, slide);
    l.seen = sight(lit); l.glass = o.glass && [-o.glass[0] / o.glass[2], -o.glass[1] / o.glass[3], o.box.clientWidth / o.glass[2], h / q / o.glass[3]];
    if (covers) slide.width = slide.height = 0;
    // The words there are to see: those on the part of their paper that is up, up to where they had got.
    var from = Infinity, to = 0, last = 0, seenBy = 1, wrote, had = 0;
    var mine = L.strokes.filter(function (q) { return q.y > V - 0.2 * L.cap && q.y - 1.2 * L.cap < seen && q.pts[0].t <= o.wrote; });
    mine.forEach(function (q) { from = Math.min(from, q.pts[0].t); to = Math.max(to, Math.min(o.wrote, q.pts[q.pts.length - 1].t)); });
    wrote = from;
    /* WRITTEN AS THEY ARE ON THEIR OWN PAPER: a line of the writing is put down whole, once the hand is done with it, and the one it is on is drawn from its beginning
       every time (said). Put down a bit at a time each was a hair heavier at every join, and all of them went thinner at once as they landed. */
    function some(c, lines, strokes, a, b) { c.setTransform(z, 0, 0, z, 0, -V * z); W.paint(c, { cap: L.cap, ink: L.ink, lines: lines, strokes: strokes }, a, b, V, seen); c.setTransform(1, 0, 0, 1, 0, 0); }
    function write(t) {
      some(i, L.lines, [], wrote > from ? wrote + 0.01 : 0, t);      // (what no hand here has a letter for)
      for (; had < mine.length && mine[had].pts[mine[had].pts.length - 1].t <= t; had++) some(i, [], [mine[had]], 0, o.wrote);
      wrote = t;
    }
    function said() {
      if (!(wrote > from)) return;
      c.globalAlpha = clamp(seenBy); c.drawImage(ink, 0, 0);
      if (had < mine.length && mine[had].pts[0].t <= wrote) some(c, [], [mine[had]], 0, wrote);
      c.globalAlpha = 1;
    }
    function around(s) { if (o.beyond) beyond(o.beyond, o.ground, s, l); }
    return { all: [pic, lit, ink, out], empty: false,
      put: function (s) {
        var w1 = part(s, WRITES, 1), t1 = from + (to - from) * w1;
        if (w1 > 0 && t1 > wrote) write(s >= 1 ? o.wrote : t1);
        // (Going back they are not unwritten: they go out with the light.)
        seenBy = s < last ? Math.min(seenBy, smooth(part(s, 0.3, 0.95))) : Math.min(1, seenBy + (s - last) * 6);
        last = s;
        shine(c, lit, pic, at, far(s));
        around(s);
        said();
      },
      rest: function () { var e = I.canvas(w, h); around(1); shine(c, lit, pic, at, 1); e.getContext('2d').drawImage(out, 0, 0); said(); return e; } };
  }
  // How far out the light has come: at once as it is turned on, and then slower to the edges.
  function far(s) { var x = part(s, 0, LIT); return 1 - Math.pow(1 - smooth(x), 1.35); }

  /* THE WHOLE SCREEN HAS IT: where the paper is all there is on it, the light goes on past its edges to the glass's, behind whatever stands there. */
  function beyond(host, ground, s, l) {
    var e = host._lamp, a, d, c, w, h;
    if (!(s > 0)) { if (e) { e.remove(); [e, e._lit].forEach(function (q) { q.width = q.height = 0; }); host._lamp = null; } return; }
    a = host.getBoundingClientRect(); d = Math.min(1.5, global.devicePixelRatio || 1); w = Math.round(a.width * d); h = Math.round(a.height * d);      // (there is nothing fine in it)
    if (!e) { e = host._lamp = I.canvas(1, 1); e._lit = I.canvas(1, 1); e.setAttribute('aria-hidden', 'true'); e.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;pointer-events:none'; host.insertBefore(e, host.firstChild); }
    if (e.width !== w || e.height !== h || l && e._of !== l) {
      [e, e._lit].forEach(function (q) { q.width = w; q.height = h; });
      e._of = l = l || e._of || lamp(I.rgba(ground)); c = e._lit.getContext('2d'); glow(c, l, middle(a.width, a.height, 0, 0, d)); faint(c, l, ground);
    }
    shine(e.getContext('2d'), e._lit, ground, middle(a.width, a.height, 0, 0, d), far(s));
  }
  // The same, as a ground for what shows of a paper's box round its picture: a hair of it, round the corners.
  function edge(s, paper) {
    var k = smooth(part(far(s), 0.35, 1));
    return s > 0 ? 'radial-gradient(70.7% 75% at 50% 47%,' + lamp(paper).bare.map(function (c, i) { return rgb(c.map(function (v, n) { return mix(paper[n], v, k); })) + ' ' + OUT[i] * 100 + '%'; }) + ')' : '';
  }

  global.SkriblWays = global.SkriblWays || {};
  // (What each of these is: lib/evening.js, at its foot.)
  global.SkriblWays.lamp = { ms: 3300, back: 0.34, stir: 0.12, ease: function (x) { return x; }, dress: dress, at: 0.7, beyond: beyond, edge: edge,
    // (Asked with no paper, whether there is a light of its own under the words at all.)
    over: function (s, y, h, paper, x, w) { return s > 0.2 ? paper ? there(lamp(paper), w ? x / w : 0.5, y / h) : BULB : null; } };
})(window);
