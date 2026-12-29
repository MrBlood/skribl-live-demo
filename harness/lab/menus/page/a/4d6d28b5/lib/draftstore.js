
(function () {
'use strict';
var DB_NAME = 'skribl-drafts', STORE = 'media', VERSION = 1;
var IN_WORKER = typeof document === 'undefined' && typeof self !== 'undefined' && typeof self.importScripts === 'function';
var SELF = !IN_WORKER && typeof document !== 'undefined' && document.currentScript ? document.currentScript.src : null;
var dbPromise = null;
var liveDb = null;
var OPEN_MS = 4000, OP_MS = 8000;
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
function watch(db) {
db.onversionchange = function () {
try { db.close(); } catch (e) {}
if (liveDb === db) { liveDb = null; dbPromise = null; }
};
db.onclose = function () { if (liveDb === db) { liveDb = null; dbPromise = null; } };
liveDb = db;
}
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
if (typeof indexedDB.databases === 'function') {
kick = setInterval(function () { try { indexedDB.databases(); } catch (e) {} }, 100);
setTimeout(function () { clearInterval(kick); }, 30000);
}
req.onupgradeneeded = function () {
if (!req.result.objectStoreNames.contains(STORE)) {
req.result.createObjectStore(STORE);
}
};
req.onsuccess = function () {
var db = req.result;
if (timedOut) {
if (liveDb) { try { db.close(); } catch (e) {} return; }
watch(db);
dbPromise = Promise.resolve(db);
health.okAt = Date.now();
return;
}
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
if (dbPromise === mine) dbPromise = null;
e.skriblOpen = true;
note('open', e);
throw e;
});
return dbPromise;
}
function drop(db) {
if (!db) return;
if (liveDb === db) { liveDb = null; dbPromise = null; }
try { db.close(); } catch (e) {}
}
function op(mode, body) {
var used = null;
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
var tail = {};
function inOrder(key, run) {
var next = (tail[key] || Promise.resolve()).then(run, run);
var settled = next.then(function () {}, function () {});
tail[key] = settled;
settled.then(function () { if (tail[key] === settled) delete tail[key]; });
return next;
}
function putHere(key, value) {
return pack(value).then(function (packed) { return putRaw(key, packed); });
}
function putIdb(key, value) {
var w = !IN_WORKER && !plain(value) && typeof indexedDB !== 'undefined' ? writer() : null;
if (!w) return putHere(key, value);
return offPage(w, key, value).catch(function (e) {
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
var timer = setTimeout(function () { if (wwait[id]) stopWriter(); }, OPEN_MS + WRITE_MS);
wwait[id] = { ok: resolve, fail: reject, timer: timer };
try { w.postMessage({ id: id, key: key, value: value }); }
catch (e) { clearTimeout(timer); delete wwait[id]; reject(e); }
});
}
function putRaw(key, value) {
return op('readwrite', function (store, tx, resolve, reject) {
store.put(value, key);
tx.oncomplete = function () { resolve(true); };
tx.onerror = function () { reject(tx.error || new Error('put failed')); };
tx.onabort = function () { reject(tx.error || new Error('put aborted')); };
});
}
function getIdb(key) {
return op('readonly', function (store, tx, resolve, reject) {
var req = store.get(key);
req.onsuccess = function () { resolve(req.result); };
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
function degraded() { return health.failAt > health.okAt; }
function state() {
if (!health.fails) return 'store answering';
return 'store ' + (degraded() ? 'NOT answering' : 'answering again') + ', ' + health.fails
+ ' failure(s), last ' + health.last + ', ' + listLs(SHELF).length + ' draft record(s) on the shelf';
}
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
