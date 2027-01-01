/* THE TWO TABS OF A PAPER: a drawing on one side, its words, its Bloob, on the other (FUTURE.md 6az; the owner's yes to them
 * drawn, Dec 27). Their shape, their ink, and the glide from one to the other, for whatever has such a paper and no maker's name on it: a post
 * (lib/twosides.js), the page a link opens (lib/linksides.js) and the Post sheet's picture (lib/postsheet.js).
 * What they look like is styles.css's (TWO TABS).
 *
 *   SkriblPaperTabs.cut(tabs, deep) each `.mode-side` in `tabs` as wide as the wider word asks, and its shape cut to it; `deep`: how wide the paper's own
 *                                   line is, in px, where that is more than the tabs' (light paper on the link page)
 *   SkriblPaperTabs.ink([r, g, b])  the word's colour on that paper
 *   SkriblPaperTabs.glide(o, from, to, done) -> end()   from side `from` (0, 1) to side `to`; `end()` lands it now, null where it has landed
 *       o.tabs, o.frame       the tabs, and the paper they stand on
 *       o.sides               [the drawing's layer, the words'], each over the whole of the paper
 *       o.along               what belongs to the drawing outside the paper (Flip's pages): it goes as the drawing goes, fading
 *       o.still               no motion is wanted
 */
(function (global) {
  'use strict';
  var doc = global.document, MS = 480, STEPS = 30, SLATE = [31, 27, 46];

  function lin(c) { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }
  function lum(c) { return 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]); }
  function ratio(a, b) { return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05); }
  // The word's ink for a ground: the measure is WCAG's contrast, as painted. `slate`: the ink where it reads (the one tab's is another).
  function ink(fill, slate) {
    var L = lum(fill), s = slate || SLATE;
    if (ratio(L, lum(s)) >= 7) return 'rgb(' + s.join(', ') + ')';
    return ratio(L, 0) >= ratio(L, 1) ? 'rgb(0, 0, 0)' : 'rgb(255, 255, 255)';
  }

  // A tab w by h: a foot that flares into the paper's edge, a side leaning a little, a round shoulder.
  function shape(w, h) {
    var f = h * .36, s = h * .1, r = h * .4, n = function (v) { return +v.toFixed(2); };
    return 'M0 ' + n(h) + 'C' + [f * .62, h, f, h - f * .3, f + s * .3, h - f].map(n).join(' ') + 'L' + n(f + s * .85) + ' ' + n(r) +
      'C' + [f + s + r * .12, r * .36, f + s + r * .45, 0, f + s + r, 0].map(n).join(' ') + 'H' + n(w - f - s - r) +
      'C' + [w - f - s - r * .45, 0, w - f - s - r * .12, r * .36, w - f - s * .85, r].map(n).join(' ') + 'L' + n(w - f - s * .3) + ' ' + n(h - f) +
      'C' + [w - f, h - f * .3, w - f * .62, h, w, h].map(n).join(' ');
  }
  // The two themselves: in a glide the paper's own tab is in there as well, on its way, in the same clothes.
  function both(tabs) { return [].slice.call(tabs.querySelectorAll(':scope > .mode-side')); }
  // EACH LINE IS ONE ROW OF THE SCREEN'S OWN PIXELS, as the paper's edge is (Dec 27: laid on the shape's own top it lay half on one row and half on
  // the next, a soft line over a crisp one). So the shape goes down half a line: its top line is the tab's first row, and its foot lands in the
  // middle of the paper's edge line, which lies just inside the paper. The one you are on is laid over that line, so nothing stands
  // between it and its paper; the other ends above it.
  function cut(tabs, deep) {
    var pair = both(tabs);
    pair.forEach(function (b) { b.style.width = ''; });
    // (As laid out: a sheet on its way up is drawn a little small.)
    var k = tabs.getBoundingClientRect().height / tabs.offsetHeight || 1;
    var w = Math.ceil(Math.max.apply(null, pair.map(function (b) { return b.getBoundingClientRect().width; })) / k - 0.01);
    if (!w) return;
    pair.forEach(function (b) {
      b.style.width = w + 'px';
      var h = b.offsetHeight, v = b.querySelector('svg'), at = function (q) { return v.querySelector(q); };
      var e = parseFloat(global.getComputedStyle(at('.ms-line')).strokeWidth) || 1, d = shape(w, h), half = 'translate(0 ' + e / 2 + ')';
      v.setAttribute('viewBox', '0 0 ' + w + ' ' + h); v.setAttribute('width', w); v.setAttribute('height', h);
      at('.ms-body').setAttribute('d', d + 'Z');
      // (Over the paper's own edge and a little more: laid just on it, an iPhone's engine left a sixth of the line showing across the foot, now and then.)
      at('.ms-join').setAttribute('d', d + 'V' + (h + Math.max(e, deep || 0)) + 'H0Z'); at('.ms-join').setAttribute('transform', half);
      at('.ms-line').setAttribute('d', d); at('.ms-line').setAttribute('transform', half);
      at('.ms-light').setAttribute('d', 'M' + h * .75 + ' ' + (Math.round(1.1 / e) + .5) * e + 'H' + (w - h * .75));
      at('.ms-foot').setAttribute('d', 'M0 ' + (h - e / 2) + 'H' + w);
    });
  }

  function el(cls, into, html) { var e = doc.createElement('div'); e.className = cls; e.innerHTML = html; into.appendChild(e); return e; }
  // As a thing let go on a smooth table comes to rest: off at once, a long soft landing, no bounce.
  function settle(x) { return (1 - (1 + 7.5 * x) * Math.exp(-7.5 * x)) / (1 - 8.5 * Math.exp(-7.5)); }
  /* GLIDE (the owner's pick of six ways): the paper's OWN TAB slides along its edge to the word that was pressed, the letters
   * turning to ink exactly where it passes, and the drawing moves aside with it. Nothing is covered and nothing is undone.
   * Every piece of it is one animation from the same first frame, so a late phone starts late and does not jump; with no
   * motion wanted it is simply the other side. */
  function glide(o, from, to, done) {
    var pair = both(o.tabs), w = pair[0].offsetWidth, at = pair.map(function (b) { return b.offsetLeft; }), way = to ? -1 : 1;
    var layer = o.sides[0], words = o.sides[1], along = o.along || [];
    if (o.still || !words.animate || !w) { done(); return null; }
    [layer].concat(along).forEach(function (c) { c.style.visibility = ''; });
    // The paper's own tab, on its way: its letters stay where they are, and are ink only inside it.
    var m = el('mode-move', o.tabs, '<span class="mode-side on" style="width:' + w + 'px"></span><div class="mode-lens"><div class="mode-said">' +
      pair.map(function (b, i) { return '<span class="mode-side on" style="left:' + at[i] + 'px;width:' + w + 'px"><span>' + b.lastElementChild.textContent + '</span></span>'; }).join('') + '</div></div>');
    m.setAttribute('aria-hidden', 'true'); m.style.width = w + 'px';
    m.firstChild.appendChild(pair[from].querySelector('svg').cloneNode(true));
    pair.forEach(function (b, i) { b.classList.remove('on'); b.setAttribute('aria-pressed', String(i === to)); });
    // (A drawing magnified reaches past its paper: it goes as far as takes it all off.)
    var f = o.frame.getBoundingClientRect(), l = layer.getBoundingClientRect(), far = Math.max(f.width, l.right - f.left) + f.width * .04;
    function go(e, fr) {
      var list = [];
      for (var i = 0; i <= STEPS; i++) list.push(fr(settle(i / STEPS)));
      return e.animate(list, { duration: MS, easing: 'linear', fill: 'both' });
    }
    function tab(e) { return at[from] + (at[to] - at[from]) * e; }
    function px(v) { return v.toFixed(2) + 'px 0'; }
    var out = to ? layer : words, into = to ? words : layer, dOut = out === words ? f.width * 1.04 : far, dIn = into === words ? f.width * 1.04 : far;
    var runs = [
      go(m, function (e) { return { transform: 'translateX(' + tab(e).toFixed(2) + 'px)' }; }),
      go(m.querySelector('.mode-said'), function (e) { return { transform: 'translateX(' + (-tab(e)).toFixed(2) + 'px)' }; }),
      // (The lilac one under it comes as it leaves and goes as it lands: two shapes laid edge on edge show a hairline round them.)
      go(pair[from].querySelector('svg'), function (e) { return { opacity: Math.min(1, e * 12).toFixed(3) }; }),
      go(pair[to].querySelector('svg'), function (e) { return { opacity: Math.min(1, (1 - e) * 12).toFixed(3) }; }),
      go(out, function (e) { return { translate: px(way * e * dOut) }; }),
      go(into, function (e) { return { translate: px(-way * (1 - e) * dIn) }; })
    ];
    // What stands on the drawing goes with it (Keep drawing, the magnifier's card): it blinked out where it stood, over a drawing already leaving.
    [].forEach.call(o.frame.children, function (c) {
      if (c !== words && c !== layer && c.getClientRects().length) runs.push(go(c, function (e) { return { translate: px(to ? way * e * far : -way * (1 - e) * far) }; }));
    });
    // ...and so does what is its own outside the frame, fading, since there is no edge there for it to go behind.
    along.forEach(function (c) {
      if (c.getClientRects().length) runs.push(go(c, function (e) { var q = to ? e : 1 - e; return { translate: px((to ? way : -way) * q * f.width * 1.04), opacity: Math.max(0, 1 - q * 1.5).toFixed(3) }; }));
    });
    var ended = false;
    function end() { if (ended) return; ended = true; global.clearTimeout(late); done(); runs.forEach(function (a) { a.cancel(); }); m.remove(); }
    var late = global.setTimeout(end, MS + 500);      // (a page put away in the middle hears of no end)
    runs[5].onfinish = end;
    return end;
  }
  // Which of the two is up, once it has landed.
  function set(tabs, k) { both(tabs).forEach(function (b, i) { b.classList.toggle('on', i === k); b.setAttribute('aria-pressed', String(i === k)); }); }

  global.SkriblPaperTabs = { cut: cut, ink: ink, glide: glide, set: set };
})(window);
