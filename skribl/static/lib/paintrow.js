/* Watercolor's paints, where the colours are while it is the brush (the owner's
 * "All yes", Dec 16, to the watercolor mock's A: "the colour row becomes the
 * paints"). The Pad's alone in watercolor's first step.
 *
 * While Watercolor is the brush (lib/brushes.js marks body.brush-water and
 * says so with a skribl:brush event) the colour row's label says Paint, and in
 * place of the pen's colours (styles.css hides them) it holds:
 *   - the tin's paints and clear water, each a dot of how the paint looks laid
 *     over white (lib/watercolor.js hex), the one picked ringed;
 *   - the tins (lib/watercolor.js PALETTES), one row of choices;
 *   - the paint's own words ("Cerulean. A little chalky: ...") and Mix: Mix
 *     takes the next paint picked as a second, in a share set on its slider,
 *     and One paint lets it go.
 * What is picked is the brush's (lib/brushes.js setWater: pal, paint, mix,
 * share), kept as its settings are, and every new water line carries it. */
(function () {
  'use strict';

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  /* Clear water's dot: its own look, as each paint's dot is its paint's (W.hex),
   * the same in both themes: white touched with blue, and a blue drop. */
  var WATER_LOOK = ['#f4f8ff', '#2f6fd6'];
  var DROP = '<svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3.5c3 4.2 5.5 7.4 5.5 10.2a5.5 5.5 0 0 1-11 0c0-2.8 2.5-6 5.5-10.2z"/></svg>';

  function mount() {
    var W = window.SkriblWatercolor, B = window.SkriblBrush;
    var dots = document.getElementById('paintGroup'), tins = document.getElementById('paintTins'),
        say = document.getElementById('paintSay'), share = document.getElementById('paintShare');
    if (!W || !B || !dots || !tins || !say) return null;
    var label = document.querySelector('.color-section > .draw-section-label');
    var byId = {};
    W.PAINTS.forEach(function (p) { byId[p.id] = p; });
    var mixing = false;

    function tin() {
      var st = B.waterState();
      for (var i = 0; i < W.PALETTES.length; i++) if (W.PALETTES[i].id === st.pal) return W.PALETTES[i];
      return W.PALETTES[0];
    }
    function paintDots() {
      var st = B.waterState(), t = tin();
      dots.textContent = '';
      t.paints.concat([W.WATER]).forEach(function (id) {
        var water = id === W.WATER, p = byId[id];
        var b = el('button', 'color-dot paint-dot' + (water ? ' paint-water' : ''));
        b.type = 'button';
        b.setAttribute('data-paint', id);
        b.setAttribute('aria-label', water ? 'Clear water' : p.name);
        b.title = water ? 'Clear water' : p.name;
        if (water) { b.innerHTML = DROP; b.style.background = WATER_LOOK[0]; b.style.color = WATER_LOOK[1]; }
        else b.style.background = W.hex(id, 0.7);
        var on = id === st.paint, mixed = !water && st.mix === id && st.mix !== st.paint;
        b.classList.toggle('active', on);
        b.classList.toggle('mixed', mixed);
        b.setAttribute('aria-pressed', String(on || mixed));
        dots.appendChild(b);
      });
    }
    function paintTins() {
      var st = B.waterState();
      tins.textContent = '';
      W.PALETTES.forEach(function (t) {
        var b = el('button', 'paint-tin', t.name);
        b.type = 'button';
        b.setAttribute('data-tin', t.id);
        b.setAttribute('aria-pressed', String(t.id === st.pal));
        b.title = t.say;
        tins.appendChild(b);
      });
    }
    function words() {
      var st = B.waterState(), p = byId[st.paint], m = st.mix && st.mix !== st.paint ? byId[st.mix] : null;
      say.textContent = '';
      var b = el('b');
      if (st.paint === W.WATER || !p) {
        b.textContent = 'Clear water.';
        say.appendChild(b);
        say.appendChild(document.createTextNode(' It wets the paper and lifts paint that does not stain.'));
      } else if (m) {
        b.textContent = p.name + ' and ' + m.name + '.';
        say.appendChild(b);
        say.appendChild(document.createTextNode(' ' + (100 - st.share) + '% and ' + st.share + '%.'));
      } else if (mixing) {
        b.textContent = p.name + '.';
        say.appendChild(b);
        say.appendChild(document.createTextNode(' Pick a second paint to mix in.'));
      } else {
        b.textContent = p.name + '.';
        say.appendChild(b);
        say.appendChild(document.createTextNode(' ' + p.say));
      }
      if (st.paint !== W.WATER && p) {
        var mix = el('button', 'paint-mix', m ? 'One paint' : mixing ? 'Not now' : 'Mix');
        mix.type = 'button';
        mix.setAttribute('data-mix', '');
        say.appendChild(document.createTextNode(' '));
        say.appendChild(mix);
      }
      // ON A DARK PAPER (the owner's yes, Dec 16, to the Flip mock's A): its
      // paints are see-through, so there they barely show, as on black. Said
      // once, here, while the paper is dark. A canvas with nothing on it, its
      // colour never picked, is Paper already (lib/canvasground.js, Dec 22);
      // this is for the dark paper somebody drew on or chose.
      if (darkPaper()) say.appendChild(el('span', 'paint-dark', 'On a dark paper it shows faintly, as on black. Paper and White show it best.'));
      if (share) {
        share.hidden = !m;
        if (m) {
          var lab = share.querySelector('label'), val = share.querySelector('.prop-val'), inp = share.querySelector('input');
          if (lab) lab.textContent = m.name;
          if (val) val.textContent = st.share + '%';
          if (inp) { inp.value = String(st.share); inp.style.setProperty('--slider-fill', ((st.share - 10) / 80 * 100) + '%'); }
        }
      }
    }
    function all() {
      paintDots(); paintTins(); words();
      try { document.dispatchEvent(new CustomEvent('skribl:paint')); } catch (e) {}   // the pen button wears it (lib/penswoosh.js)
    }
    /* Whether the drawing's paper is dark: each editor marks a light one on
       its canvas (.light-bg: the Pad's .canvas-wrap, Flip's #zoomLayer). */
    var grounds = ['.canvas-wrap', '#zoomLayer'].map(function (q) { return document.querySelector(q); }).filter(Boolean);
    function darkPaper() { return grounds.length > 0 && !grounds.some(function (g) { return g.classList.contains('light-bg'); }); }
    if (window.MutationObserver) grounds.forEach(function (g) {
      new MutationObserver(function () { if (B.name && B.name() === 'watercolor') words(); }).observe(g, { attributes: true, attributeFilter: ['class'] });
    });

    dots.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('[data-paint]') : null;
      if (!b) return;
      var id = b.getAttribute('data-paint'), st = B.waterState();
      if (mixing && id !== W.WATER && id !== st.paint) { B.setWater('mix', id); mixing = false; }
      else { B.setWater('paint', id); B.setWater('mix', ''); mixing = false; }
      all();
    });
    tins.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('[data-tin]') : null;
      if (!b) return;
      var id = b.getAttribute('data-tin'), t = null;
      for (var i = 0; i < W.PALETTES.length; i++) if (W.PALETTES[i].id === id) t = W.PALETTES[i];
      if (!t) return;
      B.setWater('pal', id);
      var st = B.waterState();
      if (st.paint === W.WATER && t.paints.indexOf(st.last) < 0) B.setWater('last', t.paints[0]);   // what comes back after it (lib/brushes.js fresh) is in this tin
      if (st.paint !== W.WATER && t.paints.indexOf(st.paint) < 0) { B.setWater('paint', t.paints[0]); B.setWater('mix', ''); }
      else if (st.mix && t.paints.indexOf(st.mix) < 0) B.setWater('mix', '');
      mixing = false;
      all();
    });
    say.addEventListener('click', function (e) {
      if (!(e.target.closest && e.target.closest('[data-mix]'))) return;
      var st = B.waterState();
      if (st.mix && st.mix !== st.paint) { B.setWater('mix', ''); mixing = false; }
      else mixing = !mixing;
      all();
    });
    if (share) {
      var inp = share.querySelector('input');
      if (inp) inp.addEventListener('input', function () { B.setWater('share', parseFloat(inp.value)); words(); });
    }
    function brush() {
      var on = B.name() === 'watercolor';
      if (label) label.textContent = on ? 'Paint' : 'Color';
      if (!on) mixing = false;
      if (on) all();
    }
    document.addEventListener('skribl:brush', brush);
    brush();
    window.SkriblPaintRow.refresh = all;
    return { refresh: all };
  }
  /* A new drawing starts on a paint, never on clear water (lib/brushes.js
   * fresh): asked by each editor's New. */
  function fresh() {
    var B = window.SkriblBrush;
    if (B && B.fresh && B.fresh() && window.SkriblPaintRow.refresh) window.SkriblPaintRow.refresh();
  }

  window.SkriblPaintRow = { mount: mount, fresh: fresh };
})();
