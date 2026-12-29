
(function () {
  var root = document.documentElement;
  try {
    var fit = window.SkriblChromeFit, sizes = window.SkriblCanvasSizes;
    var note = (fit && fit.noted) ? fit.noted('pad') : null;
    var num = function (v) { return parseFloat(v) || 0; };
    var water = false;
    try { water = !note && !/[?&]draft=/.test(location.search) && localStorage.getItem('skribl_brush') === 'watercolor'; } catch (e) { /* the theme's ground */ }
    var paper = function (el, lit) {
      if (!water || !lit) return;
      el.style.backgroundColor = '#f6f2ea';
      lit.style.transition = 'none';
      lit.classList.add('light-bg');
      void getComputedStyle(lit).boxShadow;
      lit.style.transition = '';
    };
    var quiet = function (id) {
      var hint = document.getElementById(id);
      if (!hint) return;
      hint.style.transition = 'none';
      hint.classList.add('hidden');
      void getComputedStyle(hint).opacity;
      hint.style.transition = '';
    };

    var area = document.querySelector('.canvas-area'), wrap = document.querySelector('.canvas-wrap'), canvas = document.getElementById('canvas');
    if (!area || !wrap || !canvas) return;
    if (document.body.classList.contains('player-mode') || /^#skribl=/.test(location.hash)) return;
    if (note && note.ink) quiet('canvasEmptyHint');
    paper(wrap, wrap);
    var W = 0, H = 0;
    if (note) { W = note.w; H = note.h; }
    else {
      var d = sizes ? sizes.DEFAULT : null;
      if (fit && fit.startShape && fit.roomOf) { var room = fit.roomOf(area); d = fit.startShape(room.col, room.row, room.h) || d; }
      
      
      if (d) { W = d.w; H = d.h; }
    }
    if (!W || !H) return;
    if (fit && fit.span) fit.span(area);
    wrap.style.height = '0px';
    var r = area.getBoundingClientRect(), acs = getComputedStyle(area);
    var aw = Math.max(1, r.width - num(acs.paddingLeft) - num(acs.paddingRight));
    var ah = Math.max(1, r.height - num(acs.paddingTop) - num(acs.paddingBottom));
    var s = Math.min(aw / W, ah / H), w = Math.round(W * s), hh = Math.round(H * s);
    wrap.style.width = w + 'px'; wrap.style.height = hh + 'px';
    canvas.style.width = w + 'px'; canvas.style.height = hh + 'px'; canvas.style.minHeight = '0';
    if (fit && fit.whole) fit.whole(wrap);      
    if (fit && fit.tabs) fit.tabs(wrap, area);

  } catch (e) {
    if (window.console) console.warn('[skribl] the early fit did not run:', e);
  } finally {
    root.classList.add('skribl-fit');
  }
})();
