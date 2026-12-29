
(function () {
'use strict';
var me = document.currentScript && document.currentScript.src;
var BASE = me ? me.replace(/lib\/wrappaper\.js(\?.*)?$/, 'papers/') : '/static/skribl/papers/';
var READY = { confetti: 'Confetti', stars: 'Stars', plaid: 'Plaid',
blooby: 'Blooby stars', hearts: 'Hearts', kraft: 'Kraft with string' };
var OFF = { lift: 'Lift', slide: 'Slide', peel: 'Peel', unwrap: 'Unwrap' };
var BEFORE = { still: 'Still', draws: 'Draws itself' };
var cur = null;
var seeN = 0;
var tuneT = null;
var offW = 'peel';
var beforeW = 'still';
var FADE = 1800, fadeMs = FADE;
function offOf(p) { return p && OFF[p.off] ? p.off : 'peel'; }
function fadeOf(p) {
var f = p ? p.fade : null;
return typeof f === 'number' && f >= 0 && f <= 4000 ? Math.round(f) : FADE;
}
function tuneOf(t) {
if (!t || typeof t !== 'object' || typeof t.data !== 'string' || t.data.indexOf('data:audio/') !== 0) return null;
var secs = +t.seconds;
if (!(secs > 0)) return null;
var o = { data: t.data, seconds: secs, name: typeof t.name === 'string' ? t.name.slice(0, 200) : '',
of: +t.of >= secs ? +t.of : secs };
if (typeof t.song === 'string' && t.song.indexOf('data:audio/') === 0) {
o.song = t.song;
o.start = Math.max(0, +t.start || 0);
o.end = Math.max(o.start, +t.end || 0);
if (t.tempo && typeof t.tempo === 'object') o.tempo = t.tempo;
}
return o;
}
function wavSeconds(buf) {
var v = new DataView(buf), rate = 0, i = 12;
while (i + 8 <= v.byteLength) {
var id = String.fromCharCode(v.getUint8(i), v.getUint8(i + 1), v.getUint8(i + 2), v.getUint8(i + 3));
var n = v.getUint32(i + 4, true);
if (id === 'fmt ' && i + 20 <= v.byteLength) rate = v.getUint32(i + 16, true);
if (id === 'data') return rate > 0 ? Math.min(n, v.byteLength - i - 8) / rate : 0;
i += 8 + n + (n & 1);
}
return 0;
}
function fetchTune(src) {
return fetch(src, { credentials: 'same-origin' }).then(function (r) { return r.ok ? r.blob() : null; })
.then(function (b) {
if (!b || !b.size) return null;
return Promise.all([b.arrayBuffer(), new Promise(function (res) {
var fr = new FileReader();
fr.onload = function () { res(fr.result); };
fr.onerror = function () { res(null); };
fr.readAsDataURL(b.type ? b : new Blob([b], { type: 'audio/wav' }));
})]);
})
.then(function (got) {
return got ? tuneOf({ data: got[1], seconds: wavSeconds(got[0]), name: 'Your tune' }) : null;
}, function () { return null; });
}
function beforeOf(p) { return p && p.before === 'draws' ? 'draws' : 'still'; }
function load(src) {
return new Promise(function (res) {
var img = new Image();
img.decoding = 'async';
img.onload = function () { res(img); };
img.onerror = function () { res(null); };
img.src = src;
});
}
function choose(name) {
if (!READY[name]) return Promise.resolve(false);
var pick = { name: name, img: null, ready: true };
cur = pick;
return load(BASE + name + '.webp').then(function (img) {
if (cur !== pick) return false;
if (!img) { cur = null; return false; }
pick.img = img;
return true;
});
}
function restore(p, src) {
if (!p || typeof p !== 'object') { cur = null; seeN = 0; offW = 'peel'; beforeW = 'still'; tuneT = null; fadeMs = FADE; return Promise.resolve(false); }
seeN = Math.max(0, Math.min(100, p.see | 0));
offW = offOf(p);
beforeW = beforeOf(p);
fadeMs = fadeOf(p);
tuneT = tuneOf(p.tune);
var tuneBack = p.tune === true && src
? fetchTune(src + '/tune').then(function (t) { if (t && !tuneT) tuneT = t; if (onTune) onTune(); }) : null;
var both = function (pp) { return tuneBack ? Promise.all([pp, tuneBack]).then(function (r) { return r[0]; }) : pp; };
if (p.ready && READY[p.ready]) return both(choose(p.ready));
if (!src) { cur = null; return Promise.resolve(false); }
var pick = { name: 'yours', img: null, ready: false, drawing: null };
cur = pick;
var rec = beforeW !== 'draws' ? null : fetch(src + '.json', { credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
return both(Promise.all([load(src), rec]).then(function (got) {
if (cur !== pick) return false;
if (!got[0]) { cur = null; return false; }
pick.img = got[0];
if (got[1] && typeof got[1] === 'object') pick.drawing = got[1];
return true;
}));
}
function on() { return !!(cur && cur.img); }
function over(canvas) {
if (!on() || !canvas) return canvas;
var c = canvas.getContext('2d');
c.save();
c.globalAlpha = 1 - seeN / 100;
c.imageSmoothingQuality = 'high';
c.drawImage(cur.img, 0, 0, canvas.width, canvas.height);
c.restore();
return canvas;
}
function picture(w, h) {
if (!on() || !(w > 0 && h > 0)) return null;
var k = Math.min(2, 2048 / Math.max(w, h));
var c = document.createElement('canvas');
c.width = Math.max(1, Math.round(w * k));
c.height = Math.max(1, Math.round(h * k));
var x = c.getContext('2d');
x.imageSmoothingQuality = 'high';
x.drawImage(cur.img, 0, 0, c.width, c.height);
return c.toDataURL('image/jpeg', 0.9);
}
function recOf() {
if (!on() || cur.ready) return null;
var p = cur.name === 'new' ? freshP : (cur.id ? got[cur.id] : cur);
return (p && p.drawing) || null;
}
function linesIn(rec) {
var f = rec && Array.isArray(rec.frames) ? rec.frames[0] : rec;
return !!(f && Array.isArray(f.strokes) && f.strokes.length);
}
function draws() { return on() && (cur.ready || linesIn(recOf())); }
function picOnly() { return on() && !cur.ready && !!recOf() && !linesIn(recOf()); }
function json() { return on() ? asIs() : null; }
function asIs() {
var p = { see: seeN };
if (cur.ready) p.ready = cur.name;
if (offW !== 'peel') p.off = offW;
if (beforeW === 'draws' && (!on() || draws())) p.before = 'draws';
if (tuneT) p.fade = fadeMs;
return p;
}
var CFG = window.SKRIBL_DRAFTS || {};
var API = CFG.api ? String(CFG.api).replace(/drafts\/?$/, 'papers') : null;
var mine = [];
var got = {};
var freshP = null;
var where = (CFG.signedIn && API) ? 'account' : 'device';
function heads() {
var h = { 'Content-Type': 'application/json' };
if (window.SKRIBL_CSRF_TOKEN) h['X-Skribl-CSRF'] = window.SKRIBL_CSRF_TOKEN;
return h;
}
function said(r) {
return r.json().then(function (d) { return (d && d.error) || ''; }, function () { return ''; })
.then(function (e) { throw new Error(e || 'Couldn’t keep the paper. Try again.'); });
}
function store() { return window.SkriblDraftStore || null; }
function localList() {
var st = store();
if (!st || !st.keys) return Promise.resolve([]);
return st.keys().then(function (ks) {
ks = ks.filter(function (k) { return typeof k === 'string' && k.indexOf('paper:') === 0; });
return Promise.all(ks.map(function (k) { return st.get(k).catch(function () { return null; }); }));
}).then(function (recs) {
return recs.filter(function (r) { return r && r.id && r.picture && r.thumb; })
.sort(function (a, b) { return (b.at || 0) - (a.at || 0); });
}, function () { return []; });
}
function thumbOf(img) {
var w = 240, h = Math.max(1, Math.round(240 * (img.naturalHeight || img.height) / (img.naturalWidth || img.width || 1)));
var c = document.createElement('canvas');
c.width = w; c.height = Math.min(h, 480);
var x = c.getContext('2d');
x.imageSmoothingQuality = 'high';
x.drawImage(img, 0, 0, c.width, c.height);
return c.toDataURL('image/jpeg', 0.85);
}
function post(rec) {
return fetch(API, { method: 'POST', credentials: 'same-origin', headers: heads(),
body: JSON.stringify({ picture: rec.picture, thumbnail: rec.thumb, drawing: rec.drawing || null }) })
.then(function (r) { return r.ok ? r.json() : said(r); });
}
function join() {
return localList().then(function (recs) {
return recs.reverse().reduce(function (p, rec) {
return p.then(function () {
return post(rec).then(function () {
var st = store();
return st && st.del ? st.del('paper:' + rec.id).catch(function () {}) : null;
}, function () {});
});
}, Promise.resolve());
});
}
function shelf() {
var list;
if (where === 'account') {
list = join().then(function () {
return fetch(API, { credentials: 'same-origin' });
}).then(function (r) {
if (r.status === 401) { where = 'device'; return localList(); }
return r.ok ? r.json().then(function (d) {
return (d.items || []).map(function (i) { return { id: i.id, thumb: i.thumbnail }; });
}) : mine;
}, function () { return mine; });
} else {
list = localList().then(function (recs) {
recs.forEach(function (r) { got[r.id] = { picture: r.picture, drawing: r.drawing || null }; });
return recs.map(function (r) { return { id: r.id, thumb: r.thumb }; });
});
}
return list.then(function (l) {
mine = l;
return { fresh: freshP, mine: mine.slice(), where: where };
});
}
function fetchMine(id) {
if (got[id]) return Promise.resolve(got[id]);
if (where !== 'account') return Promise.resolve(null);
return fetch(API + '/' + encodeURIComponent(id), { credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.json() : null; })
.then(function (d) {
if (!d || !d.picture) return null;
got[id] = { picture: d.picture, drawing: d.drawing || null };
return got[id];
}, function () { return null; });
}
function pickMine(id) {
var pick = { name: 'mine:' + id, img: null, ready: false, id: id };
cur = pick;
return fetchMine(id).then(function (p) {
if (cur !== pick) return false;
if (!p) { cur = null; return false; }
return load(p.picture).then(function (img) {
if (cur !== pick) return false;
if (!img) { cur = null; return false; }
pick.img = img;
return true;
});
});
}
function pickFresh() {
if (!freshP) return Promise.resolve(false);
var pick = { name: 'new', img: null, ready: false };
cur = pick;
return load(freshP.picture).then(function (img) {
if (cur !== pick) return false;
if (!img) { cur = null; return false; }
pick.img = img;
if (!freshP.thumb) freshP.thumb = thumbOf(img);
if (/^data:image\/png/.test(freshP.picture)) {
var c = document.createElement('canvas');
c.width = img.naturalWidth; c.height = img.naturalHeight;
c.getContext('2d').drawImage(img, 0, 0);
try { freshP.picture = c.toDataURL('image/jpeg', 0.9); } catch (e) {}
}
return true;
});
}
function pick(key) {
if (key === 'new') return pickFresh();
if (typeof key === 'string' && key.indexOf('mine:') === 0) return pickMine(key.slice(5));
return choose(key);
}
function fresh(p) {
if (!p || !p.picture) return Promise.resolve(false);
freshP = { picture: p.picture, thumb: p.thumb || null, drawing: p.drawing || null };
return pickFresh();
}
function save() {
if (!freshP) return Promise.resolve(null);
var rec = freshP;
var kept = (where === 'account')
? post(rec).then(function (d) { return d.id; })
: (function () {
var st = store();
if (!st) return Promise.reject(new Error('This browser can’t keep papers.'));
var id = 'd' + Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
return st.put('paper:' + id, { id: id, picture: rec.picture, thumb: rec.thumb, drawing: rec.drawing, at: Date.now() })
.then(function () { return id; });
}());
return kept.then(function (id) {
got[id] = { picture: rec.picture, drawing: rec.drawing };
mine.unshift({ id: id, thumb: rec.thumb });
if (freshP === rec) freshP = null;
if (cur && cur.name === 'new') { cur.name = 'mine:' + id; cur.id = id; }
return null;
}, function (e) { return (e && e.message) || 'Couldn’t keep the paper. Try again.'; });
}
function remove(id) {
var gone = (where === 'account')
? fetch(API + '/' + encodeURIComponent(id), { method: 'DELETE', credentials: 'same-origin', headers: heads() })
.then(function (r) { if (!r.ok && r.status !== 404) return said(r); })
: (store() ? store().del('paper:' + id) : Promise.resolve());
return gone.then(function () {
mine = mine.filter(function (m) { return m.id !== id; });
delete got[id];
if (cur && cur.id === id) cur = null;
return null;
}, function (e) { return (e && e.message) || 'Couldn’t delete the paper. Try again.'; });
}
function drawing() {
if (!on()) return null;
var p = cur.name === 'new' ? freshP : (cur.id ? got[cur.id] : null);
return { drawing: (p && p.drawing) || cur.drawing || null, picture: p ? p.picture : cur.img.src };
}
function bytesOf(p) {
var f = p && p.fresh && typeof p.fresh.picture === 'string' ? p.fresh.picture.length : 0;
var t = p && p.tune && typeof p.tune.data === 'string' ? p.tune.data.length : 0;
return f || t ? f + ':' + t : '';
}
function keep(o) {
if (o && o.media === false && owed && owed.at === gen) return owed.p;
if (!cur) return null;
var p = asIs();
if (cur.name === 'new' && freshP) p.fresh = { picture: freshP.picture, thumb: freshP.thumb, drawing: freshP.drawing };
else if (cur.id) p.mine = cur.id;
if (tuneT) p.tune = tuneT;
if (o && o.media === false && bytesOf(p)) {
p.left = bytesOf(p);
delete p.fresh;
delete p.tune;
}
return p;
}
var owed = null;
function restoreKept(p) {
owed = p.left ? { p: p, at: gen } : null;
seeN = Math.max(0, Math.min(100, p.see | 0));
offW = offOf(p);
beforeW = beforeOf(p);
fadeMs = fadeOf(p);
tuneT = tuneOf(p.tune);
if (p.fresh && p.fresh.picture) return fresh(p.fresh);
if (typeof p.mine === 'string') return pickMine(p.mine);
return null;
}
var onTune = null;
var gen = 0, wholeP = null;
function changes(f) { return function () { gen++; return f.apply(null, arguments); }; }
window.SkriblWrapPaper = {
READY: READY,
OFF: OFF,
BEFORE: BEFORE,
choose: changes(choose),
restore: changes(function (p, src) {
var r = (p && typeof p === 'object') ? restoreKept(p) : null;
return r || restore(p, src);
}),
none: changes(function () { cur = null; seeN = 0; offW = 'peel'; beforeW = 'still'; tuneT = null; fadeMs = FADE; }),
see: changes(function (n) { seeN = Math.max(0, Math.min(100, Math.round(+n) || 0)); }),
off: changes(function (w) { offW = OFF[w] ? w : 'peel'; }),
before: changes(function (w) { beforeW = BEFORE[w] ? w : 'still'; }),
recording: function () { var p = json(); return p && p.before ? recOf() : null; },
tune: function () { return on() ? tuneT : null; },
setTune: changes(function (t) { tuneT = tuneOf(t); return !!tuneT; }),
fade: changes(function (ms) { fadeMs = Math.max(0, Math.min(4000, Math.round(+ms) || 0)); }),
onTune: function (f) { onTune = typeof f === 'function' ? f : null; },
on: on,
over: over,
picture: picture,
json: json,
keep: keep,
heavy: function () { return !!bytesOf(keep()); },
whole: function () {
var p = keep();
if (!bytesOf(p)) return (wholeP = null);
var lite = JSON.stringify(keep({ media: false }));
if (!wholeP || wholeP.lite !== lite || wholeP.fresh !== freshP || wholeP.tune !== tuneT)
wholeP = { lite: lite, fresh: freshP, tune: tuneT, text: JSON.stringify(p) };
return wholeP.text;
},
merge: function (lite, full, at) {
if (!lite || !lite.left || !full || bytesOf(full) !== lite.left || gen !== at) return false;
gen++;
var r = restoreKept(full);
if (!r) restore(full);
return true;
},
gen: function () { return gen; },
waiting: function () { return !!(owed && owed.at === gen); },
shelf: shelf,
pick: changes(pick),
fresh: changes(fresh),
save: save,
remove: changes(remove),
drawing: drawing,
list: function () { return { fresh: freshP ? freshP.thumb : null, mine: mine.slice() }; },
state: function () {
var name = cur ? cur.name : null, can = on() ? draws() : null;
return { name: name, label: !cur ? '' : READY[name] || (name === 'new' ? 'New' : 'Yours'), see: seeN, off: offW,
before: beforeW === 'draws' && can !== false ? 'draws' : 'still', draws: can,
photo: can === false && picOnly(),
fresh: !!freshP, mine: mine.length, where: where,
tune: tuneT ? { name: tuneT.name, seconds: tuneT.seconds, of: tuneT.of } : null, fade: fadeMs };
}
};
})();
