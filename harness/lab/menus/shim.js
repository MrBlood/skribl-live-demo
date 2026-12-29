/* Inside the pictured phone: Blooby's own page, with its answers beside it and nobody to ask. */
(function () {
  var FILES = __FILES__, GO = __GO__, NAME = __NAME__, O = {}, d = document, R = d.documentElement;
  try { O = JSON.parse(window.name || '{}') || {}; } catch (e) { O = {}; }
  if (/[?&]dark/.test(location.search)) O.dark = 1;
  window.PHONE = O;
  function tell(m) { m.from = NAME; try { parent.postMessage(m, '*'); } catch (e) {} } O.tell = tell;
  window.addEventListener('error', function (e) { tell({ error: String(e.message).slice(0, 200) }); }); window.addEventListener('unhandledrejection', function (e) { tell({ error: 'promise ' + String(e.reason && e.reason.message || e.reason).slice(0, 200) }); });
  try { Object.defineProperty(navigator, 'standalone', { value: true, configurable: true }); } catch (e) {}
  try { localStorage.setItem('skribl_theme_v1', O.dark ? 'dark' : 'light'); sessionStorage.setItem('blooby.splash.launch', '1'); localStorage.setItem('blooby.splash.v1', '1'); localStorage.setItem('skribl.hello.v1', '1'); localStorage.setItem('skribl_hints_off_v1', '1'); localStorage.setItem('blooby.tvTip', '1'); localStorage.setItem('blooby.nameTip', '1'); ['skribl_autosave_v1', 'skribl_drafts_v1'].forEach(function (k) { localStorage.removeItem(k); }); } catch (e) {}
  function light() { R.setAttribute('data-theme', O.dark ? 'dark' : 'light'); } light(); d.addEventListener('DOMContentLoaded', light);
  // The page's own switch (Settings' Theme) turns the light for all of it.
  function dark(k) { if (!!O.dark === !!k) return; O.dark = k ? 1 : 0; try { window.name = JSON.stringify(O, function (n, v) { return typeof v === 'function' ? undefined : v; }); localStorage.setItem('skribl_theme_v1', k ? 'dark' : 'light'); } catch (e) {} light(); if (window.SkriblTheme && window.SkriblTheme.mode() !== (k ? 'dark' : 'light')) window.SkriblTheme.set(k ? 'dark' : 'light'); }
  window.addEventListener('message', function (e) { if (e.data && 'dark' in e.data) dark(e.data.dark); });
  new MutationObserver(function () { var t = R.getAttribute('data-theme'); if (!t) return light(); if ((t === 'dark') !== !!O.dark) { O.dark = t === 'dark' ? 1 : 0; try { window.name = JSON.stringify(O, function (n, v) { return typeof v === 'function' ? undefined : v; }); } catch (e) {} tell({ dark: O.dark }); } }).observe(R, { attributes: true, attributeFilter: ['data-theme'] });
  ['requestFullscreen', 'webkitRequestFullscreen'].forEach(function (k) { try { delete Element.prototype[k]; } catch (e) {} });
  var ask = window.fetch.bind(window);
  window.fetch = function (u, o) {
    var s = String(typeof u === 'string' ? u : u.url), a = d.createElement('a'); a.href = s; var k = a.pathname, f = FILES[k + a.search] || FILES[k];
    if (/^(data|blob):/.test(s)) return ask(u, o);
    var pa = /\/papers\/([a-z0-9-]+\.(?:webp|json))$/.exec(k); if (pa && FILES['/static/skribl/papers/' + pa[1]]) return ask(FILES['/static/skribl/papers/' + pa[1]]);
    if (f) return ask(f);
    if (/(^|\/)a\/[^?]+$/.test(s.split('?')[0])) return ask(u, o);
    if (o && o.method && !/^get$/i.test(o.method)) return Promise.resolve(new Response(JSON.stringify({ ok: true }), { status: 200, headers: { 'Content-Type': 'application/json' } }));
    return Promise.resolve(new Response('{}', { status: 404, headers: { 'Content-Type': 'application/json' } }));
  };
  try { ServiceWorkerContainer.prototype.register = function () { return new Promise(function () {}); }; } catch (e) {}
  try { navigator.sendBeacon = function () { return true; }; } catch (e) {}
  // A row that opens a place opens its picture; anything else says where it would have gone.
  d.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]'); if (!a) return; e.preventDefault(); e.stopImmediatePropagation();
    var to = GO[(a.getAttribute('href') || '').split('#')[0]]; if (to) { tell({ go: to }); location.href = to; } else tell({ link: (a.textContent || a.getAttribute('aria-label') || '').trim().slice(0, 40) });
  }, true);
  d.addEventListener('submit', function (e) { e.preventDefault(); var b = e.submitter; tell({ link: b ? b.textContent.trim().slice(0, 40) : 'that' }); }, true);
  window.addEventListener('load', function () { tell({ up: 1 }); });
})();
