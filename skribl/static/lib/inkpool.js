/* Ink's pool: where the pen rests, the ink spreads, wider and darker, as a fountain pen's does (the
 * owner's "All yes", Dec 14: the Ink mock's A).
 *
 * Shared by both editors. A stroke begins it (begin, with the editor's hooks), every point the
 * editor captures says the pen moved (moved), and the lift, a pinch or anything that ends the stroke
 * stops it (end). While the pen rests more than 0.12 s, a point is laid at the resting nib each time
 * the pool has grown by a third of a pixel: toward lib/brushes.js's Pool size, at its Bleed rate,
 * darker by its Deepen, nudged by the golden angle so the blot's edge reads soaked-in rather than
 * stamped. Each point is only a position, a width, a colour and the editor's own time, so the saved
 * drawing says nothing new and the player replays the pool growing as it grew, at every speed,
 * without knowing ink.
 *
 * Hooks, from the editor: last() -> the stroke's last point ({x, y, size, color}); count() -> its
 * points so far; add({x, y, size, color}) -> push and paint a point the way the editor's own capture
 * does (its time, its live layer, its group count); live() -> whether the stroke is still down.
 */
(function () {
  'use strict';

  var REST = 0.12;          // seconds still before the ink starts to pool (a hand's tremor is not a rest)
  var STEP = 0.35;          // a point each time the pool grows this much wider
  var hooks = null, timer = null, restFrom = 0, restAt = null, restW = 0, restColor = null;

  /* The colour, darker by k: '#rrggbb' stays '#rrggbb' and 'rgba(r, g, b, a)' keeps its alpha and its
   * shape, the two the editors' colours come in (lib/brushes.js colorFor). */
  function darken(c, k) {
    var f = function (v) { return Math.max(0, Math.min(255, Math.round(v * (1 - k)))); };
    var m = /^#([0-9a-f]{6})$/i.exec(c || '');
    if (m) {
      var h = m[1], out = '#';
      for (var i = 0; i < 3; i++) out += ('0' + f(parseInt(h.slice(i * 2, i * 2 + 2), 16)).toString(16)).slice(-2);
      return out;
    }
    m = /^rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*(?:,\s*([\d.]+)\s*)?\)$/.exec(c || '');
    if (m) return 'rgba(' + f(+m[1]) + ', ' + f(+m[2]) + ', ' + f(+m[3]) + ', ' + (m[4] === undefined ? 1 : +m[4]) + ')';
    return c;
  }

  function tick() {
    if (!hooks) return;
    if (hooks.live && !hooks.live()) { end(); return; }
    var B = window.SkriblBrush;
    if (!B || B.name() !== 'ink') return;
    var r = (performance.now() - restFrom) / 1000 - REST;
    if (r <= 0) return;
    var last = hooks.last();
    if (!last) return;
    if (!restAt) { restAt = { x: last.x, y: last.y }; restW = B.inkRest(last.size); restColor = last.color; }
    var s = B.ink(), size = s.pool / 10;
    var f = 1 + (size - 1) * (1 - Math.exp(-r / B.tau(s.rate))), w = restW * f;
    if (w - last.size < STEP) return;
    var deep = s.deepen / 100 * (f - 1) / Math.max(0.01, size - 1);
    var a = hooks.count() * 2.399, j = w * 0.07;   // the golden angle: never the same side twice
    var pt = { x: restAt.x + Math.cos(a) * j, y: restAt.y + Math.sin(a) * j, size: w, color: darken(restColor, 0.45 * deep) };
    hooks.add(pt);
    B.inkFollow(w);
  }

  function begin(h) {
    end();
    if (!window.SkriblBrush || window.SkriblBrush.name() !== 'ink' || !h) return;
    hooks = h; restFrom = performance.now(); restAt = null;
    timer = setInterval(tick, 40);
  }
  function moved() { restFrom = performance.now(); restAt = null; }
  function end() {
    if (timer) clearInterval(timer);
    timer = null; hooks = null; restAt = null;
  }

  var api = { begin: begin, moved: moved, end: end, darken: darken, REST: REST };
  if (typeof window !== 'undefined') window.SkriblInkPool = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
