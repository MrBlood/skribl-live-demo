/* Draft media persistence — the bytes localStorage cannot hold.
 *
 * localStorage caps at ~5 MB per origin, which is why Pad's autosave stored
 * media METADATA only and Flip's dropped media on QuotaExceededError. Both
 * were honest about it (the amber "Saved without media" pill) — but honest
 * data loss is still data loss, and DESIGN-DIRECTION.md names durable drafts
 * as a prerequisite. IndexedDB has an origin quota in the hundreds of MB, so a
 * photo and an audio track fit without ceremony.
 *
 * DELIBERATELY TINY. Six verbs over one object store (put, get, del, keys, and
 * since Dec 25 has and delIf, below), promises throughout, no schema beyond
 * "value at key". Keys are namespaced by
 * surface ('pad:photo', 'pad:music', 'flip:draft', 'saved:*') so nothing can
 * collide. Values are plain objects with metadata; a top-level Blob or File in
 * one is stored as its bytes and type and comes back a Blob (BYTES, NOT BLOBS
 * below), so callers put and get Blobs as they always did.
 *
 * FAILURE IS A RESULT, NOT AN EXCEPTION PATH. Private-mode browsers, disabled
 * IndexedDB, and quota pressure all surface as a rejected promise; every
 * caller treats rejection as "not durable" and says so in the UI. No silent
 * catch — the paLoopBuffer lesson (a swallowed error made "threw" and
 * "returned null" identical to every caller for three builds) applies to
 * storage twice over.
 *
 * The editors and the Library load this; the player must not — it never
 * writes a draft, and the player budget is a ratchet. verify_player_isolation
 * guards the payload.
 */
(function () {
  'use strict';

  var DB_NAME = 'skribl-drafts', STORE = 'media', VERSION = 1;
  // On a page, or in a worker: this file is its own writer's script (putIdb).
  var IN_WORKER = typeof document === 'undefined' && typeof self !== 'undefined' && typeof self.importScripts === 'function';
  var SELF = !IN_WORKER && typeof document !== 'undefined' && document.currentScript ? document.currentScript.src : null;
  var dbPromise = null;
  var liveDb = null;   // the connection dbPromise currently stands for

  /* NOTHING HERE MAY WAIT FOREVER (v317). The owner's iPhone: the drafts sheet
     said "Loading…" and nothing came, drafts "seem to go away", and a photo
     the Pad had kept came back as "Media missing". All three read this store,
     and every one of its promises settled only if IndexedDB fired an event.
     WebKit does not always: a connection can die while the page is in the
     background with no close event, and an open() can sit unanswered until
     something nudges it. So: a deadline on the open and on every request, a
     connection that has died or timed out is dropped and the next call opens
     a fresh one, and a request that finds its connection closed gets exactly
     one retry on a fresh one. A deadline turns a hang into the rejection
     every caller already handles as "not durable". */
  var OPEN_MS = 4000, OP_MS = 8000;
  // A WRITE'S deadline is for a hang, not for a slow phone: a multi-MB photo
  // on iOS can take longer than a read ever should, and the callers keep their
  // own, shorter patience (the Pad's MEDIA_STORE_TIMEOUT_MS, 12 s) for what
  // the person sees. An inner 8 s cut-off reported bytes as failed that went
  // on to commit (v317 review).
  var WRITE_MS = 30000;

  function deadline(p, ms) {
    return new Promise(function (resolve, reject) {
      var t = setTimeout(function () {
        var e = new Error("This browser's storage did not answer.");
        e.skriblTimeout = true;
        reject(e);
      }, ms);
      p.then(function (v) { clearTimeout(t); resolve(v); },
             function (e) { clearTimeout(t); reject(e); });
    });
  }

  // Another tab upgrading the schema, or the browser closing the connection
  // under us: drop the handle so the next call reopens. Each handler forgets
  // THIS connection only: a late event from an old, dead one must not drop
  // the healthy one that replaced it (v317 review).
  function watch(db) {
    db.onversionchange = function () {
      try { db.close(); } catch (e) {}
      if (liveDb === db) { liveDb = null; dbPromise = null; }
    };
    db.onclose = function () { if (liveDb === db) { liveDb = null; dbPromise = null; } };
    liveDb = db;
  }

  /* ONE PROBE AT A TIME WHILE IT IS NOT ANSWERING. Every call used to start
     its own open and wait its own four seconds, so a list (the index, the
     keys, each lost record) took the better part of a minute to fall back.
     While an open started in the last PROBE_MS is still unanswered, the
     next call is told at once; after that a fresh open is tried, because a
     stuck request is not always the one that will answer. */
  var PROBE_MS = 8000, probeAt = 0, probing = false;
  function open() {
    if (dbPromise) return dbPromise;
    if (probing && Date.now() - probeAt < PROBE_MS) {
      var fast = new Error("This browser's storage did not answer.");
      fast.skriblTimeout = true; fast.skriblOpen = true;
      return Promise.reject(fast);
    }
    probing = true; probeAt = Date.now();
    var timedOut = false, kick = null;
    var raw = new Promise(function (resolve, reject) {
      if (typeof indexedDB === 'undefined') {
        reject(new Error('IndexedDB unavailable'));
        return;
      }
      var req = indexedDB.open(DB_NAME, VERSION);
      /* THE NUDGE. WebKit has shipped builds where the first open() of a
         session never answers until another IndexedDB call is made; asking
         for the database list is the harmless call that wakes it. Stops the
         moment the open settles. */
      if (typeof indexedDB.databases === 'function') {
        kick = setInterval(function () { try { indexedDB.databases(); } catch (e) {} }, 100);
        setTimeout(function () { clearInterval(kick); }, 30000);   // not for ever on one that never answers
      }
      req.onupgradeneeded = function () {
        if (!req.result.objectStoreNames.contains(STORE)) {
          req.result.createObjectStore(STORE);
        }
      };
      req.onsuccess = function () {
        var db = req.result;
        /* A LATE ANSWER IS STILL AN ANSWER (the owner's iPhone, after v317).
           An open that missed its deadline used to be closed when it finally
           came, so a phone whose storage was merely slow to wake threw away
           every connection it was given. It is kept now, if nothing newer
           has been kept first, and the next call uses it. */
        if (timedOut) {
          if (liveDb) { try { db.close(); } catch (e) {} return; }
          watch(db);
          dbPromise = Promise.resolve(db);
          health.okAt = Date.now();
          return;
        }
        // Another tab upgrading the schema, or the browser closing the
        // connection under us: drop the handle so the next call reopens.
        // Each handler forgets THIS connection only: a late event from an old,
        // dead one must not drop the healthy one that replaced it (v317 review).
        watch(db);
        resolve(db);
      };
      req.onerror = function () { clearInterval(kick); reject(req.error || new Error('IndexedDB open failed')); };
      req.onblocked = function () { reject(new Error('IndexedDB open blocked')); };
    });
    raw.then(function () { clearInterval(kick); probing = false; }, function () { probing = false; });
    var mine = dbPromise = deadline(raw, OPEN_MS).then(function (db) {
      clearInterval(kick);
      return db;
    }, function (e) {
      timedOut = true;
      // The nudge keeps going while this open is outstanding: it is what
      // wakes the builds that sit on a first open. It stops on the answer.
      if (dbPromise === mine) dbPromise = null;
      e.skriblOpen = true;
      note('open', e);
      throw e;
    });
    return dbPromise;
  }

  /* One request in one transaction, with the deadline, and one retry when the
     connection turns out to be dead (db.transaction throws InvalidStateError
     on a closed connection -- the background case above).

     ONLY A DEAD CONNECTION IS DROPPED (v317 review). A full disk, a value that
     will not clone, a refused write: those are answers from a connection that
     works, and dropping it for them opened a fresh one per failure and left
     every old one open. A connection that is dropped is closed. */
  function drop(db) {
    if (!db) return;
    if (liveDb === db) { liveDb = null; dbPromise = null; }
    try { db.close(); } catch (e) {}
  }
  function op(mode, body) {
    var used = null;   // the connection this attempt ran on, the one to drop
    function once() {
      return open().then(function (db) {
        used = db;
        return deadline(new Promise(function (resolve, reject) {
          var tx = db.transaction(STORE, mode);
          body(tx.objectStore(STORE), tx, resolve, reject);
        }), mode === 'readwrite' ? WRITE_MS : OP_MS);
      });
    }
    return once().catch(function (e) {
      if (e && e.name === 'InvalidStateError') { drop(used); return once(); }
      if (e && e.skriblTimeout) drop(used);
      throw e;
    });
  }

  /* BYTES, NOT BLOBS (v317). WebKit has a long record of failing to store
     Blob and File values in IndexedDB -- in the in-app browsers above all,
     and Chrome on iOS is one -- and the owner's iPhone kept restoring
     drawings with "Media missing". An ArrayBuffer is plain data every engine
     stores. A record's top-level Blobs go in as their bytes and their type and
     come back out as Blobs, so no caller changes; a record written before
     this still holds a real Blob, and still reads back as one. */
  function toBytes(blob) {
    if (typeof blob.arrayBuffer === 'function') return blob.arrayBuffer();
    return new Promise(function (resolve, reject) {
      var r = new FileReader();
      r.onload = function () { resolve(r.result); };
      r.onerror = function () { reject(r.error || new Error('could not read the file')); };
      r.readAsArrayBuffer(blob);
    });
  }
  function pack(value) {
    if (!value || typeof value !== 'object' || typeof Blob === 'undefined') return Promise.resolve(value);
    var keys = Object.keys(value).filter(function (k) { return value[k] instanceof Blob; });
    if (!keys.length) return Promise.resolve(value);
    var out = Object.assign({}, value);
    return Promise.all(keys.map(function (k) {
      return toBytes(value[k]).then(function (buf) {
        out[k] = { __skriblBytes: buf, type: value[k].type || '' };
      });
    })).then(function () { return out; });
  }
  function unpack(value) {
    if (!value || typeof value !== 'object') return value;
    Object.keys(value).forEach(function (k) {
      var v = value[k];
      if (v && typeof v === 'object' && v.__skriblBytes) value[k] = new Blob([v.__skriblBytes], { type: v.type || '' });
    });
    return value;
  }

  /* ONE KEY, ONE QUEUE (third review). put() reads a Blob's bytes BEFORE it
     opens its transaction, so a del() issued after it opened first, and the
     put then wrote back what had just been removed: a photo taken off the
     page stayed in the store. Writes to the same key now run in the order
     they were asked for. Each waits only on the one before it, and every
     IndexedDB op has a deadline. Reading a Blob's bytes (pack) has none: a
     read that never settled would hold that key's queue, though not any
     other key's. No engine has been seen to do that with a picked file. */
  var tail = {};
  function inOrder(key, run) {
    var next = (tail[key] || Promise.resolve()).then(run, run);
    var settled = next.then(function () {}, function () {});
    tail[key] = settled;
    settled.then(function () { if (tail[key] === settled) delete tail[key]; });
    return next;
  }

  /* A RECORD WITH A FILE IN IT IS WRITTEN OFF THE PAGE (the speed fixes, Nov 5;
     the owner: "do the song speed for both editors"). Its bytes (BYTES, NOT
     BLOBS, above) were read and handed to IndexedDB on the page, which takes
     its copy of them there: a two-minute song's 21.9 MB held a slower phone's
     page 0.1 to 0.2 s each time one was kept. A worker running this same file
     reads and writes them, and the page only waits for its answer. Where a
     worker cannot start, does not answer within a write's own deadlines, or
     finds the store not answering, it is stopped, taking any write still in it
     with it (so none can land after a later delete: ONE KEY, ONE QUEUE,
     below), and the page writes the record, as before. A plain record (a
     draft's text, the drafts' index) is written here, where it always was,
     and so is everything on a page with no IndexedDB of its own: what it
     could never read back is not written for it. */
  function putHere(key, value) {
    return pack(value).then(function (packed) { return putRaw(key, packed); });
  }
  function putIdb(key, value) {
    var w = !IN_WORKER && !plain(value) && typeof indexedDB !== 'undefined' ? writer() : null;
    if (!w) return putHere(key, value);
    return offPage(w, key, value).catch(function (e) {
      // The writer could not, or the store did not answer it (no answer, a
      // lost connection: broken(), below), and the page's own may: here, as
      // before, and nothing more is asked of the writer. A refusal from a
      // store that answered (a full disk, a value that will not clone) is the
      // answer, and would be the same here.
      if (e && (e.skriblNoWriter || broken(e))) { stopWriter(); return putHere(key, value); }
      throw e;
    });
  }
  var writerW = null, writerGone = false, wseq = 0, wwait = {};
  function noWriter() { var e = new Error('the writer did not answer'); e.skriblNoWriter = true; return e; }
  function stopWriter() {
    writerGone = true;
    if (writerW) { try { writerW.terminate(); } catch (e) {} writerW = null; }
    var all = wwait; wwait = {};
    Object.keys(all).forEach(function (id) { clearTimeout(all[id].timer); all[id].fail(noWriter()); });
  }
  function writer() {
    if (writerW || writerGone) return writerW;
    if (!SELF || typeof Worker !== 'function') { writerGone = true; return null; }
    try { writerW = new Worker(SELF); } catch (e) { writerGone = true; return null; }
    writerW.onmessage = function (e) {
      var d = e.data || {}, w = wwait[d.id];
      if (!w) return;
      delete wwait[d.id]; clearTimeout(w.timer);
      if (d.ok) { w.ok(true); return; }
      // The store's own answer, as the page would have had it.
      var x = d.error || {}, er = new Error(x.message || 'put failed');
      er.name = x.name || 'Error';
      if (x.timeout) er.skriblTimeout = true;
      if (x.open) er.skriblOpen = true;
      w.fail(er);
    };
    writerW.onerror = function (e) { if (e && e.preventDefault) e.preventDefault(); stopWriter(); };
    return writerW;
  }
  function offPage(w, key, value) {
    return new Promise(function (resolve, reject) {
      var id = ++wseq;
      // The writer's own deadlines (an open's, then a write's) answer first.
      var timer = setTimeout(function () { if (wwait[id]) stopWriter(); }, OPEN_MS + WRITE_MS);
      wwait[id] = { ok: resolve, fail: reject, timer: timer };
      // A value that will not go to the writer will not go into the store
      // either (the same copy is made for both): that refusal is the answer.
      try { w.postMessage({ id: id, key: key, value: value }); }
      catch (e) { clearTimeout(timer); delete wwait[id]; reject(e); }
    });
  }
  function putRaw(key, value) {
    return op('readwrite', function (store, tx, resolve, reject) {
      store.put(value, key);
      // Resolve on transaction COMPLETE, not request success — a request can
      // succeed and the transaction still abort on quota at commit time,
      // which is exactly the moment "durable" must not have been reported.
      tx.oncomplete = function () { resolve(true); };
      tx.onerror = function () { reject(tx.error || new Error('put failed')); };
      tx.onabort = function () { reject(tx.error || new Error('put aborted')); };
    });
  }

  function getIdb(key) {
    return op('readonly', function (store, tx, resolve, reject) {
      var req = store.get(key);
      req.onsuccess = function () { resolve(req.result); };  // undefined = absent
      req.onerror = function () { reject(req.error || new Error('get failed')); };
    }).then(unpack);
  }

  function delIdb(key) {
    return op('readwrite', function (store, tx, resolve, reject) {
      store.delete(key);
      tx.oncomplete = function () { resolve(true); };
      tx.onerror = function () { reject(tx.error || new Error('delete failed')); };
      tx.onabort = function () { reject(tx.error || new Error('delete aborted')); };
    });
  }

  /* Every key in the store. For the saved-drafts list to find a draft its
     index lost (lib/savedrafts.js, v317). getAllKeys where it exists, a key
     cursor where it does not. */
  function keysIdb() {
    return op('readonly', function (store, tx, resolve, reject) {
      if (typeof store.getAllKeys === 'function') {
        var r = store.getAllKeys();
        r.onsuccess = function () { resolve(r.result || []); };
        r.onerror = function () { reject(r.error || new Error('keys failed')); };
        return;
      }
      var out = [], c = (store.openKeyCursor || store.openCursor).call(store);
      c.onsuccess = function () {
        var cur = c.result;
        if (cur) { out.push(cur.key); cur.continue(); } else resolve(out);
      };
      c.onerror = function () { reject(c.error || new Error('keys failed')); };
    });
  }

  /* THE SHELF: SAVED DRAFTS WHEN INDEXEDDB WILL NOT ANSWER (the owner's
     iPhone, after v317: "I saved a draft and nothing"). WebKit can leave
     IndexedDB unanswered for a whole page's life while localStorage -- where
     the autosave lives -- works. A saved draft is plain JSON, so when the
     store is BROKEN (no answer, no IndexedDB, a lost connection -- not a
     refusal from a store that works) its 'saved:*' records go to
     localStorage instead, and move back into IndexedDB the next time it
     answers. Media bytes are Blobs and stay IndexedDB's alone: they do not
     fit, and the amber pill already says so honestly.

     Rules that keep it correct: a key's shelf copy exists only while its
     LATEST write missed IndexedDB (any write that lands clears it), so the
     shelf copy is always the newer one; a delete that cannot reach IndexedDB
     leaves a tombstone, so the old copy cannot come back when it answers;
     and the draft index is MERGED back, never written over the real one. */
  var SHELF = 'skribl-shelf:', GONE = 'skribl-shelf-gone:', IDX = 'saved:index';
  var health = { fails: 0, oks: 0, last: '', failAt: 0, okAt: 0 };
  function note(what, e) {
    health.fails++; health.failAt = Date.now();
    health.last = what + ': ' + ((e && e.name) || 'Error') + (e && e.skriblTimeout ? ' (no answer)' : '');
  }
  function fine() { health.oks++; health.okAt = Date.now(); if (hasShelf()) drain(); }
  function broken(e) {
    return !!(e && (e.skriblTimeout || e.skriblOpen || e.name === 'UnknownError' || e.name === 'InvalidStateError'));
  }
  function ls() { try { return window.localStorage; } catch (e) { return null; } }
  function shelfKey(key) { return typeof key === 'string' && key.indexOf('saved:') === 0; }
  function plain(v) {
    return !(v && typeof v === 'object' && typeof Blob !== 'undefined'
             && Object.keys(v).some(function (k) { return v[k] instanceof Blob; }));
  }
  function readLs(k) { var s = ls(); if (!s) return undefined;
    try { var raw = s.getItem(k); return raw == null ? undefined : JSON.parse(raw); } catch (e) { return undefined; } }
  function dropLs(k) { var s = ls(); if (s) try { s.removeItem(k); } catch (e) {} }
  function listLs(prefix) { var s = ls(), out = []; if (!s) return out;
    try { for (var i = 0; i < s.length; i++) { var k = s.key(i); if (k && k.indexOf(prefix) === 0) out.push(k.slice(prefix.length)); } }
    catch (e) {} return out; }
  function hasShelf() { return listLs(SHELF).length > 0 || listLs(GONE).length > 0; }
  function shelve(key, value) {
    var s = ls();
    try { if (!s) throw 0; s.setItem(SHELF + key, JSON.stringify(value)); dropLs(GONE + key); }
    catch (e) {
      throw new Error("This browser's storage did not answer, and this draft is too big to keep another way. Try again in a moment.");
    }
  }

  function put(key, value) {
    return inOrder(key, function () {
      return putIdb(key, value).then(function (r) {
        dropLs(SHELF + key); dropLs(GONE + key); fine(); return r;
      }, function (e) {
        if (broken(e)) note('put', e);
        if (!(broken(e) && shelfKey(key) && plain(value))) throw e;
        shelve(key, value);
        return true;
      });
    });
  }
  function get(key) {
    var shelved = shelfKey(key) ? readLs(SHELF + key) : undefined;
    var gone = shelfKey(key) && readLs(GONE + key) !== undefined;
    return getIdb(key).then(function (v) {
      fine();
      if (shelved !== undefined) return shelved;
      return gone ? undefined : v;
    }, function (e) {
      if (broken(e)) note('get', e);
      if (!(broken(e) && shelfKey(key))) throw e;
      return shelved;
    });
  }
  function del(key) {
    return inOrder(key, function () {
      dropLs(SHELF + key);
      return delIdb(key).then(function (r) { dropLs(GONE + key); fine(); return r; }, function (e) {
        if (broken(e)) note('del', e);
        if (!(broken(e) && shelfKey(key))) throw e;
        var s = ls();
        try { s.setItem(GONE + key, '1'); } catch (x) { throw e; }
        return true;
      });
    });
  }
  function keys() {
    var extra = listLs(SHELF), gone = listLs(GONE);
    function merge(ks) {
      var seen = {}, out = [];
      ks.concat(extra).forEach(function (k) {
        if (!seen[k] && gone.indexOf(k) < 0) { seen[k] = true; out.push(k); }
      });
      return out;
    }
    return keysIdb().then(function (ks) { fine(); return merge(ks); }, function (e) {
      if (broken(e)) note('keys', e);
      if (!broken(e)) throw e;
      return merge([]);
    });
  }

  /* IS IT THERE? (Dec 25; the Pad's holder, editor_draft.js bytesStillThere,
     through lib/othertab.js bytes().) Asked of the store's keys, never by
     reading megabytes to see whether they come. And a store that does not
     answer REJECTS here, where keys() gives an empty list for one: "could not
     ask" was read as "not there", and a photo safely kept was called lost and
     written again into a store that would not take it. */
  function hasIdb(key) {
    return op('readonly', function (store, tx, resolve, reject) {
      var r = store.count(key);
      r.onsuccess = function () { resolve(r.result > 0); };
      r.onerror = function () { reject(r.error || new Error('count failed')); };
    });
  }
  function has(key) {
    if (shelfKey(key)) {
      if (readLs(SHELF + key) !== undefined) return Promise.resolve(true);
      if (readLs(GONE + key) !== undefined) return Promise.resolve(false);
    }
    return hasIdb(key).then(function (v) { fine(); return v; }, function (e) {
      if (broken(e)) note('has', e);
      throw e;
    });
  }
  /* DELETE IT ONLY IF IT IS STILL WHAT WAS READ (Dec 25; lib/othertab.js
     bytes(), moving what an old one key held to a key of its own). Read and
     deleted in ONE transaction, so that a page in another tab cannot put a
     newer record there in between and lose it to this delete. `same(record)`
     is asked of the record as it is stored (a file in it is still its bytes,
     not a Blob: ask of its other fields). True when it went, false when it
     was not there or not the same. */
  function delIf(key, same) {
    return inOrder(key, function () {
      return op('readwrite', function (store, tx, resolve, reject) {
        var took = false, g = store.get(key);
        g.onsuccess = function () {
          var ok = false;
          try { ok = g.result !== undefined && !!same(g.result); } catch (e) { ok = false; }
          if (ok) { store.delete(key); took = true; }
        };
        tx.oncomplete = function () { resolve(took); };
        tx.onerror = function () { reject(tx.error || new Error('delete failed')); };
        tx.onabort = function () { reject(tx.error || new Error('delete aborted')); };
      }).then(function (r) { fine(); return r; }, function (e) {
        if (broken(e)) note('del', e);
        throw e;
      });
    });
  }

  /* Back into IndexedDB once it answers: records first, then deletes, then
     the index -- merged with the one IndexedDB kept, never written over it. */
  var draining = false;
  function drain() {
    if (draining) return;
    draining = true;
    var recs = listLs(SHELF).filter(function (k) { return k !== IDX; });
    var gone = listLs(GONE);
    var steps = Promise.resolve();
    recs.forEach(function (k) {
      steps = steps.then(function () {
        var v = readLs(SHELF + k);
        if (v === undefined) return;
        // Inside the key's queue, so a newer save cannot land between the
        // copy and the drop.
        return inOrder(k, function () { return putIdb(k, v).then(function () { dropLs(SHELF + k); }); });
      });
    });
    gone.forEach(function (k) {
      steps = steps.then(function () {
        return inOrder(k, function () { return delIdb(k).then(function () { dropLs(GONE + k); }); });
      });
    });
    steps.then(function () {
      var mine = readLs(SHELF + IDX);
      if (mine === undefined) return;
      return getIdb(IDX).then(function (theirs) {
        var byId = {}, out = [];
        ((mine && mine.items) || []).concat((theirs && theirs.items) || []).forEach(function (i) {
          if (i && i.id && !byId[i.id] && gone.indexOf('saved:' + i.id) < 0) { byId[i.id] = true; out.push(i); }
        });
        return inOrder(IDX, function () { return putIdb(IDX, { items: out }).then(function () { dropLs(SHELF + IDX); }); });
      });
    }).catch(function () {}).then(function () { draining = false; });
  }

  /* For "Report a problem" and the drafts sheet: is the store answering? */
  function degraded() { return health.failAt > health.okAt; }
  function state() {
    if (!health.fails) return 'store answering';
    return 'store ' + (degraded() ? 'NOT answering' : 'answering again') + ', ' + health.fails
      + ' failure(s), last ' + health.last + ', ' + listLs(SHELF).length + ' draft record(s) on the shelf';
  }

  // The writer (putIdb, above): this file in a worker, writing what the page hands it.
  if (IN_WORKER) {
    self.onmessage = function (e) {
      var d = e.data || {};
      putHere(d.key, d.value).then(function () { self.postMessage({ id: d.id, ok: true }); }, function (er) {
        self.postMessage({ id: d.id, error: { name: (er && er.name) || 'Error', message: String((er && er.message) || er),
          timeout: !!(er && er.skriblTimeout), open: !!(er && er.skriblOpen) } });
      });
    };
  }

  var api = { put: put, get: get, del: del, keys: keys, has: has, delIf: delIf, degraded: degraded, state: state };
  if (typeof window !== 'undefined') window.SkriblDraftStore = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
