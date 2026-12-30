/* THE LIGHT BEHIND HIM ON A DARK PAGE (the owner, Dec 30: "How might we backlight him so the shoes stay black?"): Blooby's own line is a dark ink, and his shoes
 * are two loops of it with nothing in them, so on a dark page neither would be seen. So there is a soft light standing behind all of him, brightest at his feet and
 * gone just past his hands, in the lilac his icon has under him. Only light is in the picture: whatever is behind it is still there.
 *
 *   BloobyLight(him, room)     a canvas, lit, for him `him` px wide with his arms up: what he stands on is its lower edge, and it is never taller than `room`
 *
 * PAINTED A DOT AT A TIME, WITH A SPECKLE TOO FINE TO SEE, as the splash's light is: a gradient this soft makes stripes on a phone (the owner, Dec 5: "What's
 * going on with the spotlight?"). */
(function () {
  'use strict';
  var FAR = [124, 92, 255], NEAR = [236, 229, 255], DOTS = 1.5;
  function ease(t) { t = t < 0 ? 0 : t > 1 ? 1 : t; return t * t * (3 - 2 * t); }
  window.BloobyLight = function (him, room) {
    var tall = him * 566 / 540, w = Math.round(Math.min(him * 1.9, window.innerWidth)), h = Math.round(Math.min(room, tall * 1.32)), low = tall * 0.16;
    var c = document.createElement('canvas'), W = c.width = Math.round(w * DOTS), H = c.height = Math.round(h * DOTS), g = c.getContext('2d'), im = g.createImageData(W, H), d = im.data, i = 0;
    c.style.width = w + 'px'; c.style.height = h + 'px';
    for (var py = 0; py < H; py++) {
      var y = h - low - (py + 0.5) / DOTS, v = y > 0 ? y / (h - low) : -y / (low * 3.2);      // (from its middle, a little over his feet: up to its top, and under it more slowly than there is room to see)
      for (var px = 0; px < W; px++, i += 4) {
        var x = ((px + 0.5) / DOTS - w / 2) / (w / 2), r = Math.sqrt(x * x + v * v), near = Math.pow(ease(1 - r * 1.05), 0.8);
        for (var k = 0; k < 3; k++) d[i + k] = FAR[k] + (NEAR[k] - FAR[k]) * near;
        d[i + 3] = Math.pow(ease(1 - r), 0.62) * 240 + (Math.random() + Math.random() - 1) * 0.9;
      }
    }
    g.putImageData(im, 0, 0);
    return c;
  };
})();
