/* A blank paper: something is drawn, then what it does while it is touched, and then it is touched. */
(function () {
  var O = {}, $ = function (i) { return document.getElementById(i); }, box = $('paper'), c = $('c'), x, W = 370, H = 330, col = '#1f1b2e', step = 1, base = [], touch = [], gone = [], order = [], cur = null, away = false, on = null;
  try { O = JSON.parse(window.name || '{}') || {}; } catch (e) { O = {}; }
  function tell(m) { try { parent.postMessage(m, '*'); } catch (e) { /* (nobody there) */ } }
  function light() { document.documentElement.setAttribute('data-theme', O.dark ? 'dark' : 'light'); } light();
  var dpr = Math.min(3, window.devicePixelRatio || 1); c.width = W * dpr; c.height = H * dpr; x = c.getContext('2d');
  function line(l) { x.strokeStyle = x.fillStyle = l[0]; x.lineCap = x.lineJoin = 'round'; x.beginPath(); x.arc(l[1], l[2], l[3] / 2, 0, 7); x.fill(); for (var i = 4; i < l.length; i += 3) { x.lineWidth = l[i + 2]; x.beginPath(); x.moveTo(l[i - 3], l[i - 2]); x.lineTo(l[i] + .01, l[i + 1]); x.stroke(); } }
  function paint() { x.setTransform(dpr, 0, 0, dpr, 0, 0); x.fillStyle = '#f6f2ea'; x.fillRect(0, 0, W, H); base.forEach(function (l, i) { if (step !== 2 || gone.indexOf(i) < 0) line(l); }); if (step === 2) touch.forEach(line); if (cur) line(cur); }
  function show() {
    $('say').textContent = step === 1 ? 'Draw something.' : step === 2 ? (away ? 'Rub over a line, and it goes.' : 'Now draw what it does.') : 'Keep a finger on it.';
    $('tools').hidden = step === 3; $('after').hidden = step !== 3; $('next').hidden = step === 3; $('away').hidden = step !== 2; $('away').setAttribute('aria-pressed', away);
    $('next').textContent = step === 1 ? 'Now, what does it do?' : 'Try it'; $('next').disabled = step === 1 ? !base.length : !(touch.length || gone.length); $('undo').disabled = !(step === 1 ? base.length : order.length);
    document.querySelectorAll('.dot').forEach(function (b) { b.setAttribute('aria-pressed', !away && b.getAttribute('data-c') === col); }); box.style.cursor = step === 3 ? 'pointer' : 'crosshair'; paint();
  }
  function at(e) { var r = box.getBoundingClientRect(); return [(e.clientX - r.left) * W / r.width, (e.clientY - r.top) * H / r.height]; }
  var id = null, px, py, pt, w;
  function rub(p) { base.forEach(function (l, i) { if (gone.indexOf(i) >= 0) return; for (var k = 1; k < l.length; k += 3) if (Math.hypot(l[k] - p[0], l[k + 1] - p[1]) < 13) { gone.push(i); order.push('gone'); return; } }); }
  box.addEventListener('pointerdown', function (e) {
    if (step === 3 || id !== null || e.button > 0) return; e.preventDefault(); id = e.pointerId; try { box.setPointerCapture(id); } catch (_) { /* (a pen that is gone already) */ }
    var p = at(e); if (away) { rub(p); return show(); } px = p[0]; py = p[1]; pt = e.timeStamp; w = 6.5; cur = [col, px, py, w]; paint();
  });
  box.addEventListener('pointermove', function (e) {
    if (e.pointerId !== id) return; var all = e.getCoalescedEvents ? e.getCoalescedEvents() : [e]; if (!all.length) all = [e];
    all.forEach(function (q) { var p = at(q), d = Math.hypot(p[0] - px, p[1] - py); if (away) return rub(p); if (d < 1.6) return; var v = d / Math.max(1, q.timeStamp - pt); w += (Math.max(3.4, 8.2 - 2.6 * v) - w) * .22; px += (p[0] - px) * .72; py += (p[1] - py) * .72; pt = q.timeStamp; cur.push(+px.toFixed(1), +py.toFixed(1), +w.toFixed(2)); });
    if (away) show(); else paint();
  });
  function up(e) { if (e.pointerId !== id) return; id = null; if (cur) { if (step === 1) base.push(cur); else { touch.push(cur); order.push('line'); } cur = null; } show(); }
  box.addEventListener('pointerup', up); box.addEventListener('pointercancel', up); box.addEventListener('contextmenu', function (e) { e.preventDefault(); });
  document.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.dataset.c) { col = b.dataset.c; away = false; }
    else if (b.id === 'away') away = !away;
    else if (b.id === 'undo') { if (step === 1) base.pop(); else if (order.pop() === 'gone') gone.pop(); else touch.pop(); }
    else if (b.id === 'next') { if (step === 1) { step = 2; if (col === '#1f1b2e') col = '#7c5cff'; } else try_(); }
    else if (b.id === 'more') { step = 2; off(); }
    else if (b.id === 'over') { step = 1; base = []; touch = []; gone = []; order = []; col = '#1f1b2e'; away = false; off(); }
    show();
  });
  function off() { if (on) { on.box.remove(); on = null; } }
  // (What goes, goes as the first of the new lines comes.)
  function try_() {
    step = 3; away = false; var host = document.createElement('div'); host.style.cssText = 'position:absolute;inset:0'; box.appendChild(host);
    x.setTransform(dpr, 0, 0, dpr, 0, 0); var all = touch.length ? touch : [['#f6f2ea', -50, -50, 1, -50, -49, 1]], long = all.reduce(function (t, l) { return t + l.length; }, 0);
    on = TouchOn(host, { w: W, h: H, ground: '#f6f2ea', base: base, touch: all, goes: gone.length ? [gone.slice()] : null, T: Math.max(700, Math.min(3600, 380 + long * 3.1)) }, { how: function () { return O.how || 'goes'; }, ready: function () { return true; }, held: function (v) { tell({ held: v }); }, z: 2 }); on.box = host;
    paint(); setTimeout(function () { if (on && step === 3) on.peek(); }, 500);
  }
  addEventListener('message', function (m) { if (!m.data) return; if (m.data.how) O.how = m.data.how; if (m.data.dark !== undefined) { O.dark = m.data.dark; light(); } });
  addEventListener('error', function (e) { tell({ error: String(e.message).slice(0, 200) }); });
  show(); tell({ ready: 1 });
})();
