/* Inside the pictured phone: Blooby's own page, with its answers beside it and nobody to ask. */
(function () {
  var FILES = {"/api/skribls/0Yp2n2Se6kw": "a/0yp2n2se6kw-b8f3c649.json", "/api/skribls/MWNr-prEUXk": "a/mwnr-preuxk-ebe7b3f3.json", "/api/skribls/xHXSnl1aPMY": "a/xhxsnl1apmy-81ce0bcf.json", "/api/skribls/iw4nJ50rD4k": "a/iw4nj50rd4k-4a6f9d0c.json", "/api/skribls/upnEQNAJvIM": "a/upneqnajvim-340711c0.json", "/s/0Yp2n2Se6kw/bloob.json": "a/bloob-9ecde9a0.json", "/s/MWNr-prEUXk/bloob.json": "a/bloob-ecffd105.json", "/s/xHXSnl1aPMY/bloob.json": "a/bloob-1edc43c9.json", "/s/iw4nJ50rD4k/bloob.json": "a/bloob-a3c546aa.json", "/s/upnEQNAJvIM/bloob.json": "a/bloob-a565a706.json"}, NAME = "home", O = {}, d = document, R = d.documentElement; try { O = JSON.parse(window.name || '{}') || {}; } catch (e) { O = {}; }
  window.PHONE = O;
  try { Object.defineProperty(navigator, 'standalone', { value: true, configurable: true }); } catch (e) {}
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
    var a = d.createElement('a'); a.href = typeof u === 'string' ? u : u.url; var k = a.pathname, f = FILES[k + a.search] || FILES[k], s = String(typeof u === 'string' ? u : u.url);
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
  window.addEventListener('load', function () { tell({ up: 1 }); if (O.sig) wear(); });
  // The name signed on the page is yours in every picture.
  function wear(n) {
    var left = 0; [].forEach.call(d.querySelectorAll('.skribl-name[data-mine]'), function (e) { if (e._worn === O.sig) return; if (!e._two) { left++; return; } e._worn = O.sig; e.dispatchEvent(new CustomEvent('skribl:name', { detail: Object.assign({ still: 1 }, O.sig) })); });
    if (!n && window.SocialSign && window.SocialSign.show) window.SocialSign.show(O.sig); if (left && (n || 0) < 60) setTimeout(function () { wear((n || 0) + 1); }, 100);
  }
  d.addEventListener('social:signed', function (e) { O.sig = { d: e.detail.d, box: e.detail.box, wide: e.detail.wide, high: e.detail.high, own: e.detail.own }; tell({ sig: O.sig }); });
})();
