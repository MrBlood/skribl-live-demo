(function (t) {
  t.addEventListener('click', function (e) { var b = e.target.closest('.sd-tab'); if (b && !window.SkriblSideTabs) t.sdEarly = b; });
  document.addEventListener('DOMContentLoaded', function () {
    var s = getComputedStyle(t);
    if (window.SkriblSideTabs && (s.display === 'none' || s.position === 'fixed')) return;
    t.remove(); document.documentElement.classList.remove('side-tabs-on');
  });
})(document.getElementById('sideTabs'));