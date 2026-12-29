
(function (global) {
'use strict';
var KEY = 'skribl_posted_v1';
var LIMIT = 200;
function read() {
try {
var raw = global.localStorage.getItem(KEY);
if (!raw) return [];
var list = JSON.parse(raw);
return Array.isArray(list) ? list.filter(function (e) { return e && e.id; }) : [];
} catch (e) {
return [];
}
}
function capped(list) {
var keep = [];
for (var i = 0; i < list.length; i++) {
if (i < LIMIT || (list[i] && list[i].tok)) keep.push(list[i]);
}
return keep;
}
function write(list) {
var body = JSON.stringify(capped(list));
try {
global.localStorage.setItem(KEY, body);
return true;
} catch (e) {
try {
sweepOrphans();
global.localStorage.setItem(KEY, body);
return true;
} catch (e2) {
return false;
}
}
}
function canPersist() {
var probe = KEY + '__probe';
try {
global.localStorage.setItem(probe, '1');
global.localStorage.removeItem(probe);
return true;
} catch (e) {
return false;
}
}
function add(entry) {
if (!entry || !entry.id) return { list: read(), durable: false, key: null };
var list = read();
list = list.filter(function (e) { return e.id !== entry.id; });
list.unshift({
id: String(entry.id),
url: entry.url || null,
title: (entry.title || '').slice(0, 80),
caption: typeof entry.caption === 'string' ? entry.caption.slice(0, 300) : undefined,
kind: entry.kind === 'flip' ? 'flip' : 'pad',
pages: Math.max(1, parseInt(entry.pages, 10) || 1),
visibility: (entry.visibility === 'public' || entry.visibility === 'unlisted') ? entry.visibility : null,
tok: typeof entry.tok === 'string' && entry.tok ? entry.tok : null,
local: !!entry.local,
has_audio: entry.has_audio === true ? true
: entry.has_audio === false ? false : null,
at: Date.now()
});
var durable = write(list);
return { list: list, durable: durable, key: durable ? null : (entry.tok || null) };
}
var BLOB = 'skribl_post_';
function dropBlob(id) {
try { global.localStorage.removeItem(BLOB + id); } catch (e) {}
}
function update(id, patch) {
var list = read(), hit = null;
for (var i = 0; i < list.length; i++) if (list[i].id === id) { hit = list[i]; break; }
if (!hit) return false;
if (patch && (patch.visibility === 'public' || patch.visibility === 'unlisted')) hit.visibility = patch.visibility;
if (patch && typeof patch.title === 'string') hit.title = patch.title.slice(0, 80);
if (patch && typeof patch.caption === 'string') hit.caption = patch.caption.slice(0, 300);
if (patch && (patch.kind === 'pad' || patch.kind === 'flip')) hit.kind = patch.kind;
if (patch && parseInt(patch.pages, 10) > 0) hit.pages = parseInt(patch.pages, 10);
if (patch && typeof patch.has_audio === 'boolean') hit.has_audio = patch.has_audio;
if (patch && parseInt(patch.canvas_w, 10) > 0 && parseInt(patch.canvas_h, 10) > 0) {
hit.canvas_w = parseInt(patch.canvas_w, 10);
hit.canvas_h = parseInt(patch.canvas_h, 10);
}
return write(list);
}
function move(oldId, newId, title) {
if (!oldId || !newId || oldId === newId) return false;
var list = read(), hit = null;
for (var i = 0; i < list.length; i++) if (list[i].id === oldId) { hit = list[i]; break; }
if (!hit) return false;
hit.id = newId;
if (hit.url) hit.url = String(hit.url).replace(encodeURIComponent(oldId), encodeURIComponent(newId));
if (typeof title === 'string' && title) hit.title = title.slice(0, 80);
var done = write(list);
dropBlob(oldId);
return done;
}
function remove(id, keepBlob) {
var list = read().filter(function (e) { return e.id !== id; });
write(list);
if (!keepBlob) dropBlob(id);
return list;
}
function restore(entry, index) {
if (!entry || !entry.id) return { list: read(), durable: false, key: null };
var list = read().filter(function (e) { return e.id !== entry.id; });
var at = Math.max(0, Math.min(list.length, parseInt(index, 10) || 0));
list.splice(at, 0, entry);
var durable = write(list);
return { list: list, durable: durable, key: durable ? null : (entry.tok || null) };
}
function clear() {
var list = read();
try { global.localStorage.removeItem(KEY); } catch (e) {}
list.forEach(function (e) { dropBlob(e.id); });
sweepOrphans();
return [];
}
function sweepOrphans() {
var keep = {}, freed = 0;
read().forEach(function (e) { keep[BLOB + e.id] = 1; });
try {
Object.keys(global.localStorage).forEach(function (k) {
if (k.indexOf(BLOB) !== 0 || keep[k]) return;
freed += (global.localStorage.getItem(k) || '').length;
global.localStorage.removeItem(k);
});
} catch (e) {}
return freed;
}
function evictOldest() {
var list = read();
var locals = list.filter(function (e) { return String(e.id).indexOf('local_') === 0; });
if (!locals.length) return 0;
var victim = locals[locals.length - 1];
var freed = 0;
try { freed = (global.localStorage.getItem(BLOB + victim.id) || '').length; } catch (e) {}
dropBlob(victim.id);
write(list.filter(function (e) { return e.id !== victim.id; }));
return freed;
}
function reclaim(needBytes) {
var freed = sweepOrphans();
while (freed < (needBytes || 0)) {
var got = evictOldest();
if (!got) break;
freed += got;
}
return freed;
}
function ago(ms) {
var s = Math.max(0, (Date.now() - ms) / 1000);
if (s < 90) return 'just now';
var m = s / 60;
if (m < 60) return Math.round(m) + ' min ago';
var h = m / 60;
if (h < 24) return Math.round(h) + (Math.round(h) === 1 ? ' hour ago' : ' hours ago');
var d = h / 24;
if (d < 7) return Math.round(d) + (Math.round(d) === 1 ? ' day ago' : ' days ago');
if (d < 14) return 'last week';
if (d < 56) return Math.round(d / 7) + ' weeks ago';
if (d < 365) return Math.max(2, Math.round(d / 30.44)) + ' months ago';
return Math.round(d / 365.25) === 1 ? 'a year ago' : Math.round(d / 365.25) + ' years ago';
}
function absolute(url) {
if (!url) return '';
return /^https?:/i.test(url) ? url : (global.location.origin + url);
}
var CLIENT_KEY = 'skribl_client_v1';
var CAP_RE = /^[A-Za-z0-9_-]{32,128}$/;
function mintSecret() {
if (!(global.crypto && typeof global.crypto.getRandomValues === 'function')) return null;
var bytes = new Uint8Array(32);
try { global.crypto.getRandomValues(bytes); } catch (e) { return null; }
var s = '';
for (var j = 0; j < bytes.length; j++) s += String.fromCharCode(bytes[j]);
return global.btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
function clientId() {
try {
var v = global.localStorage.getItem(CLIENT_KEY);
if (v && CAP_RE.test(v)) return v;
v = mintSecret();
if (!v) return null;
global.localStorage.setItem(CLIENT_KEY, v);
return v;
} catch (e) {
return null;
}
}
global.SkriblPosted = {
KEY: KEY,
CLIENT_KEY: CLIENT_KEY,
clientId: clientId,
mintSecret: mintSecret,
list: read,
add: add,
capped: capped,
canPersist: canPersist,
remove: remove,
restore: restore,
dropBlob: dropBlob,
update: update,
move: move,
clear: clear,
sweepOrphans: sweepOrphans,
evictOldest: evictOldest,
reclaim: reclaim,
LIMIT: LIMIT,
ago: ago,
absolute: absolute
};
})(window);
async function skriblPackBody(body, headers) {
const out = Object.assign({}, headers || {});
const size = (body && body.length) || 0;
if (typeof CompressionStream !== 'function' || size <= 4096) {
return { body: body, headers: out };
}
try {
const packed = await new Response(
new Blob([body]).stream().pipeThrough(new CompressionStream('gzip'))
).arrayBuffer();
if (packed.byteLength >= size) return { body: body, headers: out };
out['Content-Encoding'] = 'gzip';
return { body: packed, headers: out };
} catch (err) {
console.warn('skriblPackBody: compression unavailable, sending plain —', err);
return { body: body, headers: out };
}
}
