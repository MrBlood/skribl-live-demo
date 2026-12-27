/* THE PAD'S FILES, HERE BEFORE THE PAD IS ASKED FOR (the owner's idea, Dec 26:
 * "Can it be loading that when splash is running?"). For a page that comes
 * before the Pad and has a quiet moment: the Skribl site's, while its app's
 * splash plays (social/static/compose.js bringPad).
 *
 * A WORKER'S SCRIPT, never a page's: it has a thread of its own, so what moves
 * on the page meanwhile moves as it did. On the page itself the same work took
 * a third of a second of a slow phone, and the splash dropped frames for it.
 *
 *   var w = new Worker(<this file>);
 *   w.postMessage({ list: <GET /skribl-pad/files, as it came>, app: true });
 *   w.postMessage('stop');            the Pad is open: it asks for the rest itself
 *   w.onmessage                       'whole' once every one of them is here,
 *                                     else 'not' (stopped, or one did not come)
 *
 * WHERE THEY ARE PUT IS WHERE THE PAD WILL LOOK, and that is not one place:
 *   - a browser's tab (`app` false): fetched, and the browser's own cache has them;
 *   - the Home Screen app (`app` true), where Skribl's service worker stands
 *     behind the Pad (sw.js): in that worker's own store of files, by its rules
 *     (only what the server vouches for by its hash; an older copy goes once no
 *     page kept there names it). THE BROWSER'S CACHE WILL NOT DO THERE ON AN
 *     iPHONE: WebKit keeps apart what was fetched for a page with a worker behind
 *     it, for one with none, and by a worker itself, and lends none of it to
 *     another (asked of its engine, Dec 26: every file fetched quietly was asked
 *     of the server again as the Pad opened).
 *
 * A DOZEN AT A TIME, last in the browser's queue: what somebody does next waits
 * behind a few small files and not a hundred. Nothing of them runs here. */
(function (self) {
  'use strict';
  var FILES = 'skribl-files-v1', PAGES = 'skribl-pages-v1';   // sw.js FILE_CACHE, PAGE_CACHE
  var left = null;

  function get(url) {
    return self.fetch(url, { credentials: 'same-origin', priority: 'low' }).then(function (r) {
      if (!r.ok) throw r.status;
      return r;
    });
  }
  function lanes(one) {
    function next() { return left && left.length ? one(left.shift()).then(next) : null; }
    var all = [];
    while (all.length < 12) all.push(next());
    return Promise.all(all);
  }
  /* What a page kept for no signal still names (sw.js wanted, the same reading). */
  function named() {
    return self.caches.open(PAGES).then(function (c) {
      return c.keys().then(function (ks) {
        return Promise.all(ks.map(function (k) { return c.match(k).then(function (r) { return r ? r.text() : ''; }); }));
      });
    }).then(function (pages) { return pages.join('\n'); });
  }
  function kept(list) {
    return self.caches.open(FILES).then(function (c) {
      return c.keys().then(function (ks) {
        var had = ks.map(function (k) { var u = new URL(k.url); return u.pathname + u.search; });
        left = list.filter(function (u) { return had.indexOf(u) < 0; });
        return lanes(function (u) {
          return get(u).then(function (r) {
            if (!/\bimmutable\b/.test(r.headers.get('Cache-Control') || '')) throw u;   // not the file its address says
            return c.put(u, r);
          });
        }).then(function () { return left ? named() : null; }).then(function (names) {
          if (names === null) return;
          var now = {};
          list.forEach(function (u) { now[u.split('?')[0]] = u; });
          return Promise.all(had.filter(function (u) {
            var path = u.split('?')[0];
            return now[path] && now[path] !== u && names.indexOf(u) < 0;
          }).map(function (u) { return c.delete(u); }));
        });
      });
    });
  }

  self.onmessage = function (e) {
    if (e.data === 'stop') { left = null; return; }
    var list = String(e.data.list).split('\n');
    left = list.slice();
    (e.data.app ? kept(list) : lanes(function (u) { return get(u).then(function (r) { return r.arrayBuffer(); }); }))   // (read to its end, so it is kept whole)
      .then(function () { self.postMessage(left ? 'whole' : 'not'); }, function () { self.postMessage('not'); });
  };
})(self);
