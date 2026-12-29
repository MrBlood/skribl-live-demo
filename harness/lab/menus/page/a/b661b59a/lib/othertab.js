
(function (global) {
'use strict';
var doc = global.document;
function ls() { try { return global.localStorage; } catch (_) { return null; } }
function ss() { try { return global.sessionStorage; } catch (_) { return null; } }
function when(at) {
if (!at) return '';
try {
var d = new Date(at);
var tm = d.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
if (d.toDateString() === new Date().toDateString()) return ' at ' + tm;
return ' on ' + d.toLocaleDateString([], { month: 'short', day: 'numeric' }) + ' at ' + tm;
} catch (_) { return ''; }
}
var asked = null;
function line() {
if (asked) return asked;
var bar = doc.createElement('div');
bar.className = 'othertab';
bar.setAttribute('role', 'status');
bar.setAttribute('aria-live', 'polite');
bar.innerHTML = '<span class="othertab-words"></span>'
+ '<button type="button" class="othertab-open">Open it</button>'
+ '<button type="button" class="othertab-later">Keep for later</button>'
+ '<button type="button" class="othertab-x" aria-label="Not now">'
+ '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" '
+ 'stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button>';
bar.hidden = true;
doc.body.appendChild(bar);
asked = { bar: bar, words: bar.querySelector('.othertab-words'), open: bar.querySelector('.othertab-open'),
later: bar.querySelector('.othertab-later'), x: bar.querySelector('.othertab-x') };
return asked;
}
function waitingWords(at, here) { return 'Another drawing is waiting, ' + (here ? 'left' : 'from a different tab') + when(at) + '.'; }
var NO_ROOM = 'There\u2019s no room here to keep both. Keep it for later instead.';
function starts(d) {
var P = global.SkriblPointPack, out = {};
function take(list, packed) {
(packed ? P.unpack(packed).points : list || []).forEach(function (q) { if (q && q.start) out[q.x + ',' + q.y + ',' + q.t] = true; });
}
(d.frames || []).forEach(function (f) { if (f) take(f.strokes, f.packed); });
take(d.strokes, d.packed);
take(d.redoStrokes, d.redoPacked);
return out;
}
function begun(d) { return (d.takes && d.takes[0] && d.takes[0].at) || 0; }
function carries(a, b, whole) {
try {
if (begun(a) && begun(b) && begun(a) !== begun(b)) return false;
var theirs = starts(a), lines = Object.keys(starts(b)).map(function (k) { return !!theirs[k]; });
var rest = ['photoMeta', 'photo', 'musicMeta'].filter(function (k) { return b[k] && b[k].id; })
.map(function (k) { return !!a[k] && a[k].id === b[k].id; }).concat(b.text ? [a.text === b.text] : [],
b.bloob ? [!!a.bloob && (whole ? JSON.stringify(a.bloob) === JSON.stringify(b.bloob) : a.bloob.at === b.bloob.at)] : []);
if (!whole) return (lines.length ? lines : rest).some(Boolean);
var all = lines.concat(rest, b.mediaInIdb ? [!!a.mediaInIdb] : [],
b.post ? [JSON.stringify(a.post) === JSON.stringify(b.post)] : []);
return !!all.length && all.every(Boolean);
} catch (_) { return false; }
}
function sum(d) {
var t = JSON.stringify([d.frames, d.packed, d.strokes, d.recolors, d.photoMeta || d.photo, d.musicMeta, d.text, d.post].concat(d.bloob ? [d.bloob] : [])), h = 0;
for (var i = 0; i < t.length; i++) h = (h * 31 + t.charCodeAt(i)) | 0;
return t.length + '.' + h;
}
var page = null;
function slot(key) {
var me = Math.random().toString(36).slice(2) + Date.now().toString(36);
var OWNER = key + ':owner';
var WAIT = key + ':waiting:';
var KEPT = key + ':kept';
var HOLDS = key + ':holds:';
var DONE = key + ':done';
var its = null;
var wrote = 0;
var ran = 0;
var from = null;
var opened = null;
var adopted = null;
var frozen = false;
var alive = {};
var away = false;
global.addEventListener('pagehide', function () { away = true; }, true);
global.addEventListener('pageshow', function () { away = false; }, true);
var chan = null;
try {
chan = new global.BroadcastChannel('skribl-tabs:' + key);
chan.onmessage = function (e) {
var m = e.data || {};
others = true;
if (m.who) chan.postMessage({ here: me });
if (m.here) {
alive[m.here] = true;
if (its && m.here === from && !opened) opened = its();
}
if (m.gone) delete alive[m.gone];
};
} catch (_) { chan = null; }
var others = !chan;
var STALE = 7 * 24 * 60 * 60 * 1000, AGAIN = 10 * 60 * 1000;
var heldText = null, heldAt = 0;
function hold(ids) {
var s = ls();
if (!s) return false;
var list = (ids || []).filter(Boolean).map(String).sort();
var text = list.join(','), now = Date.now();
if (text === heldText && now >= heldAt && now - heldAt < AGAIN && (!list.length || s.getItem(HOLDS + me) !== null)) return true;
try {
if (list.length) s.setItem(HOLDS + me, JSON.stringify({ at: now, ids: list })); else s.removeItem(HOLDS + me);
heldText = text; heldAt = now;
return true;
} catch (_) { heldText = null; return false; }
}
function unhold() {
heldText = null;
try { ls().removeItem(HOLDS + me); } catch (_) {}
}
function held() {
var s = ls(), out = [], dead = [];
if (!s) return null;
try {
for (var i = 0; i < s.length; i++) {
var k = s.key(i);
if (!k || k.indexOf(HOLDS) !== 0 || k === HOLDS + me) continue;
var rec = JSON.parse(s.getItem(k));
if (!rec || !Array.isArray(rec.ids)) return null;
if (Date.now() - rec.at >= STALE) { dead.push(k); continue; }
for (var j = 0; j < rec.ids.length; j++) out.push(String(rec.ids[j]));
}
dead.forEach(function (k) { s.removeItem(k); });
} catch (_) { return null; }
return out;
}
function owner() {
try { return JSON.parse(ls().getItem(OWNER) || 'null'); } catch (_) { return null; }
}
function seen(o) {
var had = (o && o.saw) || {}, out = {};
Object.keys(had).sort(function (a, b) { return had[b] - had[a]; }).slice(0, 11).forEach(function (w) { out[w] = had[w]; });
if (o && o.w) out[o.w] = o.at;
return out;
}
function sign(at, o) {
try { ls().setItem(OWNER, JSON.stringify({ w: me, at: at, saw: seen(o) })); } catch (_) {
try { ls().setItem(OWNER, JSON.stringify({ w: me, at: at })); } catch (e) {}
}
}
function ranOver() {
var o = owner();
return !!(wrote && o && o.w && o.w !== me && !(((o.saw || {})[me] || 0) >= wrote));
}
function mine(o) {
return !o || !o.w || o.w === me || !!(adopted && o.w === adopted.w && o.at === adopted.at);
}
function write(text) {
if (frozen) return;
var s = ls();
if (!s) throw new Error('no localStorage');
if (opened && alive[from] && !carries(JSON.parse(text), opened)) leave();
var o = owner();
var cur = s.getItem(key);
if (cur && !mine(o)) {
try {
s.setItem(WAIT + o.w, JSON.stringify({ w: o.w, at: o.at, data: cur }));
} catch (full) {
s.setItem(WAIT + me, JSON.stringify({ w: me, at: Date.now(), data: text }));
return;
}
}
s.setItem(key, text);
wrote = Date.now();
sign(wrote, o);
adopted = null;
try {
if (away && others) s.setItem(WAIT + me, JSON.stringify({ w: me, at: wrote, data: text, let: 1 }));
else s.removeItem(WAIT + me);
} catch (_) { try { s.removeItem(WAIT + me); } catch (e) {} }
}
function watch(now) {
its = now;
page = { done: done, heard: function () { return others; }, park: park };
global.addEventListener('storage', function (e) { if ((e.key === key && e.newValue === null) || (e.key === OWNER && ran !== wrote && ranOver())) aside(); });
global.addEventListener('pagehide', function (e) { if (chan && !e.persisted) chan.postMessage({ gone: me }); });
}
function parsed(k) { try { return JSON.parse(ls().getItem(k)); } catch (_) { return null; } }
function put(who, at, data) {
var s = ls(), rec = JSON.stringify({ w: who, at: at, data: data, let: 1 }), P = global.SkriblPosted;
try { s.setItem(WAIT + who, rec); } catch (full) {
if (!P || !P.reclaim || !P.reclaim(rec.length)) throw full;
s.setItem(WAIT + who, rec);
}
}
function elsewhere(d) { return (parsed(DONE) || []).indexOf(sum(d)) >= 0; }
function beside() {
var s = ls(), out = [];
for (var i = 0; s && i < s.length; i++) {
var k = s.key(i), rec = k && k.indexOf(WAIT) === 0 && parsed(k);
if (rec && rec.data && rec.w !== me) out.push({ key: k, w: rec.w, at: rec.at || 0, data: rec.data, let: rec.let });
}
return out.sort(function (a, b) { return b.at - a.at; });
}
function among(list, d) {
return list.some(function (w) { try { return carries(JSON.parse(w.data), d, true); } catch (_) { return false; } });
}
function open(w) { return !!alive[w.w]; }
function shut(w) { return !alive[w.w]; }
function aside() {
if (!its || frozen || !ls()) return;
try {
var d = its(), there = parsed(key), had = parsed(WAIT + me), S = global.SkriblSavedDrafts, over = ranOver();
if (over) ran = wrote;
if (!d || (there && carries(there, d, !!had || over)) || elsewhere(d) || (S && S.unchanged && S.unchanged())
|| among(beside().filter(shut), d)) {
if (had) ls().removeItem(WAIT + me);
} else if (!had || had.let) put(me, wrote || Date.now(), JSON.stringify(d));
} catch (e) { console.error('[skribl] the drawing here could not be kept beside another tab\u2019s:', e); }
}
function leave() {
try {
if (opened && alive[from] && !elsewhere(opened) && !parsed(WAIT + from) && (mine(owner()) || !carries(parsed(key) || {}, opened))) {
put(from, Date.now(), JSON.stringify(opened));
}
} catch (e) { console.error('[skribl] a drawing let go could not be kept for the tab it came from:', e); }
from = opened = null;
}
function park() {
try {
var d = !frozen && ls() ? its() : null, who = 'owed-' + Date.now().toString(36);
if (d) { put(who, Date.now(), JSON.stringify(d)); return WAIT + who; }
} catch (e) { console.error('[skribl] a drawing your Studio is owed could not be kept here:', e); }
return '';
}
function done() {
var d = !frozen && ls() ? its() : null;
if (!d) return;
try {
said(opened && carries(d, opened) ? [sum(d), sum(opened)] : [sum(d)]);
} catch (_) {}
}
function said(l) { ls().setItem(DONE, JSON.stringify(l.concat(parsed(DONE) || []).slice(0, 12))); }
function remove() {
var s = ls();
if (!s || frozen) return;
leave();
try {
if (mine(owner())) { s.removeItem(key); s.removeItem(OWNER); }
s.removeItem(WAIT + me);
wrote = 0;
} catch (_) {}
}
function amend(text) {
var s = ls();
if (!s || frozen) return false;
try {
var cur = s.getItem(WAIT + me);
if (!cur) return false;
var rec = JSON.parse(cur);
s.setItem(WAIT + me, JSON.stringify({ w: me, at: (rec && rec.at) || Date.now(), data: text }));
return true;
} catch (_) { return false; }
}
function adopt() { adopted = owner(); from = adopted && adopted.w; }
function wouldMove() {
var s = ls();
try { return !!(s && s.getItem(key) && !mine(owner())); } catch (_) { return false; }
}
function waiting() {
var all = beside(), out = all.filter(shut);
out.slice().reverse().forEach(function (w) {
var d, rest = out.filter(function (o) { return o !== w; });
try { d = w.let && JSON.parse(w.data); } catch (_) {}
if (!d) return;
if (carries(parsed(key) || {}, d, true) || among(rest, d)) ls().removeItem(w.key);
else if (!among(all.filter(open), d)) return;
out = rest;
});
return out;
}
function texts() {
var s = ls(), out = [];
if (!s) return null;
try {
var cur = s.getItem(key);
if (cur) out.push(cur);
for (var i = 0; i < s.length; i++) {
var k = s.key(i);
if (!k || k.indexOf(WAIT) !== 0) continue;
var rec = JSON.parse(s.getItem(k));
if (!rec || typeof rec.data !== 'string') return null;
out.push(rec.data);
}
} catch (_) { return null; }
return out;
}
var bar = null;
function hide() { if (bar) bar.hidden = true; }
function offer(opts) {
opts = opts || {};
var owed = null;
try {
var t = ss();
if (t && t.getItem(KEPT)) { t.removeItem(KEPT); owed = 'The drawing you had open is in Drafts'; }
} catch (_) {}
if (!owed && opts.restored) owed = 'Draft restored';
function say() { var w = owed; owed = null; if (w && opts.note) opts.note(w); }
function go() {
var list = waiting();
if (!list.length) { hide(); say(); return; }
var entry = list[0];
var q = line();
bar = q.bar;
q.x.onclick = function () { hide(); say(); };
var words = q.words;
var openBtn = q.open;
var laterBtn = q.later;
words.textContent = waitingWords(entry.at, /^owed-/.test(entry.w));
function swap(aside, kept) {
var s = ls();
var put = [];
try {
if (aside) {
var id = 'kept-' + Date.now().toString(36);
s.setItem(WAIT + id, JSON.stringify({ w: id, at: Date.now(), data: aside }));
put.push(WAIT + id);
}
var o = owner(), cur = s.getItem(key);
if (cur && !mine(o)) {
s.setItem(WAIT + o.w, JSON.stringify({ w: o.w, at: o.at, data: cur }));
put.push(WAIT + o.w);
}
s.setItem(key, entry.data);
s.setItem(OWNER, JSON.stringify({ w: 'opened-' + Date.now().toString(36), at: Date.now(), saw: seen(o) }));
s.removeItem(entry.key);
} catch (_) {
put.forEach(function (k) { try { s.removeItem(k); } catch (e) {} });
words.textContent = NO_ROOM;
return;
}
if (kept) { try { ss().setItem(KEPT, '1'); } catch (_) {} }
if (aside && opts.fresh) opts.fresh();
frozen = true;
hide();
(opts.open || function () { global.location.reload(); })();
}
openBtn.onclick = function () {
var current = opts.current ? opts.current() : null;
if (!current || !opts.keep) { swap(current, false); return; }
laterBtn.disabled = openBtn.disabled = true;
Promise.resolve().then(opts.keep).then(function (ok) { return !!ok; }, function () { return false; })
.then(function (ok) {
laterBtn.disabled = openBtn.disabled = false;
swap(ok ? null : (opts.current() || current), ok);
});
};
laterBtn.onclick = function () {
laterBtn.disabled = openBtn.disabled = true;
Promise.resolve(opts.later(entry.data, entry.at)).then(function (ok) {
laterBtn.disabled = openBtn.disabled = false;
if (!ok) return;
owed = null;
try { ls().removeItem(entry.key); said([sum(JSON.parse(entry.data))]); } catch (_) {}
go();
}, function () { laterBtn.disabled = openBtn.disabled = false; });
};
bar.hidden = false;
}
if (!waiting().length) say();
if (chan) { chan.postMessage({ who: true }); setTimeout(go, 300); } else go();
}
return { id: me, read: function () { var s = ls(); return s ? s.getItem(key) : null; },
write: write, amend: amend, remove: remove, adopt: adopt, offer: offer, waiting: waiting, hide: hide, wouldMove: wouldMove,
watch: watch, aside: aside, leave: leave,
texts: texts, hold: hold, held: held, unhold: unhold, frozen: function () { return frozen; } };
}
var DAY = 24 * 60 * 60 * 1000, OLD_KEPT = 30 * DAY;
function bytes(opts) {
var store = opts.store, bases = opts.bases || [];
var OLD = opts.name + ':old';
var loose = opts.loose || [];
var fresh = {};
var parking = {};
var left = false;
function holding() {
var ids = {};
(opts.live ? opts.live() : []).forEach(function (id) { if (id) ids[id] = true; });
Object.keys(fresh).forEach(function (id) { ids[id] = true; });
Object.keys(parking).forEach(function (id) { ids[id] = true; });
return Object.keys(ids);
}
function note() {
if (left || !opts.hold) return;
try { opts.hold(holding()); } catch (_) {}
}
function mint() {
var id = Date.now().toString(36) + '.' + Math.random().toString(36).slice(2, 10);
fresh[id] = true;
note();
Promise.resolve().then(function () { delete fresh[id]; });
return id;
}
function keyOf(base, id) { return id ? base + ':' + id : base; }
function made(id) {
var at = parseInt(String(id).split('.')[0], 36);
return isFinite(at) ? at : 0;
}
function has(base, id) {
if (!store || !id) return Promise.resolve(true);
var k = keyOf(base, id);
if (store.has) return store.has(k);
return store.keys().then(function (ks) {
if (store.degraded && store.degraded()) throw new Error('the store could not be asked');
return ks.indexOf(k) >= 0;
});
}
function del(k) { return store.del(k).then(function () { return k; }, function () { return null; }); }
function oldRead() {
try {
var o = JSON.parse(ls().getItem(OLD) || '{}'), out = {};
if (!o || typeof o !== 'object') return null;
Object.keys(o).forEach(function (base) {
var list = (Array.isArray(o[base]) ? o[base] : [o[base]]).filter(function (e) { return e && e.id; });
if (list.length) out[base] = list;
});
for (var i = 0, L = ls(), k, e; i < L.length; i++) {
k = L.key(i);
if (!k || k.indexOf(OLD + ':') !== 0) continue;
e = JSON.parse(L.getItem(k));
if (!e || !e.id || !e.base || (out[e.base] || []).some(function (x) { return x.id === e.id; })) continue;
(out[e.base] = (out[e.base] || []).concat([e])).sort(function (x, y) { return y.at - x.at; });
}
return out;
} catch (_) { return null; }
}
function oldWrite(o) {
try {
if (Object.keys(o).length) ls().setItem(OLD, JSON.stringify(o)); else ls().removeItem(OLD);
return true;
} catch (_) { return false; }
}
function wants(base, texts) {
try { return !!(opts.legacy && opts.legacy(base, texts)); } catch (_) { return true; }
}
function sameRecord(cur, rec) {
if (!cur) return false;
if (typeof rec.json === 'string') return cur.json === rec.json;
if (cur.name !== rec.name) return false;
return (cur.savedAt || 0) === (rec.savedAt || 0);
}
function park(base, wanted) {
return store.get(base).then(function (rec) {
if (!rec) return null;
var id = mint();
parking[id] = true;
var done = function () { delete parking[id]; note(); };
return store.put(keyOf(base, id), rec).then(function () {
var o = oldRead();
if (!o) throw new Error('the old keys\' places cannot be read');
var place = { id: id, name: rec.name || null, at: Date.now() };
o[base] = [place].concat(o[base] || []);
try { ls().setItem(OLD + ':' + id, JSON.stringify({ base: base, id: id, name: place.name, at: place.at })); } catch (_) {   }
if (!oldWrite(o)) throw new Error('no room to write its place down');
return store.delIf(base, function (cur) { return sameRecord(cur, rec); });
}).then(function (went) { done(); return went ? base : null; }, function (e) {
done();
if (/Quota/i.test(String(e && e.name)) && !wanted()) return store.delIf(base, function (cur) { return sameRecord(cur, rec); }).then(function (went) { return went ? base : null; });
throw e;
});
});
}
function find(base, id, name) {
if (!store) return Promise.resolve(null);
if (id) return store.get(keyOf(base, id)).then(function (rec) { return rec ? { key: keyOf(base, id), id: id, rec: rec } : null; });
return store.get(base).then(function (rec) {
var there = rec ? { key: base, id: null, rec: rec } : null;
if (rec && (name == null || rec.name === name)) return there;
var o = oldRead();
var went = ((o && o[base]) || []).filter(function (e) { return name == null || e.name === name; });
return went.reduce(function (found, e) {
return found.then(function (hit) {
return hit || store.get(keyOf(base, e.id)).then(function (moved) { return moved ? { key: keyOf(base, e.id), id: e.id, rec: moved } : null; });
});
}, Promise.resolve(null)).then(function (hit) { return hit || there; });
});
}
function places(base) {
if (!store) return Promise.resolve([]);
return store.keys().then(function (ks) {
var o = oldRead() || {}, went = (o[base] || []).map(function (e) { return e.id; }), out = [];
var ids = ks.filter(function (k) { return typeof k === 'string' && k.indexOf(base + ':') === 0; })
.map(function (k) { return k.slice(base.length + 1); })
.sort(function (x, y) { return made(y) - made(x); });
if (ks.indexOf(base) >= 0) out.push({ key: base, id: null });
went.forEach(function (id) { if (ids.indexOf(id) >= 0 && out.length < 8) out.push({ key: keyOf(base, id), id: id }); });
ids.forEach(function (id) { if (went.indexOf(id) < 0 && out.length < 8) out.push({ key: keyOf(base, id), id: id }); });
return out;
});
}
function sweep() {
if (!store) return Promise.resolve([]);
return store.keys().then(function (ks) {
var texts = opts.texts(), others = opts.held ? opts.held() : [], old = oldRead();
if (!texts || !others || !old) return [];
note();
var mine = holding(), now = Date.now(), dropped = false;
var asked = {}, wanted = function (base) { if (!(base in asked)) asked[base] = wants(base, texts); return asked[base]; };
Object.keys(old).forEach(function (base) {
var keep = old[base].filter(function (e) {
if (now - e.at < OLD_KEPT || wanted(base)) return true;
try { ls().removeItem(OLD + ':' + e.id); } catch (_) {}
return false;
});
if (keep.length !== old[base].length) dropped = true;
if (keep.length) old[base] = keep; else delete old[base];
});
if (dropped) oldWrite(old);
var named = function (id) {
if (mine.indexOf(id) >= 0 || others.indexOf(id) >= 0) return true;
for (var b in old) { if (old[b].some(function (e) { return e.id === id; })) return true; }
return texts.some(function (t) { return t.indexOf(id) >= 0; });
};
var gone = [], olds = [], spared = {};
ks.forEach(function (k) {
if (typeof k !== 'string') return;
bases.forEach(function (base) {
if (k === base) { if (store.delIf) olds.push(base); return; }
if (k.indexOf(base + ':') !== 0) return;
var id = k.slice(base.length + 1);
if (!id || named(id)) return;
if (loose.indexOf(base) >= 0 && wanted(base)) (spared[base] = spared[base] || []).push(id); else gone.push(k);
});
});
Object.keys(spared).forEach(function (base) {
spared[base].sort(function (x, y) { return made(y) - made(x); }).slice(8).forEach(function (id) { gone.push(keyOf(base, id)); });
});
return Promise.all([Promise.all(gone.map(del)),
Promise.all(olds.map(function (base) {
return park(base, function () { var t = opts.texts(); return !t || wants(base, t); }).catch(function () { return null; }); }))])
.then(function (r) { return r[0].concat(r[1]).filter(Boolean); });
}).catch(function () { return []; });
}
if (global.addEventListener) {
global.addEventListener('pagehide', function (e) {
if (e && e.persisted) return;
left = true;
if (opts.unhold) { try { opts.unhold(); } catch (_) {} }
});
var back = function () { if (left) { left = false; note(); } };
global.addEventListener('pageshow', back);
if (doc && doc.addEventListener) doc.addEventListener('visibilitychange', function () { if (doc.visibilityState === 'visible') back(); });
}
return { mint: mint, key: keyOf, note: note, has: has, find: find, places: places, sweep: sweep };
}
function wordsAway() { if (global.SkriblText && global.SkriblText.forget) global.SkriblText.forget(); }
function keepShown() {
var D = global.SkriblSavedDrafts, T = global.SkriblText;
if (T && T.words && T.words()) return false;
return D && D.keepShown ? D.keepShown() : false;
}
function keepLater(kind, payload, at, words, say) {
var D = global.SkriblSavedDrafts, STAYS = 'Couldn\u2019t keep it \u2014 it stays waiting';
if (words) { say(STAYS); return false; }
if (!D || !D.keep) return false;
var t = at ? new Date(at).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }) : '';
return D.keep(kind, 'From another tab' + (t ? ', ' + t : ''), payload).then(
function () { say(D.where() === 'account' ? 'Kept in your drafts' : 'Kept in Drafts on this browser'); return true; },
function (e) { say((e && e.message) || STAYS); return false; });
}
function again(o) {
var me = { n: 0, at: -1e12, t: 0, now: now, later: later, afresh: function () { clearTimeout(me.t); me.t = me.n = 0; } };
function now(sure, timed) {
if (!o.may() || (!sure && !timed && performance.now() - me.at < 30000) || o.moved()) return;
if (timed && o.down()) { wait(400); return; }
me.at = performance.now();
o.ask(!!sure);
}
function wait(ms) { me.t = setTimeout(function () { me.t = 0; now(false, true); }, ms); }
function later() { if (me.n < 3 && !me.t) wait([2000, 8000, 30000][me.n++]); }
document.addEventListener('visibilitychange', function () { if (document.visibilityState !== 'hidden') now(true); });
document.addEventListener('skribl:opened', function () { now(true); });
return me;
}
global.SkriblOtherTab = { slot: slot, done: function () { if (page) page.done(); }, heard: function () { return !!page && page.heard(); },
park: function () { return page ? page.park() : ''; },
unpark: function (k) { try { ls().removeItem(k); } catch (_) {} },
line: line, words: waitingWords, noRoom: NO_ROOM,
keepLater: keepLater, keepShown: keepShown, wordsAway: wordsAway, bytes: bytes, again: again };
})(window);
