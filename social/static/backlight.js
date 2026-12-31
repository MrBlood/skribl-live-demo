/* THE LIGHT BEHIND HIM ON A DARK PAGE (the owner, Dec 30: "How might we backlight him so the shoes stay black?"): Blooby's own line is a dark ink, and his shoes
 * are two loops of it with nothing in them, so on a dark page neither would be seen. So there is a soft light standing behind all of him, in the lilac his icon has
 * under him, gone just past his hands. It is even behind his body and falls away outside it, so that his line is dark on it all the way round, the top of his head
 * and his shoes too (3 to 1 at the least; verify_leap and verify_him read it). Only light is in the picture: whatever is behind it is still there.
 *
 *   BloobyLight(him, o)     a canvas, lit, for him `him` px wide with his arms up; its lower edge is what he stands on. o.cut: how much of it can be seen over
 *                           that, where something stands in front of the rest (the drawing, the top of the screen); o.fade: how much room it has to fade away
 *                           in, where nothing does; o.under: how far it goes on under his feet, fading, where they stand on nothing with an edge;
 *                           o.wide: how many of him across, where it has less room over him than it would take; o.mid: how high its middle is, where only the
 *                           top of him is seen (his own middle, unless it is said)
 *
 * PAINTED A DOT AT A TIME, WITH A SPECKLE TOO FINE TO SEE, as the splash's light is: a gradient this soft makes stripes on a phone (the owner, Dec 5: "What's
 * going on with the spotlight?"). */
(function () {
  'use strict';
  var FAR = [124, 92, 255], NEAR = [236, 229, 255], DOTS = 1.5;
  function ease(t) { t = t < 0 ? 0 : t > 1 ? 1 : t; return t * t * (3 - 2 * t); }
  window.BloobyLight = function (him, o) {
    var tall = him * 566 / 540, w = Math.round(Math.min(him * (o.wide || 1.9), window.innerWidth)), under = o.under || 0, up = Math.round(o.mid === undefined ? Math.min(o.fade || 1e4, tall * 1.32) : o.fade), seen = Math.round(Math.min(up, o.cut || 1e4)), h = seen + under, mid = o.mid === undefined ? tall * 0.38 : o.mid;
    var c = document.createElement('canvas'), W = c.width = Math.round(w * DOTS), H = c.height = Math.round(h * DOTS), g = c.getContext('2d'), im = g.createImageData(W, H), d = im.data, i = 0;
    c.style.width = w + 'px'; c.style.height = h + 'px';
    for (var py = 0; py < H; py++) {
      var y = seen - mid - (py + 0.5) / DOTS, v = y > 0 ? y / (up - mid) : -y / (under ? mid + under : mid * 3);      // (from its middle, up to its top and down; under an edge it is cut there, bright)
      for (var px = 0; px < W; px++, i += 4) {
        var x = ((px + 0.5) / DOTS - w / 2) / (w / 2), r = Math.sqrt(x * x + v * v), near = Math.pow(ease(1 - r * 0.92), 0.9);
        for (var k = 0; k < 3; k++) d[i + k] = FAR[k] + (NEAR[k] - FAR[k]) * near;
        d[i + 3] = ease((1 - r) / 0.5) * 245 + (Math.random() + Math.random() - 1) * 0.9;
      }
    }
    g.putImageData(im, 0, 0);
    return c;
  };
})();
