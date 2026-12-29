
(function (global) {
'use strict';
function shownTitle(t) {
return !t || t === 'Untitled Skribl' ? (global.SKRIBL_WORDS || {}).untitled || 'Untitled Skribl' : t;
}
var doc = global.document;
var cfg = global.SKRIBL_DRAFTS || {};
var LIMIT = cfg.limit || 25;
var THUMB_W = 240;
function jsonHeaders() {
var h = { 'Content-Type': 'application/json' };
if (global.SKRIBL_CSRF_TOKEN) h['X-Skribl-CSRF'] = global.SKRIBL_CSRF_TOKEN;
return h;
}
var NO_SIGNAL = 'That didn\u2019t reach us. Check your connection and try again.';
function reach(url, init) {
return fetch(url, init).catch(function () { throw new Error(NO_SIGNAL); });
}
function failWith(r) {
return r.json().catch(function () { return {}; }).then(function (d) {
var e = new Error(d.error || ('The drafts service answered ' + r.status + '.'));
e.conflict = !!d.conflict;
throw e;
});
}
var server = {
where: 'account',
list: function () {
return reach(cfg.api, { credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.json() : failWith(r); })
.then(function (d) { return d.items || []; });
},
load: function (id) {
return reach(cfg.api + '/' + encodeURIComponent(id), { credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.json() : failWith(r); });
},
save: function (id, body) {
return reach(id ? cfg.api + '/' + encodeURIComponent(id) : cfg.api, {
method: id ? 'PUT' : 'POST', credentials: 'same-origin',
headers: jsonHeaders(), body: JSON.stringify(body)
}).then(function (r) { return r.ok ? r.json() : failWith(r); });
},
remove: function (id) {
return reach(cfg.api + '/' + encodeURIComponent(id), {
method: 'DELETE', credentials: 'same-origin', headers: jsonHeaders()
}).then(function (r) { if (!r.ok && r.status !== 404) return failWith(r); });
}
};
var IDX = 'saved:index';
function store() {
if (!global.SkriblDraftStore) throw new Error('This browser cannot keep drafts.');
return global.SkriblDraftStore;
}
function readIndex() {
return store().get(IDX).then(function (v) { return (v && v.items) || []; });
}
function byNewest(a, b) { return String(b.updatedAt || '').localeCompare(String(a.updatedAt || '')); }
function recover(items) {
if (!store().keys) return Promise.resolve(items);
return store().keys().then(function (ks) {
var have = {}, known = {};
ks.forEach(function (k) { have[k] = true; });
var kept = items.filter(function (i) { return have['saved:' + i.id]; });
var pruned = kept.length !== items.length;
items = kept;
items.forEach(function (i) { known['saved:' + i.id] = true; });
var lost = ks.filter(function (k) {
return typeof k === 'string' && k.indexOf('saved:') === 0 && k !== IDX && !known[k];
});
if (!lost.length) {
if (!pruned) return items;
return store().put(IDX, { items: items }).then(function () { return items; },
function () { return items; });
}
return Promise.all(lost.map(function (k) {
return store().get(k).catch(function () { return null; });
})).then(function (recs) {
var back = recs.filter(function (r) { return r && r.id && r.payload; }).map(function (r) {
return { id: r.id, kind: r.kind === 'flip' ? 'flip' : 'pad', title: r.title || 'Untitled Skribl',
thumbnail: r.thumbnail || null, createdAt: r.savedAt || null, updatedAt: r.savedAt || null };
});
if (!back.length && !pruned) return items;
var all = items.concat(back).sort(byNewest);
return store().put(IDX, { items: all }).then(function () { return all; },
function () { return all; });
});
}, function () { return items; });
}
var local = {
where: 'browser',
list: function () { return readIndex().then(recover); },
load: function (id) {
return store().get('saved:' + id).then(function (rec) {
if (!rec) throw new Error('Draft not found.');
return rec.updatedAt ? rec : Object.assign({ updatedAt: rec.savedAt || null }, rec);
});
},
save: function (id, body) {
return readIndex().then(function (items) {
var now = new Date().toISOString();
var existing = id ? items.filter(function (i) { return i.id === id; })[0] : null;
if (existing && body.baseUpdatedAt && existing.updatedAt && existing.updatedAt !== body.baseUpdatedAt) {
var changed = new Error('This draft changed in another tab.');
changed.conflict = true;
throw changed;
}
if (!existing && items.length >= LIMIT) {
throw new Error('Your drafts are full. Delete one to make room for this one.');
}
var sum = {
id: existing ? existing.id : ('b' + Date.now().toString(36) + Math.random().toString(36).slice(2, 8)),
kind: body.kind, title: body.title || 'Untitled Skribl', thumbnail: body.thumbnail || null,
createdAt: existing ? existing.createdAt : now, updatedAt: now
};
var rest = items.filter(function (i) { return i.id !== sum.id; });
return store().put('saved:' + sum.id, { id: sum.id, kind: sum.kind, title: sum.title, payload: body.payload,
thumbnail: sum.thumbnail, savedAt: sum.updatedAt })
.then(function () { return store().put(IDX, { items: [sum].concat(rest) }); })
.then(function () { return sum; });
});
},
remove: function (id) {
return readIndex().then(function (items) {
return store().del('saved:' + id).then(function () {
return store().put(IDX, { items: items.filter(function (i) { return i.id !== id; }) });
});
});
}
};
var backend = (cfg.signedIn && cfg.api) ? server : local;
var studio = !!cfg.studio && !global.SKRIBL_REWRAP && !global.SKRIBL_REEDIT;
var thin = null;
var keepRun = null, keepMore = false, lookedUp = false, leaving = false;
var cur = { id: null };
var KEPT_HERE = 'Kept on this device. ';
function selfKeeps() { return !!(opts && studio && backend === server); }
var WHO = cfg.who || '1';
function owed(v) {
try {
var k = heldKey() + '.owed', is = global.localStorage.getItem(k), mine = is === WHO || is === '1';
if (v === undefined) return mine || !!cur.owes;
cur.owes = !!v;
if (v) global.localStorage.setItem(k, WHO); else if (mine) global.localStorage.removeItem(k);
} catch (e) {}
return false;
}
function pieceKey(p) {
var from = born(p), t = from == null ? begins(p) || work(p) : '', h = 0, was = !cur.id && heldWas();
for (var i = 0; i < t.length; i++) h = (h * 31 + t.charCodeAt(i)) | 0;
function named(id) { return [opts.kind, id || '', from == null ? 'h' + h : from].join(':'); }
return was && queued(named(was.id)) ? named(was.id) : named(cur.id);
}
function queue(then) {
return (global.SkriblToStudio ? Promise.resolve() : global.skriblLoadVendor ? global.skriblLoadVendor('tostudio') : Promise.reject(new Error('no queue here')))
.then(function () { return then(global.SkriblToStudio); });
}
function line(k) {
try { return JSON.parse(global.localStorage.getItem('skribl.drafts.tostudio')).filter(function (n) { return n.k === k && n.who === WHO; })[0] || {}; } catch (e) { return {}; }
}
function queued(k) { var n = line(k); return !!n.k && !n.id; }
function park() {
var T = global.SkriblOtherTab, k;
if (!selfKeeps() || !owed() || cur.parked || !T || !T.park || (opts.hasContent && !opts.hasContent())) return;
try { k = pieceKey(opts.serialize()); } catch (e) { k = null; }
if (k && !queued(k)) cur.parked = T.park();
}
function unpark(c) {
if (c.parked) global.SkriblOtherTab.unpark(c.parked);
c.parked = '';
}
function selfMark(v, c) {
try {
var k = heldKey() + '.self', id = (c || cur).id || '';
if (v === undefined) return !!id && global.localStorage.getItem(k) === id;
if (v && id) global.localStorage.setItem(k, id);
else if (!v && global.localStorage.getItem(k) === id) global.localStorage.removeItem(k);
} catch (e) {}
return false;
}
function took(p) { var k = p && p.takes && p.takes[0]; return k && typeof k.at === 'number' ? k.at : null; }
function wrote(p) { var b = p && p.bloob; return b && typeof b.at === 'number' ? b.at : null; }
function born(p) { var t = took(p), w = wrote(p); return t == null ? w : w == null ? t : Math.min(t, w); }
function begins(p) {
var st = p && p.frames && p.frames[0] && p.frames[0].strokes;
if (!st || !st.length || typeof st[0] !== 'object') return null;
return JSON.stringify(st.slice(0, 12).map(function (q) { return [q.x, q.y, q.t]; }));
}
function sameStart(a, b) {
if (!a || !b) return false;
var ka = took(a), kb = took(b), wa = wrote(a);
if (wa != null && wa === wrote(b)) return true;
if (ka != null && kb != null) return ka === kb;
var x = begins(a);
return !!x && x === begins(b);
}
function typedName() { var el = nameField(); return el && el.value ? el.value.trim() : ''; }
function moment(v) { return String(v || '').replace(/(\+00:00|Z)$/, ''); }
function keepSelf(quiet) {
if (!selfKeeps()) return Promise.resolve(null);
if (keepRun) { keepMore = true; return keepRun; }
var mine = keepRun = until(function () { return opts.busy && opts.busy(); }).then(function () { return keepOnce(quiet); }).then(function (r) {
if (keepRun === mine) keepRun = null;
if (keepMore) { keepMore = false; return keepSelf(); }
return r;
});
return mine;
}
function keepOnce(quiet) {
if (opts.hasContent && !opts.hasContent()) return Promise.resolve(null);
if (late()) {
owed(true);
if (!leaving && quiet !== true) opts.toast(KEPT_HERE + 'Your Studio gets it when its ' + late() + ' is back.');
return Promise.resolve(null);
}
var c = cur, payload, w, k, as;
try { payload = opts.serialize(); w = work(payload); k = pieceKey(payload); as = line(k); } catch (e) { return Promise.resolve(null); }
if (!c.id && as.id) { c.id = as.id; c.base = as.base; c.only = true; held(as.id); selfMark(true); }
if (c.id && w === c.work) { settled(c, k); return Promise.resolve(c.id); }
owed(true);
var typed = typedName(), name = global.SkriblName && global.SkriblName.get(), pic = thumbFrom(opts.thumbnail && opts.thumbnail());
return takeUp(c, payload, w).then(function () {
if (c.id && w === c.work) { settled(c, k); return c.id; }
return keepWrite(c, k, { kind: opts.kind, title: typed || c.title || name || 'Untitled Skribl', payload: payload, thumbnail: pic }, w, true, quiet === true);
});
}
function settled(c, k) {
if (!selfKeeps()) return;
if (c === cur) owed(false);
unpark(c);
if (k && queued(k)) queue(function (Q) { Q.gone(k); }).catch(function () {   });
}
function takeUp(c, payload, w) {
if (c.id || lookedUp) return Promise.resolve();
lookedUp = true;
var was = heldWas();
if (!was) return Promise.resolve();
return backend.load(was.id).then(function (rec) {
if (c.id || !sameStart(rec.payload, payload)) return;
var same = false;
try { same = work(rec.payload) === w; } catch (e) {}
if (!was.base && !same) return;
c.id = was.id;
c.base = was.base || rec.updatedAt || null;
c.only = selfMark(undefined, c);
c.title = rec.title || null;
if (same) c.work = w;
if (c === cur && !typedName() && rec.title && global.SkriblName) global.SkriblName.set(rec.title);
}, function (e) { if (e && e.message === NO_SIGNAL) lookedUp = false; });
}
function keepWrite(c, k, body, w, again, quiet) {
var was = c.id, title = body.title, maybe = was ? null : heldWas();
delete body.baseUpdatedAt;
if (was && c.base) body.baseUpdatedAt = c.base;
function landed(sum) {
c.id = sum.id;
c.base = sum.updatedAt || null;
if (!was) c.only = true;
c.title = sum.title || title;
c.work = w;
if (c === cur) { held(sum.id); selfMark(!!c.only); filed(); }
settled(c, k);
return sum.id;
}
return backend.save(was, body).then(landed, function (e) {
if (was && again && /not found/i.test(e.message)) { c.id = null; c.base = null; return keepWrite(c, k, body, w, false, quiet); }
if (was && e.conflict) {
delete body.baseUpdatedAt;
body.title = title + ' (copy)';
was = maybe = null;
return backend.save(null, body).then(function (sum) {
opts.toast('This draft changed on another device, so yours was saved as a copy.');
return landed(sum);
}, notKept);
}
return notKept(e);
});
function notKept(e) {
var m = e && e.message ? e.message : '';
if (c === cur) owed(true);
if (!leaving && !quiet) {
opts.toast(KEPT_HERE + (m === NO_SIGNAL ? 'Your Studio gets it when you\u2019re back online.' : /full/i.test(m) ? m : 'It couldn\u2019t be saved to your Studio just now.'));
}
return queue(function (Q) {
return Q.keep(k, WHO, { kind: body.kind, title: body.title, payload: body.payload, thumbnail: body.thumbnail, id: was, base: body.baseUpdatedAt || null, held: maybe });
}).then(function (kept) { if (kept) unpark(c); return null; }, function () { return null; });
}
}
if (studio && backend === server) {
var flush = function () {
if (!opts) return;
queue(function (Q) {
return Q.flush({ who: WHO, owed: owed, save: backend.save, load: backend.load, same: sameStart,
again: function () { lookedUp = false; return keepSelf(true); }, say: function (m) { opts.toast(m); } });
}).catch(function () { if (owed()) keepSelf(true); });
};
global.addEventListener('online', flush);
global.setTimeout(flush, 3000);
global.addEventListener('pageshow', function () { leaving = false; });
doc.addEventListener('click', function (e) {
var b = e.target && e.target.closest ? e.target.closest('.editor-back') : null;
if (!b || e.defaultPrevented) return;
e.preventDefault();
leaving = true;
var run = keepRun || keepSelf(), landed = false;
var went = false, go = function () { if (!went) { went = true; if (!landed) owed(true); global.history.back(); } };
var done = function () { landed = true; go(); };
run.then(done, done);
global.setTimeout(go, 2000);
}, true);
}
function thumbFrom(canvas) {
if (!canvas || !canvas.width) return null;
try {
var t = doc.createElement('canvas');
t.width = THUMB_W;
t.height = Math.max(1, Math.round(canvas.height * THUMB_W / canvas.width));
var x = t.getContext('2d');
x.fillStyle = '#0d0f14';
x.fillRect(0, 0, t.width, t.height);
x.drawImage(canvas, 0, 0, t.width, t.height);
return t.toDataURL('image/jpeg', 0.72);
} catch (e) { return null; }
}
function ago(iso) {
if (!iso) return '';
var t = Date.parse(/Z|[+-]\d\d:\d\d$/.test(iso) ? iso : iso + 'Z');
if (isNaN(t)) return '';
if (global.SkriblPosted && global.SkriblPosted.ago) return global.SkriblPosted.ago(t);
var s = Math.max(0, (Date.now() - t) / 1000);
if (s < 60) return 'just now';
if (s < 3600) return Math.floor(s / 60) + 'm ago';
if (s < 86400) return Math.floor(s / 3600) + 'h ago';
if (s < 86400 * 7) return Math.floor(s / 86400) + 'd ago';
return new Date(t).toLocaleDateString();
}
function el(tag, cls, text) {
var e = doc.createElement(tag);
if (cls) e.className = cls;
if (text != null) e.textContent = text;
return e;
}
var sheet = null, scrim = null, listEl = null, opts = null, opener = null, thisPic = null;
function build() {
scrim = el('div', 'sdrafts-scrim');
scrim.hidden = true;
sheet = el('div', 'sdrafts-sheet');
sheet.id = 'savedDraftsSheet';
sheet.hidden = true;
sheet.setAttribute('role', 'dialog');
sheet.setAttribute('aria-modal', 'true');
sheet.setAttribute('aria-label', 'Your drafts');
var head = el('div', 'sdrafts-head');
var h = el('h2', 'sdrafts-title', 'Your drafts');
var close = el('button', 'sdrafts-close');
close.type = 'button';
close.setAttribute('aria-label', 'Close');
if (global.SkriblMarks) global.SkriblMarks.into(close, 'close', '\u2715'); else close.textContent = '\u2715';
close.addEventListener('click', hide);
head.appendChild(h);
head.appendChild(close);
var sub = el('p', 'sdrafts-sub', backend.where === 'account'
? 'Saved to your account, on every device you sign in on.'
: 'Saved on this browser only.');
listEl = el('div', 'sdrafts-list');
if (typeof global.ResizeObserver === 'function') new global.ResizeObserver(lane).observe(listEl);
var movers = doc.querySelector('.menu-movers');
var nameBtn = movers && movers.querySelector('[data-drafts-slot="name"]');
var fileBtns = movers ? [].slice.call(movers.querySelectorAll('[data-drafts-slot="file"]')) : [];
var mine = el('div', 'sdrafts-this');
thisPic = el('span', 'sdrafts-thumb sdrafts-this-thumb');
thisPic.setAttribute('aria-hidden', 'true');
var saveNow = el('button', 'sdrafts-save', 'Save');
saveNow.type = 'button';
saveNow.setAttribute('aria-label', 'Save this drawing to your drafts');
saveNow.addEventListener('click', function () {
if (asks()) hide();
saveAsking().then(function (sum) { if (sum && !sheet.hidden) refresh(); });
});
mine.appendChild(thisPic);
if (nameBtn) { nameBtn.addEventListener('click', hide, true); mine.appendChild(nameBtn); }
mine.appendChild(saveNow);
var savedLbl = el('h3', 'sdrafts-label', 'Saved drafts');
var files = el('div', 'sdrafts-files');
fileBtns.forEach(function (b) { b.addEventListener('click', hide, true); files.appendChild(b); });
var grab = el('div', 'sdrafts-grab');
grab.setAttribute('aria-hidden', 'true');
sheet.appendChild(grab);
sheet.appendChild(head);
sheet.appendChild(mine);
sheet.appendChild(savedLbl);
sheet.appendChild(sub);
sheet.appendChild(listEl);
if (fileBtns.length) {
sheet.appendChild(el('h3', 'sdrafts-label', 'As a file'));
sheet.appendChild(files);
}
doc.body.appendChild(scrim);
doc.body.appendChild(sheet);
scrim.addEventListener('click', hide);
if (window.SkriblSheetSwipe) window.SkriblSheetSwipe.attach(sheet, { handle: grab, close: hide });
sheet.addEventListener('keydown', function (e) { if (e.key === 'Escape') { e.stopPropagation(); hide(); } });
}
function hide() {
if (!sheet || sheet.hidden) return;
if (global.SkriblModal) global.SkriblModal.close(sheet);
var gone = function () { sheet.hidden = true; scrim.hidden = true; };
if (global.SkriblSheetSwipe) global.SkriblSheetSwipe.slideOut(sheet, { fade: [scrim], done: gone });
else gone();
}
var disarmers = [];
function disarmOthers(keep) {
disarmers.forEach(function (d) { if (d !== keep) d(); });
}
function stalled() {
return backend === local && global.SkriblDraftStore && global.SkriblDraftStore.degraded
&& global.SkriblDraftStore.degraded();
}
var STALLED = 'This browser\u2019s storage is slow to answer. Drafts you save now are kept, and older ones will show when it answers.';
function render(items) {
listEl.textContent = '';
disarmOthers(null);
disarmers = [];
if (stalled()) listEl.appendChild(el('p', 'sdrafts-stalled', STALLED));
if (!items.length) {
listEl.appendChild(el('p', 'sdrafts-empty',
'No saved drafts yet. Save this one with Save, above.'));
return;
}
var card = el('div', 'sdrafts-card');
listEl.appendChild(card);
items.forEach(function (it) {
var row = el('div', 'sdrafts-row');
var openBtn = el('button', 'sdrafts-open');
openBtn.type = 'button';
openBtn.setAttribute('data-draft-id', it.id);
var pic = el('span', 'sdrafts-thumb');
if (it.thumbnail) {
var img = doc.createElement('img');
img.alt = '';
img.src = it.thumbnail;
pic.appendChild(img);
}
var words = el('span', 'sdrafts-words');
var name = el('span', 'sdrafts-name', shownTitle(it.title));
var other = it.kind !== opts.kind;
var meta = el('span', 'sdrafts-meta', (it.kind === 'flip' ? 'Flip' : 'Pad') + ' \u00B7 ' + ago(it.updatedAt)
+ (other ? ' \u00B7 opens in ' + (it.kind === 'flip' ? 'Flip' : 'Pad') : ''));
words.appendChild(name);
words.appendChild(meta);
openBtn.appendChild(pic);
openBtn.appendChild(words);
var metaText = meta.textContent;
openBtn.addEventListener('click', function () {
disarmOthers(null);
openDraft(it, function (w) {
meta.textContent = w || metaText;
return meta.isConnected && !sheet.hidden;
});
});
row.appendChild(openBtn);
rowEnd(row, it, {
open: function () { openBtn.click(); },
meta: meta,
disarmers: disarmers,
float: true,
remove: function () {
var at = Array.prototype.indexOf.call(listEl.querySelectorAll('.sdrafts-row'), row);
var hadFocus = row.contains(document.activeElement);
return backend.remove(it.id).then(function () {
if (cur.id === it.id) cur.id = null;
return refresh();
}).then(function () {
if (!hadFocus || sheet.hidden) return;
var rows = listEl.querySelectorAll('.sdrafts-row');
var next = rows[Math.min(at, rows.length - 1)];
var target = (next && next.querySelector('.sdrafts-open')) || sheet.querySelector('.sdrafts-close');
if (target) target.focus();
});
}
});
card.appendChild(row);
});
lane();
}
function lane() {
if (listEl) listEl.classList.toggle('sdrafts-scrolls', listEl.scrollHeight > listEl.clientHeight + 1);
}
var listSeq = 0;
function refresh() {
var mine = ++listSeq;
listEl.textContent = '';
listEl.appendChild(el('p', 'sdrafts-empty', 'Loading\u2026'));
return backend.list().then(function (items) {
if (mine === listSeq) render(items);
}, function (e) {
if (mine !== listSeq) return;
listEl.textContent = '';
listEl.appendChild(el('p', 'sdrafts-empty', e.message));
var again = el('button', 'sdrafts-retry', 'Try again');
again.type = 'button';
again.addEventListener('click', refresh);
listEl.appendChild(again);
});
}
function paintThis() {
if (!thisPic) return;
thisPic.textContent = '';
var src = thumbFrom(opts.thumbnail && opts.thumbnail());
if (!src) return;
var img = doc.createElement('img');
img.alt = '';
img.src = src;
thisPic.appendChild(img);
}
function show(from) {
if (!opts) return;
if (!sheet) build();
opener = from || null;
if (global.SkriblSheetSwipe) global.SkriblSheetSwipe.cancelSlide(sheet);
paintThis();
sheet.hidden = false;
scrim.hidden = false;
if (global.SkriblSheetSwipe) global.SkriblSheetSwipe.slideIn(sheet);
if (global.SkriblModal) global.SkriblModal.open(sheet, opener);
refresh();
}
function handOff(it) {
var url = opts.otherUrl && opts.otherUrl();
if (!url) return;
global.location.href = url + (url.indexOf('?') >= 0 ? '&' : '?') + 'draft=' + encodeURIComponent(it.id);
}
var opening = null, forgot = {};
function openDraft(it, say) {
if (it.kind !== opts.kind) { hide(); handOff(it); return; }
if (opening && Date.now() - opening.at < 20000) return;
var mine = opening = { at: Date.now() };
var keep = !!(opts.hasContent && opts.hasContent());
if (keep && say) say('Keeping your drawing in Drafts\u2026');
(keep ? keepFirst() : Promise.resolve()).then(function () {
return backend.load(it.id);
}).then(function (rec) {
if (opening !== mine) return;
opening = null;
if (say) say('');
hide();
opts.load(rec.payload);
adopt(it.id, rec);
opts.toast('Opened \u201C' + shownTitle(rec.title) + '\u201D'
+ (keep ? '. The drawing you had open is in Drafts.' : ''));
}, function (e) {
if (opening !== mine) return;
opening = null;
var w = (e && e.message ? e.message + ' ' : '') + (keep ? 'Nothing was replaced.' : '');
if (!(say && say(w))) opts.toast(w);
});
}
function save() {
if (opts.busy && opts.busy()) { opts.toast('Preparing media \u2014 try again in a moment'); return Promise.resolve(null); }
if (opts.hasContent && !opts.hasContent()) { opts.toast('Draw something to save'); return Promise.resolve(null); }
var payload;
try { payload = opts.serialize(); } catch (e) { opts.toast('Could not read the drawing to save it.'); return Promise.resolve(null); }
var title = (global.SkriblName && global.SkriblName.get()) || 'Untitled Skribl';
var body = { kind: opts.kind, title: title, payload: payload, thumbnail: thumbFrom(opts.thumbnail && opts.thumbnail()) };
var c = cur, was = c.id, k = selfKeeps() ? pieceKey(payload) : '';
if (was && c.base) body.baseUpdatedAt = c.base;
var w = null;
try { w = work(payload); } catch (e) {}
var short = !!late();
if (was && short && was !== thin) return asCopy('Your ' + late() + ' is still missing');
function asCopy(why) {
delete body.baseUpdatedAt;
body.title = title + ' (copy)';
return backend.save(null, body).then(function (sum) {
c.id = sum.id;
c.base = sum.updatedAt || null;
thin = short ? sum.id : null;
c.only = false; c.title = body.title;
if (c === cur) {
held(sum.id);
if (global.SkriblName && global.SkriblName.set) global.SkriblName.set(body.title);
selfMark(false);
}
if (!short) settled(c, k);
opts.toast(why + ', so ' + (/^This/.test(why) ? 'yours' : 'this') + ' was saved as a copy.');
return sum;
}, function (e2) { opts.toast(e2.message); return null; });
}
return backend.save(was, body).then(function (sum) {
c.id = sum.id;
c.base = sum.updatedAt || null;
thin = short ? sum.id : null;
c.work = w; c.only = false; c.title = title;
if (c === cur) { held(sum.id); selfMark(false); filed(); }
settled(c, k);
opts.toast(was && sum.id === was ? 'Draft updated' : (backend.where === 'account' ? 'Saved to your drafts' : 'Saved to drafts on this browser'));
return sum;
}, function (e) {
if (was && /not found/i.test(e.message)) { c.id = null; c.base = null; return save(); }
if (was && e.conflict) return asCopy('This draft changed ' + (backend.where === 'account' ? 'on another device' : 'in another tab'));
opts.toast(e.message);
return null;
});
}
function nameField() { return doc.getElementById('skriblName'); }
function asks() {
var el = nameField();
if (!el || (cur.id && !cur.only) || !global.SkriblName || !global.SkriblName.open) return false;
var v = el.value.trim();
return !v || (global.SkriblName.isAuto && global.SkriblName.isAuto(v));
}
function saveAsking() {
if (selfKeeps() && !cur.id && !lookedUp) {
var p0 = null, w0 = null;
try { p0 = opts.serialize(); w0 = work(p0); } catch (e) {}
if (p0) return takeUp(cur, p0, w0).then(saveAsking);
}
if (!asks()) return save();
if (opts.busy && opts.busy()) { opts.toast('Preparing media \u2014 try again in a moment'); return Promise.resolve(null); }
if (opts.hasContent && !opts.hasContent()) { opts.toast('Draw something to save'); return Promise.resolve(null); }
return new Promise(function (resolve) {
var el = nameField(), shell = doc.getElementById('nameShell');
var filled = null, kept = false, seen = false, watch = null;
global.SkriblName.open({ label: 'Save', onConfirm: function () { kept = true; save().then(resolve); } });
setTimeout(function () {
if (!el) return;
if (!el.value) {
filled = global.SkriblName.get();
el.value = filled;
el.dispatchEvent(new Event('input'));
}
}, 60);
if (shell && global.MutationObserver) {
watch = new MutationObserver(function () {
var open = shell.classList.contains('open');
if (open) { seen = true; return; }
if (!seen) return;
watch.disconnect();
if (!kept && filled && el.value === filled) { el.value = ''; el.dispatchEvent(new Event('input')); }
if (!kept) resolve(null);
});
watch.observe(shell, { attributes: true, attributeFilter: ['class'] });
}
});
}
var pendingRelease = null, releasingId = null;
var arrived = null;
function openFromUrl() {
var id = null, release = false;
try {
var q = new URLSearchParams(global.location.search);
id = q.get('draft');
release = q.get('release') === '1';
} catch (e) { return; }
if (!id) return;
try {
var u = new URL(global.location.href);
u.searchParams.delete('draft');
u.searchParams.delete('release');
global.history.replaceState(null, '', u.pathname + u.search + u.hash);
} catch (e) {}
if (release) pendingRelease = id;
arrived = backend.load(id).then(function (rec) {
if (opts.hasContent && opts.hasContent()) {
return whenSame(rec.payload).then(function (same) {
if (same) { adopt(id, rec); return null; }
var was = heldWas(), mine = null;
try { mine = opts.serialize(); } catch (e) {}
if (selfKeeps() && was && was.id === id && was.base && moment(was.base) === moment(rec.updatedAt) && sameStart(rec.payload, mine)) {
adopt(id, rec);
keepSelf(true);
return null;
}
ask(id, rec);
return null;
});
}
opts.load(rec.payload);
adopt(id, rec);
return { id: id, base: cur.base };
}, function (e) { opts.toast(e.message); return null; });
}
function adopt(id, rec) {
cur = { id: id, base: rec.updatedAt || null, title: rec.title || null };
if (global.SkriblName && rec.title) global.SkriblName.set(rec.title);
held(id);
try { cur.work = work(rec.payload); } catch (e) { cur.work = null; }
cur.only = selfMark();
if (pendingRelease && pendingRelease === id) { pendingRelease = null; releasingId = id; postWhenReady(); }
}
function postWhenReady() {
var tries = 0;
(function go() {
var b = doc.getElementById('postBtn');
if (b && !b.disabled) { b.click(); return; }
if (++tries < 60) global.setTimeout(go, 100);
})();
}
function heldKey() { return 'skribl.drafts.held.' + opts.kind; }
function unchanged() { try { return !!(opts && cur.id) && work(opts.serialize()) === cur.work; } catch (e) { return false; } }
function filed(sure) { var T = global.SkriblOtherTab; if (T && T.heard && T.heard() && (sure || unchanged())) T.done(); }
function held(id) {
try {
if (id) global.localStorage.setItem(heldKey(), id); else global.localStorage.removeItem(heldKey());
if (id && cur.base) global.localStorage.setItem(heldKey() + '.base', cur.base); else global.localStorage.removeItem(heldKey() + '.base');
} catch (e) {}
}
function heldWas() {
try { var id = global.localStorage.getItem(heldKey()); return id ? { id: id, base: global.localStorage.getItem(heldKey() + '.base') } : null; } catch (e) { return null; }
}
var askBar = null;
function ask(id, rec) {
if (!askBar) {
askBar = el('div', 'othertab sdrafts-ask');
askBar.setAttribute('role', 'status');
askBar.setAttribute('aria-live', 'polite');
askBar.appendChild(el('span', 'othertab-words'));
var b1 = el('button', 'othertab-open', 'Open it'), b2 = el('button', 'othertab-later', 'Keep drawing');
b1.type = b2.type = 'button';
askBar.appendChild(b1);
askBar.appendChild(b2);
doc.body.appendChild(askBar);
}
var words = askBar.querySelector('.othertab-words');
var openBtn = askBar.querySelector('.othertab-open'), keepBtn = askBar.querySelector('.othertab-later');
var name = shownTitle(rec.title);
words.textContent = 'Open \u201C' + name + '\u201D? What\u2019s on your canvas now goes to Drafts first.';
openBtn.disabled = keepBtn.disabled = false;
askBar.hidden = false;
keepBtn.onclick = function () { askBar.hidden = true; };
openBtn.onclick = function () {
openBtn.disabled = keepBtn.disabled = true;
keepFirst().then(function () {
askBar.hidden = true;
opts.load(rec.payload);
adopt(id, rec);
opts.toast('Opened \u201C' + name + '\u201D. The drawing you had open is in Drafts.');
}, function (e) {
openBtn.disabled = keepBtn.disabled = false;
words.textContent = (e && e.message ? e.message + ' ' : '') + 'Nothing was replaced.';
});
};
}
function waiting() { return !!((opts.busy && opts.busy()) || (opts.pending && opts.pending())); }
function until(so) {
return new Promise(function (done) {
var n = 0;
(function look() {
if (!so() || ++n > 50) { done(); return; }
setTimeout(look, 100);
})();
});
}
function late() {
var W = global.SkriblWrapPaper;
return waiting() ? 'photo or song' : (W ? W.waiting && W.waiting() : opts.paperOwed && opts.paperOwed()) ? 'wrapping paper' : '';
}
function mustWait() { return waiting() || (!!late() && !(opts.gone && opts.gone())); }
function keepFirst() {
var was = null;
try { was = global.localStorage.getItem(heldKey()); } catch (e) {}
var already = was ? backend.load(was).then(function (r) {
try { return work(r.payload) === work(opts.serialize()); } catch (e) { return false; }
}, function () { return false; }) : Promise.resolve(false);
var c = cur, k = '';
return already.then(function (same) {
if (same) { filed(true); if (selfKeeps()) settled(c, pieceKey(opts.serialize())); return true; }
return until(mustWait).then(function () {
if (mustWait()) throw new Error('Your ' + late() + ' is still loading.');
var title = (global.SkriblName && global.SkriblName.get()) || 'Untitled Skribl', payload = opts.serialize();
if (selfKeeps()) k = pieceKey(payload);
return backend.save(null, { kind: opts.kind, title: title, payload: payload,
thumbnail: thumbFrom(opts.thumbnail && opts.thumbnail()) });
}).then(function (sum) { filed(true); settled(c, k); return sum; });
});
}
var STAMPED = { draftId: 1, createdAt: 1, updatedAt: 1, savedAt: 1, title: 1 };
var MEDIA = { music: 1, photo: 1, bgImage: 1, musicMeta: 1, photoMeta: 1, mediaOmitted: 1 };
function work(p, inkOnly) {
return JSON.stringify(p, function (k, v) {
if (STAMPED[k] || (inkOnly && MEDIA[k])) return undefined;
if (k === 'bloob' && !v) return undefined;
if (typeof Blob !== 'undefined' && v instanceof Blob) return { blob: v.size, type: v.type };
if (!v || typeof v !== 'object' || Array.isArray(v)) return v;
var o = {};
Object.keys(v).sort().forEach(function (key) { o[key] = v[key]; });
return o;
});
}
function whenSame(payload) {
var want = work(payload), ink = work(payload, true), n = 0;
return new Promise(function (done) {
(function look() {
var now;
try { now = opts.serialize(); } catch (e) { done(false); return; }
if (work(now) === want) { done(true); return; }
if (work(now, true) !== ink || ++n > 30) { done(false); return; }
setTimeout(look, 100);
})();
});
}
var DOTS = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="5" cy="12" r="1.9"/>'
+ '<circle cx="12" cy="12" r="1.9"/><circle cx="19" cy="12" r="1.9"/></svg>';
function ico(paths) {
return '<svg class="draft-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" '
+ 'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + paths + '</svg>';
}
var NIB =
'<svg class="draft-ico nib-ic" viewBox="-28.78 -11.21 39.99 23.85" aria-hidden="true" focusable="false">' +
'<path class="nib-line" pathLength="1" d="M -27.18 10.18 C -20.18 7.18 -16.18 13.18 -10.18 10.18" fill="none" stroke="#7c5cff" stroke-width="2" stroke-linecap="round"/>' +
'<g class="nib-pen"><path class="nib-body" d="M 2.19 -7.71 L 7.71 -2.19 L 3.18 4.31 C -0.57 7.07 -5.3 8.56 -10.18 10.18 C -8.56 5.3 -7.07 0.57 -4.31 -3.18 Z" fill="currentColor"/>' +
'<path class="nib-collar" d="M 4.38 -10.61 L 10.61 -4.38 L 8.98 -2.76 L 2.76 -8.98 Z" fill="currentColor"/>' +
'<path class="nib-dip" d="M -5.12 8.46 C -6.77 9.06 -8.47 9.61 -10.18 10.18 C -9.61 8.47 -9.06 6.77 -8.46 5.12 Z" fill="#7c5cff"/>' +
'<path class="nib-slit" d="M -1.84 1.84 L -6.79 6.79" fill="none" stroke="#7c5cff" stroke-width="1.25"/>' +
'<circle class="nib-hole" cx="-1.13" cy="1.13" r="1.75" fill="#7c5cff"/></g>' +
'</svg>';
var BOOK = '<svg class="draft-ico book-ic" viewBox="1.85 4.09 20.3 16.71" aria-hidden="true" focusable="false">' +
'<path class="book-page" d="M 11.25 6.75 C 8.85 5.3 6.1 4.95 3 5.45 L 3 18.35 C 6.1 17.85 8.85 18.2 11.25 19.65 Z" fill="#fff" stroke="currentColor" stroke-width="1.1" stroke-linejoin="round"/>' +
'<path class="book-page" d="M 12.75 6.75 C 15.15 5.3 17.9 4.95 21 5.45 L 21 18.35 C 17.9 17.85 15.15 18.2 12.75 19.65 Z" fill="#fff" stroke="currentColor" stroke-width="1.1" stroke-linejoin="round"/>' +
'<path class="book-trail" pathLength="1" d="M 5.6 15.2 C 6.9 9.4 10.9 8.4 14.1 12.4" fill="none" stroke="#7c5cff" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="0.001 0.12" opacity=".75"/>' +
'<circle class="book-ball" cx="16" cy="14.1" r="2.05" fill="#7c5cff"/>' +
'</svg>';
var DOWN = '<path d="M12 3v12"/><path d="M7 10l5 5 5-5"/><path d="M5 21h14"/>';
var BIN_D = '<path d="M3 6h18"/><path d="M8 6V4h8v2"/><path d="M19 6l-1 14H6L5 6"/><path d="M10 11v6M14 11v6"/>';
var live = null;
function speak(words) {
if (!live) {
live = el('span', 'vis-hidden');
live.setAttribute('role', 'status');
live.setAttribute('aria-live', 'polite');
doc.body.appendChild(live);
}
live.textContent = words;
}
var openRow = null;
function rowMenu(row) {
if (openRow && openRow !== row) {
openRow.classList.remove('more-open', 'up');
var was = openRow.querySelector('.draft-more');
if (was) was.setAttribute('aria-expanded', 'false');
}
openRow = row || null;
if (!row) return;
row.classList.add('more-open');
row.querySelector('.draft-more').setAttribute('aria-expanded', 'true');
if (row._float) place(row); else flip(row, row.querySelector('.draft-acts'));
var first = row.querySelector('.draft-act');
if (first) first.focus();
}
function flip(row, menu) {
row.classList.remove('up');
var q = menu && menu.getBoundingClientRect(), r = row.getBoundingClientRect();
if (q && q.height && q.bottom > global.innerHeight - 8 && r.top > global.innerHeight - r.bottom) row.classList.add('up');
}
function place(row) {
if (!row._float) return;
var acts = row.querySelector('.draft-acts');
var more = row.querySelector('.draft-more').getBoundingClientRect(), rr = row.getBoundingClientRect();
var cb = row.parentElement;
while (cb && cb !== doc.body && global.getComputedStyle(cb).transform === 'none') cb = cb.parentElement;
var o = { x: 0, y: 0 };
if (cb && cb !== doc.body) { var b = cb.getBoundingClientRect(); o = { x: b.left + cb.clientLeft, y: b.top + cb.clientTop }; }
var top = more.bottom - 4;
if (top + acts.offsetHeight > global.innerHeight - 8) top = more.top + 4 - acts.offsetHeight;
acts.style.left = (rr.right - 8 - acts.offsetWidth - o.x) + 'px';
acts.style.top = (top - o.y) + 'px';
}
if (doc) {
doc.addEventListener('pointerdown', function (e) {
if (openRow && !openRow.contains(e.target)) rowMenu(null);
}, true);
doc.addEventListener('scroll', function (e) {
if (openRow && openRow._float && e.target !== doc && e.target.contains && e.target.contains(openRow)) rowMenu(null);
}, true);
global.addEventListener('resize', function () { if (openRow && openRow._float) rowMenu(null); });
doc.addEventListener('keydown', function (e) {
if (e.key !== 'Escape' || !openRow || !openRow.contains(e.target)) return;
e.stopPropagation();
var row = openRow;
rowMenu(null);
row.querySelector('.draft-more').focus();
}, true);
}
function saveFile(it) {
return backend.load(it.id).then(function (rec) {
var data = rec && rec.payload;
if (!data || typeof data !== 'object') throw new Error('Couldn’t read that draft.');
if ((data.frames || []).some(function (f) { return f && f.gen; })) {
throw new Error('Only Flip can save this one as a file: open it there.');
}
var title = data.title || rec.title || it.title || 'Untitled Skribl';
var file = Object.assign({}, data, { title: title });
delete file.post;
var blob = new Blob([JSON.stringify(file)], { type: 'application/octet-stream' });
var a = doc.createElement('a');
a.href = URL.createObjectURL(blob);
a.download = global.SkriblName ? global.SkriblName.filename(title) : 'skribl.skribl';
doc.body.appendChild(a);
a.click();
a.remove();
setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
return true;
});
}
function rowEnd(row, it, how) {
var title = shownTitle(it.title);
var flip = it.kind === 'flip';
row.classList.add('has-more');
if (how.float) row._float = true;
var more = el('button', 'draft-more');
more.type = 'button';
more.setAttribute('aria-expanded', 'false');
more.setAttribute('aria-label', 'More for ' + title);
more.innerHTML = DOTS;
more.addEventListener('click', function () { rowMenu(row.classList.contains('more-open') ? null : row); });
var acts = el('span', 'draft-acts');
var go = el(how.href ? 'a' : 'button', 'draft-act draft-go');
if (how.href) go.href = how.href;
else { go.type = 'button'; go.addEventListener('click', function () { rowMenu(null); how.open(); }); }
go.innerHTML = (flip ? BOOK : NIB) + '<span class="draft-lbl">Open in ' + (flip ? 'Flip' : 'Pad') + '</span>';
var file = el('button', 'draft-act draft-file');
file.type = 'button';
file.setAttribute('aria-label', 'Save ' + title + ' as a .skribl file');
file.innerHTML = ico(DOWN) + '<span class="draft-lbl">Save<span class="draft-long"> a .skribl</span> file</span>';
var meta = how.meta || null, metaText = meta ? meta.textContent : '', sayT = null;
if (meta) meta.setAttribute('aria-live', 'polite');
function say(words) {
if (!meta) return;
clearTimeout(sayT);
meta.classList.remove('asks');
meta.textContent = words;
sayT = setTimeout(function () { meta.textContent = metaText; }, 8000);
}
file.addEventListener('click', function () {
file.disabled = true;
saveFile(it).then(function () { file.disabled = false; rowMenu(null); },
function (e) { file.disabled = false; rowMenu(null); say(e.message); });
});
var del = el('button', 'draft-act draft-del');
del.type = 'button';
del.setAttribute('aria-label', 'Delete ' + title);
del.innerHTML = ico(BIN_D) + '<span class="draft-lbl">Delete</span>';
var word = del.querySelector('.draft-lbl');
var armed = false, armT = null;
function outside(e) { if (!del.contains(e.target)) disarm(); }
function disarm() {
if (!armed) return;
armed = false;
clearTimeout(armT);
doc.removeEventListener('pointerdown', outside, true);
del.classList.remove('armed');
word.textContent = 'Delete';
del.setAttribute('aria-label', 'Delete ' + title);
if (meta && meta.classList.contains('asks')) { meta.classList.remove('asks'); meta.textContent = metaText; }
}
if (how.disarmers) how.disarmers.push(disarm);
del.addEventListener('focusout', disarm);
del.addEventListener('click', function () {
if (!armed) {
if (how.disarmers) how.disarmers.forEach(function (d) { if (d !== disarm) d(); });
armed = true;
del.classList.add('armed');
del.setAttribute('aria-label', 'Tap again to delete ' + title);
if (row.classList.contains('more-open') || !meta) {
word.textContent = 'Tap again to delete';
speak('Tap again to delete ' + title);
} else {
clearTimeout(sayT);
meta.classList.add('asks');
meta.textContent = 'Tap Delete again to delete it';
}
armT = setTimeout(disarm, 20000);
doc.addEventListener('pointerdown', outside, true);
return;
}
disarm();
var done = how.remove();
del.disabled = true;
Promise.resolve(done).then(function (ok) { if (ok === false) del.disabled = false; },
function (e) { del.disabled = false; say(e.message); });
});
acts.appendChild(go);
acts.appendChild(file);
acts.appendChild(del);
row.appendChild(more);
row.appendChild(acts);
return acts;
}
function holds(o) {
return typeof o.baseSnapshot === 'string' || (!!o.photo && typeof o.photo === 'object') ||
(!!o.music && typeof o.music === 'object');
}
function points(l) { return !Array.isArray(l) || l.every(function (p) { return !!p && typeof p === 'object'; }); }
function isPage(f) {
return !!f && typeof f === 'object' && !Array.isArray(f) && points(f.strokes) &&
(Array.isArray(f.strokeGroups) || Array.isArray(f.strokes) ||
(!!f.packed && typeof f.packed === 'object') || (!!f.gen && typeof f.gen === 'object') || holds(f));
}
function fileKind(d) {
if (!d || typeof d !== 'object' || Array.isArray(d)) return null;
if (Array.isArray(d.frames) && d.frames.length) {
if (!d.frames.every(isPage)) return null;
if (d.playbackMode === 'flip' || d.frames.length > 1) return 'flip';
return d.playbackMode === 'replay' ? 'pad' : 'either';
}
if (Array.isArray(d.strokes) && points(d.strokes) && (d.strokeGroups == null || Array.isArray(d.strokeGroups))) return 'pad';
if (d.strokes == null && (d.version != null || d.schemaVersion != null) && holds(d)) return 'pad';
return null;
}
global.SkriblSavedDrafts = {
init: function (o) {
opts = o;
var saveBtn = doc.getElementById('saveCloudDraftItem');
var openBtn = doc.getElementById('openCloudDraftItem');
if (saveBtn) saveBtn.addEventListener('click', function () { if (opts.closeMenu) opts.closeMenu(); saveAsking(); });
if (openBtn) openBtn.addEventListener('click', function () { if (opts.closeMenu) opts.closeMenu(); show(openBtn); });
openFromUrl();
return this;
},
save: save,
saveAsking: saveAsking,
open: show,
close: hide,
forget: function (laid) {
var was = opts ? cur.id : null;
if (opts) {
if (!laid) park();
if (was || !laid) { cur.owed = owed(); forgot[was || ''] = cur; }
if (selfKeeps()) owed(false);
cur = { id: null };
held(null);
}
return was;
},
resume: function (id) {
if (!opts) return;
cur = forgot[id || ''] || { id: id || null };
unpark(cur);
held(cur.id);
if (cur.only) selfMark(true);
if (cur.owed && selfKeeps()) owed(true);
},
park: park,
fileKind: fileKind,
keepSelf: keepSelf,
owe: function () { if (selfKeeps()) owed(true); },
keeping: function () { return keepRun; },
current: function () { return opts ? cur.id : null; },
unchanged: unchanged,
base: function () { return opts && cur.id ? cur.base : null; },
arriving: function () { return arrived; },
releasing: function () { return opts && releasingId && cur.id === releasingId && !late() && !(opts.unposted && opts.unposted()) ? releasingId : null; },
where: function () { return backend.where; },
list: function () { return backend.list(); },
stalled: function () { return stalled() ? STALLED : ''; },
remove: function (id) { return backend.remove(id); },
keep: function (kind, title, payload) {
return backend.save(null, { kind: kind, title: title || 'Untitled Skribl', payload: payload, thumbnail: null })
.then(function () { return true; });
},
keepShown: function () {
if (!opts || late()) return Promise.resolve(false);
var payload, c = cur, k = '';
try { payload = opts.serialize(); if (selfKeeps()) k = pieceKey(payload); } catch (e) { return Promise.resolve(false); }
var title = (global.SkriblName && global.SkriblName.get()) || 'Untitled Skribl';
return backend.save(null, { kind: opts.kind, title: title, payload: payload, thumbnail: thumbFrom(opts.thumbnail && opts.thumbnail()) })
.then(function () { filed(true); settled(c, k); return true; });
},
rowEnd: rowEnd,
saveFile: saveFile,
ago: ago
};
})(window);
