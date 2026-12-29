
  (function () {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var mark = document.querySelector('.player-brand svg');
    if (!mark) return;
    var plan = [];
    mark.querySelectorAll('path').forEach(function (p) {
      var len = p.getTotalLength();
      p.style.strokeDasharray = len + ' ' + len;
      p.style.strokeDashoffset = len;
      plan.push({ p: p, len: len, dot: p.classList.contains('dot') });
    });
    function each(f) { plan.forEach(f); }
    function flush() { void document.body.getBoundingClientRect(); }
    function raf(f) { requestAnimationFrame(f); }
    function snap() { each(function (s) { s.p.style.strokeDashoffset = '0'; }); }
    function go() {
      each(function (s) { s.p.style.transition = 'none'; s.p.style.strokeDashoffset = s.len; });
      flush();
      var t = 250;
      each(function (s) {
        if (s.dot) t += 90;
        var dur = Math.max(30, s.len / 0.38);
        s.p.style.transition = 'stroke-dashoffset ' + Math.round(dur) + 'ms linear ' + Math.round(t) + 'ms';
        t += dur;
      });
      flush();
      snap();
    }
    var tries = 0;
    (function wv() {
      var r = mark.getBoundingClientRect();
      if (r.width > 0 && r.height > 0) raf(function () { raf(go); });
      else if (++tries > 900) snap();
      else raf(wv);
    })();
  })();
  