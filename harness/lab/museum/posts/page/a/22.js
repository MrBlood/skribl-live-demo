
(function (self) {
'use strict';
var FILES = 'skribl-files-v1', PAGES = 'skribl-pages-v1';
var left = null;
function get(url) {
return self.fetch(url, { priority: 'low' }).then(function (r) {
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
if (!/\bimmutable\b/.test(r.headers.get('Cache-Control') || '')) throw u;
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
(e.data.app ? kept(list) : lanes(function (u) { return get(u).then(function (r) { return r.arrayBuffer(); }); }))
.then(function () { self.postMessage(left ? 'whole' : 'not'); }, function () { self.postMessage('not'); });
};
})(self);
