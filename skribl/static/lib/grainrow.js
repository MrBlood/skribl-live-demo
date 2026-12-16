/* The Paper row under the ground's colours: one row, both editors (the papers, A: the owner's "All yes", Dec 14).
 *
 * WHAT IT OWNS: the row's pictures (each paper on the ground chosen, its
 * grain made stronger so a picture this small shows it), which choice is
 * lit, and the chosen paper's words under the row (its own data-spec and
 * data-say, _skribl_draw_drawer.html, and what it does to Ink and the
 * Pencil, data-pens, a line of its own: the pens on the papers, lib/grain.js
 * pen). WHAT IT DOES NOT: the paper itself.
 * A pick goes to the editor, which lays it on the canvas (lib/grain.js) and
 * keeps it with the drawing; a drawing opened, or a new one, tells the row
 * which paper it is on.
 *
 *   SkriblGrainRow.attach({ ground: () => hex, pick: id => {} }) -> { show(id), paint() }
 *
 * The pictures are painted when the row is on screen (they have no size
 * while it is hidden) and again for a new ground: a swatch, the custom
 * colour, or a drawing opened (show). Editors only; the players have no
 * drawer. */
(function () {
  'use strict';
  var group = document.getElementById('grainGroup');
  var seg = document.getElementById('grainSeg');
  var spec = document.getElementById('grainSpec');
  var say = document.getElementById('grainSay');
  var pens = document.getElementById('grainPens');

  function attach(o) {
    if (!group || !seg || !o) return { show: function () {}, paint: function () {} };
    var buttons = Array.prototype.slice.call(seg.querySelectorAll('[data-grain]'));
    var current = '';

    function light(id) {
      buttons.forEach(function (b) {
        var on = (b.getAttribute('data-grain') || '') === id;
        b.classList.toggle('active', on);
        b.setAttribute('aria-pressed', String(on));
        if (on) {
          if (spec) spec.textContent = b.getAttribute('data-spec') || '';
          if (say) say.textContent = (b.getAttribute('data-say') || '') + ' Any colour above, Dark too.';
          if (pens) { pens.textContent = b.getAttribute('data-pens') || ''; pens.hidden = !pens.textContent; }
        }
      });
    }

    /* Each picture is a window on the paper at about the size a phone shows
     * a drawing (0.7 of its own units to a pixel), the grain 2.2 times as
     * strong, so seven small pictures each say which paper they are. */
    function paint() {
      var G = window.SkriblGrain;
      if (!G || group.hidden) return;
      var ground = String(o.ground() || '#0d0f14');
      var dpr = Math.max(1, Math.min(3, window.devicePixelRatio || 1)), k = 0.7;
      buttons.forEach(function (b) {
        var c = b.querySelector('canvas.dp-art');
        if (!c || !c.clientWidth) return;
        var w = c.clientWidth, h = c.clientHeight;
        c.width = Math.round(w * dpr); c.height = Math.round(h * dpr);
        var x = c.getContext('2d');
        x.setTransform(dpr, 0, 0, dpr, 0, 0);
        x.fillStyle = ground; x.fillRect(0, 0, w, h);
        var id = b.getAttribute('data-grain') || '';
        x.setTransform(dpr * k, 0, 0, dpr * k, 0, 0);
        G.draw(x, id, 'under', w / k, h / k, ground, 2.2);
        G.draw(x, id, 'over', w / k, h / k, ground, 2.2);
      });
    }

    seg.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('[data-grain]') : null;
      if (!b || !seg.contains(b)) return;
      current = b.getAttribute('data-grain') || '';
      light(current);
      o.pick(current);
    });

    // A new ground repaints the pictures: after the editor has taken it
    // (the editors' own listeners run after this capture), so on the frame.
    var soon = function () { requestAnimationFrame(paint); };
    document.addEventListener('click', function (e) {
      if (e.target && e.target.closest && e.target.closest('.bg-swatch[data-bg], [data-paper]')) soon();
    }, true);
    document.addEventListener('input', function (e) {
      if (e.target && e.target.id === 'customBgInput') soon();
    }, true);
    // Shown, the row paints: by the Pen | Background switch, or the drawer
    // opening on Background.
    if (typeof MutationObserver !== 'undefined') {
      var mo = new MutationObserver(soon);
      mo.observe(group, { attributes: true, attributeFilter: ['hidden'] });
      var panel = document.getElementById('drawPanel');
      if (panel) mo.observe(panel, { attributes: true, attributeFilter: ['hidden'] });
      new MutationObserver(soon).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    }
    window.addEventListener('resize', soon);

    light(current);
    return {
      show: function (id) {
        current = (window.SkriblGrain && window.SkriblGrain.IDS.indexOf(id) >= 0) ? id : '';
        light(current);
        soon();
      },
      paint: paint
    };
  }

  window.SkriblGrainRow = { attach: attach };
})();
