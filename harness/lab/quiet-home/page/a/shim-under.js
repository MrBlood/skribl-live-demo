/* Inside the pictured phone: Blooby's own page, with its answers beside it and nobody to ask. */
(function () {
  var FILES = {"/api/skribls/C2ZQpxIchIM": "a/c2zqpxichim-01d1851c.json", "/api/skribls/ST76GCPy9dk": "a/st76gcpy9dk-2a2c0ee1.json", "/api/skribls/bNprdr_KcKk": "a/bnprdr-kckk-dfe9f4a2.json", "/api/skribls/onwXr7qqUEA": "a/onwxr7qquea-82d923a6.json", "/api/skribls/egnkOQ1mel0": "a/egnkoq1mel0-0935cfe7.json", "/api/skribls/fOfr-ER6UPY": "a/fofr-er6upy-b4e42f8e.json", "/api/skribls/VtqJ3Py4BOw": "a/vtqj3py4bow-1b897c08.json", "/api/skribls/zzdqTl89WOA": "a/zzdqtl89woa-d82bec6d.json", "/api/skribls/W3NKq4T_0fA": "a/w3nkq4t-0fa-c7a467f6.json", "/api/skribls/Kkg9n2qw3r4": "a/kkg9n2qw3r4-a050ba73.json"}, NAME = "under", O = {}, d = document, R = d.documentElement; try { O = JSON.parse(window.name || '{}') || {}; } catch (e) { O = {}; }
  window.PHONE = O;
  // (Which of the quiet ones this is: quietcard.js.)
  window.QUIET = "under";
  if (innerWidth < 700) try { Object.defineProperty(navigator, 'standalone', { value: true, configurable: true }); } catch (e) {}
  try { sessionStorage.setItem('blooby.splash.launch', '1'); localStorage.setItem('blooby.splash.v1', '1'); localStorage.setItem('skribl.hello.v1', '1'); localStorage.setItem('blooby.tvTip', '1'); if (NAME === 'meet') localStorage.removeItem('blooby.nameTip'); else localStorage.setItem('blooby.nameTip', '1'); } catch (e) {}
  function light() { R.setAttribute('data-theme', O.dark ? 'dark' : 'light'); } light(); d.addEventListener('DOMContentLoaded', light);
  new MutationObserver(function () { if (R.getAttribute('data-theme') !== (O.dark ? 'dark' : 'light')) light(); }).observe(R, { attributes: true, attributeFilter: ['data-theme'] });
  // (Full screen is the phone's own screen here, as it is in the app: never the computer's.)
  ['requestFullscreen', 'webkitRequestFullscreen'].forEach(function (k) { try { delete Element.prototype[k]; } catch (e) {} });
  function open(j) {
    var q = j && (j.skribl || j); ((q && q.frames) || []).forEach(function (f) {
      if (!f._s) return; var out = []; f._s.forEach(function (l) { var x = 0, y = 0, s = 0, t = 0, v = l[1]; for (var i = 0; i < v.length; i += 4) { x += v[i]; y += v[i + 1]; s += v[i + 2]; t += v[i + 3]; var p = { x: x / 10, y: y / 10, size: s / 100, t: t }; for (var k in l[0]) if (!i || k === 'color') p[k] = l[0][k]; if (!i) p.start = true; out.push(p); } }); f.strokes = out; delete f._s; }); return j; }
  var ask = window.fetch.bind(window), kept = {};
  window.fetch = function (u, o) {
    var a = d.createElement('a'); a.href = typeof u === 'string' ? u : u.url; var k = a.pathname, f = FILES[k + a.search] || FILES[k]; var s = String(typeof u === 'string' ? u : u.url);
    if (!f && /^(data|blob):/.test(s)) return ask(u, o);
    if (o && o.method && !/^get$/i.test(o.method)) return Promise.resolve(new Response(JSON.stringify({ ok: true }), { status: 200, headers: { 'Content-Type': 'application/json' } }));
    if (!f && /(^|\/)a\/[^/]+$/.test(s)) return ask(u, o);
    if (!f) return Promise.resolve(new Response('{}', { status: 404, headers: { 'Content-Type': 'application/json' } }));
    if (!/\.json$/.test(f)) return ask(f);
    return ask(f).then(function (r) { if (!r.ok) return r; return r.json().then(function (j) { return new Response(JSON.stringify(open(j)), { status: 200, headers: { 'Content-Type': 'application/json' } }); }); });
  };
  try { ServiceWorkerContainer.prototype.register = function () { return new Promise(function () {}); }; } catch (e) {}
  try { navigator.sendBeacon = function () { return true; }; } catch (e) {}
  // Nothing in the picture leads out of it.
  d.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('a[href]'); if (a) { e.preventDefault(); tell({ link: a.getAttribute('href') }); } }, true);
  d.addEventListener('submit', function (e) { e.preventDefault(); }, true);
  function tell(m) { m.from = NAME; try { parent.postMessage(m, '*'); } catch (e) {} } window.PHONE.tell = tell;
  window.addEventListener('error', function (e) { tell({ error: String(e.message).slice(0, 200) }); }); window.addEventListener('unhandledrejection', function (e) { tell({ error: 'promise ' + String(e.reason && e.reason.message || e.reason).slice(0, 200) }); });
  if (O.always) d.addEventListener('DOMContentLoaded', function () { [].forEach.call(d.querySelectorAll('.skribl-name'), function (e) { e.setAttribute('data-always', ''); }); });
  // Another hand for somebody who has not signed.
  function hand(n) { var c = d.querySelector('.post-card[data-handle="sam"] .skribl-name'); if (c && c._two) c.dispatchEvent(new CustomEvent('skribl:name', { detail: O.sam })); else if ((n || 0) < 60) setTimeout(function () { hand((n || 0) + 1); }, 100); }
  if (O.sam) window.addEventListener('load', function () { hand(0); });
  function pane() { return [d.scrollingElement].concat([].slice.call(d.querySelectorAll('main, .frame, .app-scroll, body, [data-frame]'))).filter(function (e) { return e && e.scrollHeight > e.clientHeight + 80 && /auto|scroll/.test(getComputedStyle(e).overflowY); })[0] || d.scrollingElement; }
  window.addEventListener('load', function () { tell({ up: 1 }); });
  window.addEventListener('message', function (m) {
    var v = m.data || {}; if (v.dark !== undefined) { O.dark = v.dark; light(); }
    if (v.at !== undefined) pane().scrollTop = v.at;
    if (v.ask) tell({ at: pane().scrollTop });
    if (v.play !== undefined) { var c = d.querySelectorAll('.post-card .skribl-inline[data-skribl-id]')[v.play], p0 = c && c._skriblInline; if (p0) { c.scrollIntoView({ block: 'center', behavior: 'instant' }); p0.play(); setTimeout(function () { p0.seek(p0.state().totalMs * v.f); p0.play(); setTimeout(function () { p0.pause(); tell({ held: 1 }); }, 300); }, 1600); } }
    if (v.hush) [].forEach.call(d.querySelectorAll('.skribl-inline'), function (e) { var p = e._skriblInline; if (p && p.state().state === 'playing') p.pause(); });
  });
  // The name signed on the page is yours in every picture.
  function wear(n) {
    var left = 0; [].forEach.call(d.querySelectorAll('.skribl-name[data-mine]'), function (e) { if (e._worn === O.sig) return; if (!e._two) { left++; return; } e._worn = O.sig; e.dispatchEvent(new CustomEvent('skribl:name', { detail: Object.assign({ still: 1 }, O.sig) })); });
    if (!n && window.SocialSign && window.SocialSign.show) window.SocialSign.show(O.sig); if (left && (n || 0) < 60) setTimeout(function () { wear((n || 0) + 1); }, 100);
  }
  d.addEventListener('social:signed', function (e) { O.sig = { d: e.detail.d, box: e.detail.box, wide: e.detail.wide, high: e.detail.high, own: e.detail.own }; tell({ sig: O.sig }); });
})();
