/* The smart fade: a card's bar in the colors of the drawing it lies on.
 *
 * THE OWNER, at the Gallery card: "The fade has to be like the glass with
 * smart fade, sampling the background for the fade colors and making it
 * subtle. It's so obvious and ugly when it's wrong." Then "Smart fade is
 * good". Skribl's own Gallery and Library have it on their cards
 * (lib/fullbar.js). Every full screen wore it too, until the quiet player
 * took the drawing's own ink (lib/ownink.js, Jan 1).
 *
 * THE DRAWING'S FOOT is its bottom eighth in 16 strips across, each strip the
 * middle value of its own pixels: a line of ink through a strip does not tint
 * it. What the canvas leaves clear is the ground painted under it.
 *
 * TONE. A control over ground that reads 115 or more (luma, of 255) wears the
 * light glass, under that the dark. Words go by what is under their own
 * letters, not their box; a name over light on one side and dark on the
 * other (a title crossing a tall drawing's edge on a desk) gets a capsule,
 * `cap`, that carries its ink over both.
 *
 * NOTHING ON A GUESS. A drawing that cannot be read keeps the scrim the bar
 * had before: another site's card, and a photo under the drawing as a picture
 * of its own (the link page's and the Pad's), which the canvas does not hold.
 *
 *   SkriblSmartFade.foot(canvas, ground) -> 16 [r, g, b], or null
 *   SkriblSmartFade.medians(px)          -> the same, from 96x12 pixels read elsewhere
 *   SkriblSmartFade.ground(el)           -> the first colour painted under el, up from it
 *   SkriblSmartFade.gradient(cols)       -> the fade's colours, left to right
 *   SkriblSmartFade.tone(el, at, words)  -> sets t-dark or t-light; { dark, mixed }
 *   SkriblSmartFade.watchTheme(host, fn) -> fn after a theme turn while host is in the page
 */
(function (global) {
  'use strict';
  var doc = global.document, N = 16, W = 6, H = 12;

  function medians(px) {
    if (!px) return null;
    var out = [];
    for (var s = 0; s < N; s++) {
      var ch = [[], [], []];
      for (var y = 0; y < H; y++) {
        for (var x = s * W; x < s * W + W; x++) {
          for (var i = 0, o = (y * N * W + x) * 4; i < 3; i++) ch[i].push(px[o + i]);
        }
      }
      out.push(ch.map(function (v) { v.sort(function (a, b) { return a - b; }); return v[v.length >> 1]; }));
    }
    return out;
  }
  /* A canvas's foot, over the ground under it, or with `top` its head. A
     tainted canvas throws on the read, and is unreadable, not black. */
  function foot(cv, under, top) {
    try {
      var c = doc.createElement('canvas'), g = c.getContext('2d');
      c.width = N * W; c.height = H;
      g.fillStyle = rgb(under || [255, 255, 255]);
      g.fillRect(0, 0, N * W, H);
      g.drawImage(cv, cv.width * 0.01, cv.height * (top ? 0.01 : 0.875), cv.width * 0.98, cv.height * 0.115, 0, 0, N * W, H);
      return medians(g.getImageData(0, 0, N * W, H).data);
    } catch (e) { return null; }
  }
  function ground(el) {
    for (var e = el; e && e.nodeType === 1; e = e.parentElement) {
      var m = getComputedStyle(e).backgroundColor.match(/[\d.]+/g);
      if (m && (m.length < 4 || +m[3] > 0.5)) return [+m[0], +m[1], +m[2]];
    }
    return [255, 255, 255];
  }
  function rgb(v) { return 'rgb(' + v[0] + ' ' + v[1] + ' ' + v[2] + ')'; }
  /* The fade's colours, left to right, each strip at its middle. */
  function gradient(cols) {
    return 'linear-gradient(to right, ' + cols.map(function (v, k) {
      return rgb(v) + ' ' + ((k + 0.5) / cols.length * 100).toFixed(1) + '%';
    }).join(', ') + ')';
  }
  function luma(v) { return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; }
  /* Light or dark by what is under a control's box, or a word's letters. */
  function tone(el, at, words) {
    var q = el.getBoundingClientRect();
    if (words) {
      var rg = doc.createRange();
      rg.selectNodeContents(el);
      var t = rg.getBoundingClientRect();
      if (t.width) q = t;
    }
    var y = (q.top + q.bottom) / 2, L = 0, c = 0, lit = 0;
    for (var x = q.left; x <= q.right; x += 2) {
      var v = luma(at(x, y));
      L += v; c++;
      if (v >= 115) lit++;
    }
    var dark = !c || L / c < 115;
    el.classList.toggle('t-dark', dark);
    el.classList.toggle('t-light', !dark);
    return { dark: dark, mixed: lit > 0 && lit < c };
  }

  /* ONE WATCH ON THE PAGE'S THEME for every bar: the ground beside a drawing
     turns with it, and a control over that ground has to turn too. A bar
     whose host has left is dropped at the next turn. */
  var watched = [], themeOn = false;
  function themed() {
    watched = watched.filter(function (w) {
      if (!w.host.isConnected) return false;
      w.fn();
      return true;
    });
  }
  function watchTheme(host, fn) {
    var w = { host: host, fn: fn };
    watched.push(w);
    if (!themeOn) {
      themeOn = true;
      if (global.MutationObserver) {
        new MutationObserver(themed).observe(doc.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
      }
      var mq = global.matchMedia && global.matchMedia('(prefers-color-scheme: dark)');
      if (mq && mq.addEventListener) mq.addEventListener('change', themed);
    }
    return function () { watched = watched.filter(function (x) { return x !== w; }); };
  }

  global.SkriblSmartFade = { foot: foot, medians: medians, ground: ground, gradient: gradient,
                             tone: tone, watchTheme: watchTheme };
})(window);
