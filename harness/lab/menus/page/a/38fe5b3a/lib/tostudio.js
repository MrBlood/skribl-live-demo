
(function (global) {
'use strict';
var NOTE = 'skribl.drafts.tostudio', KEY = 'tostudio:', WEEK = 7 * 864e5;
function lines() {
try { return JSON.parse(global.localStorage.getItem(NOTE)) || []; } catch (e) { return []; }
}
function write(l) {
if (l.length) global.localStorage.setItem(NOTE, JSON.stringify(l)); else global.localStorage.removeItem(NOTE);
}
function but(k) { return lines().filter(function (n) { return n.k !== k && !(n.id && Date.now() - n.at > WEEK); }); }
function store() { return global.SkriblDraftStore; }
function keep(k, who, r) {
if (!store()) return Promise.resolve(false);
return store().put(KEY + k, r).then(function () {
write(but(k).concat({ k: k, who: who, at: Date.now() }));
return true;
}).catch(function (e) {
console.error('[skribl] a drawing could not be kept for the Studio:', e);
return lines().some(function (n) { return n.k === k && !n.id; });
});
}
function gone(k, as, who) {
try { write(but(k).concat(as ? { k: k, who: who, at: Date.now(), id: as.id, base: as.updatedAt } : [])); } catch (e) { return; }
store().del(KEY + k).catch(function () {   });
}
function turn(run) {
var L = global.navigator && global.navigator.locks, A = global.AbortSignal;
if (!L || !L.request) return run();
return L.request('skribl-tostudio', A && A.timeout ? { signal: A.timeout(30000) } : {}, run);
}
function put(r, io) {
function fresh(copy) {
return io.save(null, { kind: r.kind, title: r.title + (copy ? ' (copy)' : ''), payload: r.payload, thumbnail: r.thumbnail });
}
function over(id, base) {
var body = { kind: r.kind, title: r.title, payload: r.payload, thumbnail: r.thumbnail };
if (base) body.baseUpdatedAt = base;
return io.save(id, body).catch(function (e) {
if (e.conflict || /not found/i.test(e.message)) return fresh(e.conflict);
throw e;
});
}
if (r.id) return over(r.id, r.base);
if (!r.held) return fresh();
return io.load(r.held.id).then(function (d) {
return io.same(d.payload, r.payload) ? over(r.held.id, r.held.base || d.updatedAt) : fresh();
}, function (e) {
if (/not found/i.test(e.message)) return fresh();
throw e;
});
}
function sent(kind, sum) {
var k = 'skribl.drafts.held.' + kind, S = global.localStorage;
try {
if (S.getItem(k)) return;
S.setItem(k, sum.id);
S.setItem(k + '.self', sum.id);
if (sum.updatedAt) S.setItem(k + '.base', sum.updatedAt);
} catch (e) {   }
}
function flush(io) {
return turn(function () {
return Promise.resolve(io.owed() ? io.again() : 0).then(function () { return send(io); });
});
}
function send(io) {
var full = '';
return lines().filter(function (n) { return n.who === io.who && !n.id; }).reduce(function (before, n) {
return before.then(function () { return store().get(KEY + n.k); }).then(function (r) {
if (!r) { gone(n.k); return; }
return put(r, io).then(function (sum) {
gone(n.k, sum, io.who);
sent(r.kind, sum);
});
}).catch(function (e) {
if (/full/i.test(e.message)) full = e.message;
});
}, Promise.resolve()).then(function () { if (full) io.say('A drawing is waiting on this device. ' + full); });
}
global.SkriblToStudio = { keep: keep, gone: gone, flush: flush };
})(window);
