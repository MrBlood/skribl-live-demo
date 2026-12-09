/* A DRAWING HANDED TO A HOST'S PAGE (skribl/posttarget.py; lib/posttarget.js:
 * Add to a post, from Skribl's own editor pages where a host's people post).
 *
 * The editor puts the drawing and its picture here, in this browser, and goes
 * to the host's page that adds a drawing to a post; that page takes it, once
 * (SkriblHandoff.take, on the same origin). It never goes through a server,
 * is gone once taken, and is not taken a day later. IndexedDB, not
 * sessionStorage: a drawing with a photo or a song is past sessionStorage's
 * few megabytes, and a tab's own storage would not follow a person who opens
 * the host's page from the Home Screen.
 *
 *   SkriblHandoff.put(payload, preview) -> Promise
 *   SkriblHandoff.take()                -> Promise<{payload, preview} | null>
 */
(function (global) {
  'use strict';
  var DB = 'skribl-handoff', STORE = 'handed', KEY = 'drawing', DAY = 24 * 3600 * 1000;

  function open() {
    return new Promise(function (ok, no) {
      var idb = global.indexedDB;
      if (!idb) { no(new Error('no IndexedDB')); return; }
      var r = idb.open(DB, 1);
      r.onupgradeneeded = function () { r.result.createObjectStore(STORE); };
      r.onsuccess = function () { ok(r.result); };
      r.onerror = function () { no(r.error); };
    });
  }

  function put(payload, preview) {
    return open().then(function (db) {
      return new Promise(function (ok, no) {
        var t = db.transaction(STORE, 'readwrite');
        t.objectStore(STORE).put({ payload: payload, preview: typeof preview === 'string' ? preview : '', at: Date.now() }, KEY);
        t.oncomplete = function () { db.close(); ok(); };
        t.onerror = t.onabort = function () { db.close(); no(t.error); };
      });
    });
  }

  function take() {
    return open().then(function (db) {
      return new Promise(function (ok, no) {
        var t = db.transaction(STORE, 'readwrite'), st = t.objectStore(STORE), got = null;
        var g = st.get(KEY);
        g.onsuccess = function () { got = g.result || null; st.delete(KEY); };
        t.oncomplete = function () {
          db.close();
          ok(got && got.payload && Date.now() - (got.at || 0) < DAY ? { payload: got.payload, preview: got.preview || '' } : null);
        };
        t.onerror = t.onabort = function () { db.close(); no(t.error); };
      });
    });
  }

  global.SkriblHandoff = { put: put, take: take };
})(window);
