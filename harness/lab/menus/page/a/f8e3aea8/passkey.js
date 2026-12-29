
(function () {
'use strict';
var doc = document;
var meta = doc.querySelector('meta[name="social-csrf"]');
var token = meta ? meta.getAttribute('content') : '';
var words = {};
Array.prototype.forEach.call(doc.querySelectorAll('[data-word]'), function (w) {
words[w.getAttribute('data-word')] = w.textContent;
});
function say(key, vars) {
var s = words[key] || words.failed || '';
Object.keys(vars || {}).forEach(function (k) { s = s.split('{' + k + '}').join(vars[k]); });
return s;
}
function toBuf(s) {
s = String(s).replace(/-/g, '+').replace(/_/g, '/');
while (s.length % 4) s += '=';
var bin = atob(s), out = new Uint8Array(bin.length);
for (var i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
return out.buffer;
}
function toB64u(buf) {
var b = new Uint8Array(buf), s = '';
for (var i = 0; i < b.length; i++) s += String.fromCharCode(b[i]);
return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
function withIds(list) {
return (list || []).map(function (c) {
var o = {}; Object.keys(c).forEach(function (k) { o[k] = c[k]; });
o.id = toBuf(c.id);
return o;
});
}
function creation(o) {
var p = {}; Object.keys(o).forEach(function (k) { p[k] = o[k]; });
p.challenge = toBuf(o.challenge);
p.user = { id: toBuf(o.user.id), name: o.user.name, displayName: o.user.displayName };
if (o.excludeCredentials) p.excludeCredentials = withIds(o.excludeCredentials);
return p;
}
function request(o) {
var p = {}; Object.keys(o).forEach(function (k) { p[k] = o[k]; });
p.challenge = toBuf(o.challenge);
if (o.allowCredentials) p.allowCredentials = withIds(o.allowCredentials);
return p;
}
function extensions(c) {
try { return c.getClientExtensionResults ? c.getClientExtensionResults() : {}; } catch (e) { return {}; }
}
function made(c) {
var r = c.response;
return { id: c.id, rawId: toB64u(c.rawId), type: c.type,
authenticatorAttachment: c.authenticatorAttachment || null,
clientExtensionResults: extensions(c),
response: { clientDataJSON: toB64u(r.clientDataJSON),
attestationObject: toB64u(r.attestationObject),
transports: r.getTransports ? r.getTransports() : [] } };
}
function signed(c) {
var r = c.response;
return { id: c.id, rawId: toB64u(c.rawId), type: c.type,
authenticatorAttachment: c.authenticatorAttachment || null,
clientExtensionResults: extensions(c),
response: { clientDataJSON: toB64u(r.clientDataJSON),
authenticatorData: toB64u(r.authenticatorData),
signature: toB64u(r.signature),
userHandle: r.userHandle ? toB64u(r.userHandle) : null } };
}
function here() {
var nav = navigator, app = nav.standalone === true;
try { app = app || window.matchMedia('(display-mode: standalone)').matches; } catch (e) {   }
return { tz: new Date().getTimezoneOffset(), ipad: nav.platform === 'MacIntel' && nav.maxTouchPoints > 1,
app: app };
}
function post(url, body) {
return fetch(url, {
method: 'POST', credentials: 'same-origin',
headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': token },
body: JSON.stringify(body || {})
}).then(function (r) {
return r.json().catch(function () { return {}; }).then(function (j) {
if (!j || typeof j !== 'object') j = {};
j.status = r.status;
return j;
});
}, function () { return { error: 'network' }; });
}
function why(j) {
if (!j) return 'failed';
if (j.status === 429) return 'limited';
if (j.error === 'prove') return 'prove';
if (j.status === 403) return 'stale';
if (j.status === 503) return 'resting';
return j.error || 'failed';
}
function show(box, text) {
if (!box) return;
box.textContent = text || '';
box.hidden = !text;
}
function busy(btn, on) {
if (!btn) return;
btn.disabled = !!on;
btn.setAttribute('aria-busy', on ? 'true' : 'false');
}
function fieldError(form, name, key, vars) {
var box = form.querySelector('[data-err="' + name + '"]');
var input = form.querySelector('[name="' + name + '"]');
if (box) show(box, key ? say(key, vars) : '');
if (input) {
if (key) input.setAttribute('aria-invalid', 'true'); else input.removeAttribute('aria-invalid');
}
return input;
}
function checkField(form, name) {
var input = form.querySelector('[name="' + name + '"]');
if (!input) return null;
var v = input.type === 'checkbox' ? input.checked : input.value.trim();
if (name === 'name') {
if (!v) return 'name_empty';
if (v.length > 40) return 'name_long';
} else if (name === 'handle') {
if (!/^@?[A-Za-z][A-Za-z0-9_]{2,19}$/.test(v)) return 'handle_shape';
} else if (name === 'age13') {
if (!v) return 'age';
}
return null;
}
var proving = doc.querySelector('[data-prove-options]');
function prove() {
if (!proving) return Promise.resolve(true);
return post(proving.getAttribute('data-prove-options'), {}).then(function (j) {
if (j.proved) return true;
if (!j.options) throw j;
return navigator.credentials.get({ publicKey: request(j.options) }).then(function (c) {
if (!c) throw { error: 'cancelled' };
return post(proving.getAttribute('data-prove-verify'), { credential: signed(c) });
}, function () { throw { error: 'cancelled' }; }).then(function (v) {
if (!v.ok) throw v;
return true;
});
});
}
function ceremony(el) {
var kind = el.getAttribute('data-passkey');
var form = el.tagName === 'FORM' ? el : null;
var btn = form ? form.querySelector('button[type="submit"]') : el;
var box = (form || el.parentNode).querySelector('[data-say]');
var body = {};
if (form) {
var first = null;
['name', 'handle', 'age13'].forEach(function (n) {
var key = checkField(form, n);
var input = fieldError(form, n, key);
if (key && !first) first = input;
});
if (first) { first.focus(); return; }
body = { name: form.elements.name.value, handle: form.elements.handle.value.trim().replace(/^@/, ''),
age13: !!form.elements.age13.checked };
}
var getting = kind === 'signin';
if (linkCode) body.code = linkCode;
busy(btn, true);
show(box, say('working'));
(kind === 'add' ? prove() : Promise.resolve(true)).then(function () {
return post(el.getAttribute('data-options'), body);
}).then(function (j) {
if (!j.options) throw j;
var asked = getting ? navigator.credentials.get({ publicKey: request(j.options) })
: navigator.credentials.create({ publicKey: creation(j.options) });
return asked.then(function (c) {
if (!c) throw { error: 'cancelled' };
var answer = { credential: getting ? signed(c) : made(c), next: el.getAttribute('data-next') || '',
here: here() };
if (linkCode) answer.code = linkCode;
return post(el.getAttribute('data-verify'), answer);
}, function (e) {
throw { error: e && e.name === 'InvalidStateError' ? 'already' : 'cancelled' };
});
}).then(function (j) {
if (!j.ok || !j.go) throw j;
show(box, say('done'));
window.location.assign(j.go);
}).catch(function (j) {
busy(btn, false);
if (j && j.error === 'gone' && card) { linkGone(); return; }
if (j && j.error === 'fields' && form) {
show(box, '');
var firstBad = null;
Object.keys(j.fields || {}).forEach(function (n) {
var input = fieldError(form, n, j.fields[n], { handle: body.handle || '' });
if (!firstBad) firstBad = input;
});
if (firstBad) firstBad.focus();
return;
}
var key = why(j);
if (getting && key === 'cancelled' && words.cancelled_signin) key = 'cancelled_signin';
show(box, say(key));
});
}
var card = doc.querySelector('[data-link]');
var linkCode = '';
function linkGone() {
var ok = card.querySelector('[data-link-ok]'), gone = card.querySelector('[data-link-gone]');
if (ok) ok.hidden = true;
if (gone) gone.hidden = false;
card.setAttribute('aria-labelledby', 'goneTitle');
card.classList.remove('is-checking');
}
if (card) {
window.addEventListener('hashchange', function () { window.location.reload(); });
try { linkCode = decodeURIComponent(window.location.hash.replace(/^#/, '')); } catch (e) { linkCode = ''; }
if (!linkCode && card.querySelector('[data-link-none]')) {
var ok0 = card.querySelector('[data-link-ok]'), none = card.querySelector('[data-link-none]');
if (ok0) ok0.hidden = true;
none.hidden = false;
card.setAttribute('aria-labelledby', 'noneTitle');
card.classList.remove('is-checking');
} else if (!linkCode || linkCode.length > 200 || !window.fetch) {
linkGone();
} else {
post(card.getAttribute('data-link'), { code: linkCode }).then(function (j) {
if (!j.ok) {
if (j.status === 404 || j.error === 'gone') { linkGone(); return; }
var box = card.querySelector('[data-say]');
show(box, say(why(j)));
}
if (j.first) { var f = card.querySelector('[data-link-first]'); if (f) f.hidden = false; }
if (j.by) {
var by = card.querySelector('[data-link-by]'), nm = by && by.querySelector('[data-link-by-name]');
if (nm) { nm.textContent = j.by; by.hidden = false; }
var inv = card.querySelector('[data-link-invited]'); if (inv) inv.hidden = true;
}
if (j.handle) { var h = card.querySelector('[data-link-handle]'); if (h) h.textContent = '@' + j.handle; }
card.classList.remove('is-checking');
});
}
}
var ready = !!(window.PublicKeyCredential && navigator.credentials && window.fetch);
Array.prototype.forEach.call(doc.querySelectorAll('form[data-prove]'), function (form) {
form.addEventListener('submit', function (e) {
if (form._proved || !ready || !proving) return;
e.preventDefault();
if (form.checkValidity && !form.checkValidity()) { if (form.reportValidity) form.reportValidity(); return; }
var btn = e.submitter || form.querySelector('button[type="submit"]');
var box = form.querySelector('[data-say]');
busy(btn, true);
show(box, say('working'));
prove().then(function () {
form._proved = true;
show(box, '');
busy(btn, false);
if (form.requestSubmit) form.requestSubmit(btn && btn.form === form ? btn : undefined); else form.submit();
}, function (j) {
busy(btn, false);
show(box, say(why(j)));
});
});
});
Array.prototype.forEach.call(doc.querySelectorAll('[data-passkey]'), function (el) {
if (!ready) {
var box = (el.tagName === 'FORM' ? el : el.parentNode).querySelector('[data-say]');
show(box, say('unsupported'));
return;
}
if (el.tagName === 'FORM') {
el.addEventListener('submit', function (e) { e.preventDefault(); ceremony(el); });
['name', 'handle', 'age13'].forEach(function (n) {
var input = el.querySelector('[name="' + n + '"]');
if (!input) return;
input.addEventListener(input.type === 'checkbox' ? 'change' : 'blur', function () {
if (input.type !== 'checkbox' && !input.value.trim()) return;
fieldError(el, n, checkField(el, n));
});
input.addEventListener('input', function () { fieldError(el, n, null); });
});
} else {
el.addEventListener('click', function () { ceremony(el); });
}
});
})();
