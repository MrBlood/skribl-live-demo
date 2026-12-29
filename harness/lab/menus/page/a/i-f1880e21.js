
(function () {
  var V = window.SKRIBL_VENDOR;
  V.bloobcss = "a/bloob-0030822a.css";
  V.bloob = "a/36f6bce1/lib/bloob.js";
  V.bloobwatch = "a/4a6c5141/lib/bloobwatch.js";
  V.bloobside = "a/c7143733/lib/bloobside.js";
  V.bloobhere = "a/547d0747/editor_bloob.js";
  var ALL = ['textlook', 'bloob', 'bloobwatch', 'bloobside', 'bloobhere'], coming = null, asked = '';
  function sheet() {
    return new Promise(function (ok, no) {
      var l = document.getElementById('bloobCss');
      if (l) l.remove();
      l = document.createElement('link');
      l.id = 'bloobCss'; l.rel = 'stylesheet'; l.href = V.bloobcss;
      l.onload = ok; l.onerror = function () { l.remove(); no(new Error('its look did not come')); };
      document.head.appendChild(l);
    });
  }
  function script(n) {
    return new Promise(function (ok, no) {
      var s = document.createElement('script');
      s.async = false; s.src = V[n];
      s.onload = ok; s.onerror = function () { s.remove(); no(new Error(n + ' did not come')); };
      document.head.appendChild(s);
    });
  }
  var read = new Promise(function (ok) { document.addEventListener('DOMContentLoaded', ok, { once: true }); });
  window.skriblLoadSides = function () {
    if (coming) return coming;
    coming = read.then(function () { return Promise.all([sheet()].concat(ALL.map(script))); }).then(function () {
      if (!window.SkriblSides) throw new Error('it came, and would not start');
      return window.SkriblSides;
    });
    coming.catch(function () { coming = null; });      // (asked for again by the next press)
    return coming;
  };
  window.skriblSide = function (to, itself) {
    asked = to;
    if (to !== 'bloob' && !window.SkriblSides) return Promise.resolve(true);      // (the drawing's side is up: nothing has been turned)
    var tab = document.querySelector('#sidePill [data-side="bloob"]'), slow = setTimeout(function () { if (tab) tab.setAttribute('aria-busy', 'true'); }, 200);
    var on = false, began = ['pointerdown', 'keydown'], go = function (e) { if (!(e.target.closest && e.target.closest('.side-pill'))) on = true; };
    if (!window.SkriblSides) began.forEach(function (k) { document.addEventListener(k, go, true); });
    function done() { clearTimeout(slow); if (tab) tab.removeAttribute('aria-busy'); began.forEach(function (k) { document.removeEventListener(k, go, true); }); }
    // (By itself it waits for the page to be up: what a page loads as it opens holds up all that comes after it.)
    var first = itself && document.readyState !== 'complete' ? new Promise(function (ok) { window.addEventListener('load', ok, { once: true }); }) : Promise.resolve();
    return first.then(window.skriblLoadSides).then(function (S) { done(); if (on) return false; S.turn(asked); return true; }, function (e) {
      done();
      console.error('[skribl] the words\' side did not come: ' + (e && e.message));
      if (!itself && !on && window.skriblSidesLate) window.skriblSidesLate();
      return false;
    });
  };
  window.addEventListener('load', function () {
    var come = function () {
      if (!window.fetch || coming) return;
      ['bloobcss'].concat(ALL).forEach(function (n) {
        fetch(V[n], { credentials: 'same-origin' }).then(function (r) { return r.arrayBuffer(); }).catch(function () { /* asked for again by a press */ });
      });
    };
    if (window.requestIdleCallback) window.requestIdleCallback(come, { timeout: 6000 }); else setTimeout(come, 2000);
  });
})();
