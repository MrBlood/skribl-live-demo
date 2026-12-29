
(function (global) {
'use strict';
var doc = global.document;
var el = doc.getElementById('skriblPostTarget');
if (!el) return;
var T;
try { T = JSON.parse(el.textContent); } catch (e) { return; }
if (!T || typeof T !== 'object' || !T.words) return;
var W = T.words, R = W.refused || {};
var sending = false, key = '';
function sheet() { return global.SkriblPostSheet && global.SkriblPostSheet.current; }
function keepDrawing() {
try {
if (typeof global.writeAutosave === 'function') global.writeAutosave();
else if (typeof global.saveNow === 'function') global.saveNow();
} catch (e) {   }
}
function forgetDrawing() {
try {
if (global.SkriblOtherTab) global.SkriblOtherTab.done();
if (typeof global.clearAutosave === 'function') global.clearAutosave();
} catch (e) {   }
}
function newKey() {
var a = new Uint8Array(16), out = '';
if (global.crypto && global.crypto.getRandomValues) global.crypto.getRandomValues(a);
else for (var i = 0; i < a.length; i++) a[i] = Math.floor(Math.random() * 256);
for (var j = 0; j < a.length; j++) out += (a[j] < 16 ? '0' : '') + a[j].toString(16);
return out;
}
function said(j) {
if (j && j.error && R[j.error]) return R[j.error];
if (j && j.status === 413 && R.too_big) return R.too_big;
if (j && j.status === 429 && R.limited) return R.limited;
if (j && j.status === 403 && R.stale) return R.stale;
if (j && j.status === 401 && R.signed_out) return R.signed_out;
return R.failed;
}
function refuse(words) {
sending = false;
var s = sheet();
if (!s) return;
s.setState('error');
s.refuse(words);
}
function postArt(payload, title) {
var headers = { 'Content-Type': 'application/json' };
headers[T.token.header] = T.token.value;
if (!key) key = newKey();
var body = { art: true, title: title, payload: payload, key: key };
var D = global.SkriblSavedDrafts, releasing = D && D.releasing ? D.releasing() : null;
if (releasing) body.draft = releasing;
fetch(T.post_url, { method: 'POST', credentials: 'same-origin', headers: headers, body: JSON.stringify(body) })
.then(function (r) {
return r.json().catch(function () { return {}; }).then(function (j) {
if (!j || typeof j !== 'object') j = {};
j.status = r.status;
return j;
});
}, function () { return { error: 'network' }; })
.then(function (j) {
if (j.ok && typeof j.go === 'string' && j.go.charAt(0) === '/' && j.go.charAt(1) !== '/') {
key = '';
if (!payload.bloob || j.bloob) forgetDrawing();
global.location.assign(j.go);
return;
}
refuse(said(j));
});
}
function handOver(payload, preview) {
var H = global.SkriblHandoff;
if (!H) { refuse(R.failed); return; }
H.put(payload, preview).then(function () { global.location.assign(T.add_url); },
function () { refuse(R.failed); });
}
global.SkriblPostTarget = {
deliver: function (payload, preview) {
if (!T.signed_in) return true;
if (sending) return true;
sending = true;
var s = sheet(), art = s && s.art ? s.art() : null;
if (art) postArt(payload, art.title);
else handOver(payload, preview);
return true;
}
};
function ready() {
var s = sheet();
if (T.signed_in) {
if (s && s.offerArt) s.offerArt({ start: 'art', art: W.art, post: W.post, line: W.line, post_line: W.post_line,
button: W.button, busy: W.busy, untitled: W.untitled });
} else {
var go = doc.getElementById('postSigninGo'), keep = doc.getElementById('postSigninKeep');
if (go) go.addEventListener('click', keepDrawing);
if (keep) keep.addEventListener('click', function () { var x = sheet(); if (x && x.close) x.close(); });
}
var q = new URLSearchParams(global.location.search);
if (q.get('post') === '1') {
q.delete('post');
var rest = q.toString();
try { global.history.replaceState(global.history.state, '', global.location.pathname + (rest ? '?' + rest : '') + global.location.hash); } catch (e) {   }
if (T.signed_in) {
global.setTimeout(function () {
var b = doc.getElementById('postBtn');
if (b && !b.disabled) b.click();
}, 600);
}
}
}
if (doc.readyState === 'complete') ready();
else global.addEventListener('load', ready);
})(window);
