/* THE LIGHT BEHIND HIM ON A DARK PAGE (the owner, Dec 30: "How might we backlight him so the shoes stay black?  Spotlight?"): Blooby's own line is a dark ink, and
 * his shoes are two loops of it with nothing in them, so on a dark page neither would be seen. It is the lamp he has when the app opens (splash.js, THE STAGE):
 * a lens hung over him, a narrow cone down from it in the icon's lilac, and a pool on what he stands on, with a little of it thrown back up, so that his shoes
 * show in the air as well. Only light is in the picture: whatever is behind it is still there.
 *
 * WIDE ENOUGH TO TAKE HIS SIDES IN (the owner, of the first one: "the spotlight needs to be a little wider to cover his sides"): so it is the lens that is wide,
 * and the cone is wider than he is from the top of him down, not only at his feet.
 *
 *   BloobyLight(him, tall, over)     a canvas, lit, for him `him` px wide with his arms up: the lens `tall` px over the floor, and the floor its lower edge;
 *                                    `over`, how much room there is above the lens for the glow round it
 *
 * PAINTED A DOT AT A TIME, WITH A SPECKLE TOO FINE TO SEE, as the splash's is: a gradient this soft makes stripes on a phone (the owner, Dec 5: "What's going on
 * with the spotlight?"). */
(function () {
  'use strict';
  var FAR = [158, 136, 255], NEAR = [247, 243, 255], DOTS = 1.5;
  function ease(t) { t = t < 0 ? 0 : t > 1 ? 1 : t; return t * t * (3 - 2 * t); }
  window.BloobyLight = function (him, tall, over) {
    var wide = Math.min(him * 1.32, 300), eye = him * 0.15, w = Math.round(wide + 28), h = Math.round(tall + over), c = document.createElement('canvas'), W = c.width = Math.round(w * DOTS), H = c.height = Math.round(h * DOTS);
    var g = c.getContext('2d'), im = g.createImageData(W, H), d = im.data, big = tall / 115, i = 0;
    c.style.width = w + 'px'; c.style.height = h + 'px';
    for (var py = 0; py < H; py++) {
      var y = (py + 0.5) / DOTS - over, down = Math.max(0, Math.min(1, y / tall)), half = eye - 2 + (wide / 2 - eye + 2) * down, soft = 2.5 + 15 * down;
      var fall = y > 0 ? (0.86 - 0.34 * down) * ease((tall + 4 - y) / 22 + 0.35) : 0, back = 0.9 * Math.exp(-Math.pow((y - tall) / (30 * big), 2));
      for (var px = 0; px < W; px++, i += 4) {
        var x = Math.abs((px + 0.5) / DOTS - w / 2), cone = ease((half - x) / soft + 0.5) * fall;
        var pool = ease((1.12 - Math.pow(x / (wide / 2), 2) - Math.pow((y - tall) / (wide * 0.088), 2)) / 0.42) * 0.98;
        var lens = ease((1.25 - Math.pow(x / eye, 2) - Math.pow(y / 2.8, 2)) / 0.5), halo = Math.exp(-Math.pow(x / (eye * 2.1), 2) - Math.pow(y / 12, 2)) * 0.55;
        var up = back * Math.exp(-Math.pow(x / (wide * 0.34), 2)) * ease((w / 2 - x) / (wide * 0.2)), a = 1 - (1 - cone * 0.92) * (1 - pool) * (1 - lens) * (1 - halo) * (1 - up);
        var near = Math.min(1, lens + pool * 0.82 + cone * (1 - down) * 0.55 + up * 0.6);
        for (var k = 0; k < 3; k++) d[i + k] = FAR[k] + (NEAR[k] - FAR[k]) * near;
        d[i + 3] = a * 255 + (Math.random() + Math.random() - 1) * 0.9;
      }
    }
    g.putImageData(im, 0, 0);
    return c;
  };
})();
