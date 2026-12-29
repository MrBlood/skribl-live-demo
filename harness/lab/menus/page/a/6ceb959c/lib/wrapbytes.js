
(function (global) {
'use strict';
function why(e) { return e ? ((e.name || 'Error') + (e.message ? ': ' + e.message : '')) : 'unknown'; }
function alike(a, b) {
if (a === b) return true;
if (!a || !b) return false;
var ks = Object.keys(a);
return ks.length === Object.keys(b).length && ks.every(function (k) {
return a[k] === b[k] || (typeof a[k] === 'object' && JSON.stringify(a[k]) === JSON.stringify(b[k]));
});
}
function same(a, b) {
return !!a && !!b && a.picture === b.picture && a.thumb === b.thumb && a.drawing === b.drawing && alike(a.tune, b.tune);
}
function whole(lite, json) {
var full = null;
try { full = json ? JSON.parse(json) : null; } catch (e) { full = null; }
if (!full || !lite) return null;
var out = Object.assign({}, lite);
delete out.left;
if (full.fresh) out.fresh = full.fresh;
if (full.tune) out.tune = full.tune;
return out;
}
function keeper(cfg) {
var kept = null;
var put = null;
var state = 'none';
var owed = null;
var asking = null;
var mute = null;
function W() { return global.SkriblWrapPaper; }
function S() { return global.SkriblDraftStore; }
function key(id) { return cfg.bytes().key(cfg.base, id); }
function sig() {
var p = W() ? W().keep() : null, f = p && p.fresh;
return p ? { picture: (f && f.picture) || null, thumb: (f && f.thumb) || null, drawing: (f && f.drawing) || null, tune: p.tune || null } : null;
}
function isOwed() { return !!(owed && W() && W().gen() === owed.gen); }
function forget() {
mute = null;
if (kept && same(kept.sig, sig())) {
if (put && !same(put.sig, kept.sig)) put = null;
return;
}
kept = put = owed = null;
state = 'none';
cfg.sweep();
}
function say() {
if (!W()) return mute;
var paper = W() ? W().keep({ media: false }) : null, id = null, to = null;
if (paper && paper.left && isOwed()) { id = owed.id; to = owed.to; }
else if (paper && paper.left && cfg.bytes()) {
if (kept && same(kept.sig, sig())) id = kept.id;
else if (kept && !kept.away) { paper = kept.lite; id = kept.id; }
else if (put && same(put.sig, sig())) to = put.id;
}
if (!paper) return null;
var out = { paper: paper };
if (id) out.id = id; else if (to) out.to = to;
return out;
}
function store(again) {
if (!S() || !W() || !cfg.bytes() || isOwed()) return;
var text = W().whole();
if (!text) {
if (kept) kept.away = true;
if (put || state !== 'none') {
put = null; state = 'none';
cfg.sweep(); cfg.changed();
}
return;
}
var is = sig();
if (put && same(put.sig, is)) return;
var had = !!(kept && same(kept.sig, is));
if (had) kept.away = false;
var own = had && !kept.id;
if (own && Date.now() < kept.ownAt) return;
if (had && !own && !again && !kept.missing) {
if (put) { put = null; cfg.sweep(); }
if (state !== 'durable') { state = 'durable'; cfg.changed(); }
return;
}
var mine = put = { id: (had && !own) ? kept.id : cfg.bytes().mint(), sig: is, lite: W().keep({ media: false }), quiet: own };
if (!own) state = 'saving';
S().put(key(mine.id), { json: text }).then(function () {
if (put !== mine) return;
put = null; kept = mine; state = 'durable';
cfg.changed();
cfg.name();
cfg.sweep();
}, function (e) {
if (put !== mine) return;
put = null;
if (kept && kept.id === mine.id) kept.missing = true;
if (!mine.quiet) state = 'failed';
cfg.changed();
console.error('[skribl] the wrapping paper: store write failed: ' + why(e));
});
}
function bring(w) {
var lite = w && w.paper;
kept = put = owed = null;
state = 'none';
mute = !W() && lite ? Object.assign({ paper: lite }, w.id ? { id: w.id } : w.to ? { to: w.to } : null) : null;
if (mute) setTimeout(function () { cfg.missed(false); });
if (!W()) return;
W().restore(lite);
if (!lite || !lite.left) return;
owed = { gen: W().gen(), id: w.id || null, to: (!w.id && w.to) || null, lite: lite };
if (!S() || !cfg.bytes()) return;
cfg.asked();
seek();
}
function seek() {
if (!owed || !S() || !cfg.bytes()) return;
var gen = owed.gen, id = owed.id, to = owed.to, lite = owed.lite;
function lay(rec) {
var w = whole(lite, rec && rec.json);
return !!w && W().merge(lite, w, gen);
}
function laid(from) {
owed = null;
state = 'durable';
kept = { id: from || null, sig: sig(), lite: W().keep({ media: false }), ownAt: Date.now() + 3000 };
cfg.back();
if (from && from !== id) { cfg.note(); cfg.name(); }
if (!from) setTimeout(function () { store(); }, 3100);
cfg.changed();
return true;
}
var no = null;
var found = (id || to)
? S().get(key(id || to)).then(function (rec) { return lay(rec) && laid(id || to); })
: (cfg.places ? cfg.places() : cfg.bytes().places(cfg.base)).then(function (list) {
return list.reduce(function (sofar, place) {
return sofar.then(function (ok) {
return ok || (place.rec ? Promise.resolve(place.rec) : S().get(place.key)).then(function (rec) { return lay(rec) && laid(place.id); },
function (e) { no = e; return false; });
});
}, Promise.resolve(false)).then(function (ok) { if (!ok && no) throw no; return ok; });
});
var none = false;
var mine = asking = found.then(function (ok) { if (!ok) none = true; },
function (e) { console.error('[skribl] the wrapping paper: could not be read: ' + why(e)); })
.then(function () {
if (asking !== mine) return;
asking = null;
if (isOwed()) cfg.missed(none);
});
}
function there() {
var was = kept;
if (!was || !was.id || state !== 'durable' || put || !cfg.bytes()) return [];
return [cfg.bytes().has(cfg.base, was.id).then(function (is) { if (!is && kept === was && !put) store(true); })];
}
return { say: say, store: store, bring: bring, seek: seek, forget: forget, there: there, owed: function () { return !!mute || isOwed(); },
state: function () { return state; }, seeking: function () { return asking; },
kept: function () { return (kept && kept.id) || null; }, writing: function () { return !!put; },
ids: function () { return [kept && kept.id, put && put.id, owed && owed.id, mute && (mute.id || mute.to)].filter(Boolean); } };
}
global.SkriblWrapBytes = { keeper: keeper, whole: whole };
})(window);
