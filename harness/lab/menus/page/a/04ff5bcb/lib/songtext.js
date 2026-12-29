
(function (global) {
'use strict';
if (typeof document === 'undefined' && typeof global.importScripts === 'function') {
global.onmessage = function (e) {
var d = e.data || {};
try { global.postMessage({ id: d.id, text: new global.FileReaderSync().readAsDataURL(d.blob) }); }
catch (err) { global.postMessage({ id: d.id, error: String((err && err.message) || err) }); }
};
return;
}
var SELF = typeof document !== 'undefined' && document.currentScript ? document.currentScript.src : null;
var worker = null, broken = false, seq = 0, waiting = {};
var ANSWER_MS = 20000;
function onPage(blob) {
return new Promise(function (resolve, reject) {
var r = new FileReader();
r.onload = function () { resolve(String(r.result)); };
r.onerror = function () { reject(r.error || new Error('could not read the song')); };
r.readAsDataURL(blob);
});
}
function giveUp() {
broken = true;
if (worker) { try { worker.terminate(); } catch (e) {} worker = null; }
var asked = waiting; waiting = {};
Object.keys(asked).forEach(function (id) { clearTimeout(asked[id].timer); onPage(asked[id].blob).then(asked[id].ok, asked[id].fail); });
}
function start() {
if (worker || broken) return worker;
if (!SELF || typeof global.Worker !== 'function') { broken = true; return null; }
try { worker = new global.Worker(SELF); } catch (e) { broken = true; worker = null; return null; }
worker.onmessage = function (e) {
var d = e.data || {}, w = waiting[d.id];
if (!w) return;
delete waiting[d.id]; clearTimeout(w.timer);
if (typeof d.text === 'string') w.ok(d.text);
else onPage(w.blob).then(w.ok, w.fail);
};
worker.onerror = function (e) { if (e && e.preventDefault) e.preventDefault(); giveUp(); };
return worker;
}
function of(blob) {
var w = start();
if (!w) return onPage(blob);
return new Promise(function (resolve, reject) {
var id = ++seq;
var timer = setTimeout(function () { if (waiting[id]) giveUp(); }, ANSWER_MS);
waiting[id] = { blob: blob, ok: resolve, fail: reject, timer: timer };
try { w.postMessage({ id: id, blob: blob }); }
catch (e) { clearTimeout(timer); delete waiting[id]; onPage(blob).then(resolve, reject); }
});
}
global.SkriblSongText = { of: of, onPage: onPage };
})(typeof self !== 'undefined' ? self : this);
