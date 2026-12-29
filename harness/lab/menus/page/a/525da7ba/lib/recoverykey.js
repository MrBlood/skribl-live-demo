
(function (global) {
'use strict';
var doc = global.document;
function escapes(d, close) {
d.addEventListener('keydown', function (e) {
if (e.key === 'Escape' && !d.hidden) { e.stopPropagation(); close(); }
});
}
var node = null;
function build() {
if (node) return node;
var d = doc.createElement('div');
d.className = 'reckey-overlay';
d.id = 'reckeyOverlay';
d.setAttribute('role', 'dialog');
d.setAttribute('aria-modal', 'true');
d.setAttribute('aria-labelledby', 'reckeyTitle');
d.hidden = true;
d.innerHTML =
'<div class="reckey-sheet">' +
'<h2 id="reckeyTitle" class="reckey-title">Save your delete key</h2>' +
'<p class="reckey-why">Your Skribl is posted. This browser could not ' +
'keep the key that lets you take it down again, so this is the only ' +
'time it will be shown.</p>' +
'<code class="reckey-value" id="reckeyValue" tabindex="0"></code>' +
'<p class="reckey-note">Keep it somewhere you will find it. Without ' +
'it nobody can withdraw this Skribl but the site owner.</p>' +
'<div class="reckey-actions">' +
'<button type="button" class="reckey-copy" id="reckeyCopy">Copy key</button>' +
'<button type="button" class="reckey-done" id="reckeyDone">I have saved it</button>' +
'</div>' +
'<p class="reckey-said" id="reckeySaid" role="status" aria-live="polite"></p>' +
'</div>';
doc.body.appendChild(d);
node = d;
escapes(d, function () { close(); });
return d;
}
function copy(text) {
if (global.navigator && global.navigator.clipboard &&
global.navigator.clipboard.writeText) {
return global.navigator.clipboard.writeText(text).then(function () {
return true;
}, function () { return legacyCopy(text); });
}
return Promise.resolve(legacyCopy(text));
}
function legacyCopy(text) {
try {
var ta = doc.createElement('textarea');
ta.value = text;
ta.setAttribute('readonly', '');
ta.style.position = 'fixed';
ta.style.opacity = '0';
doc.body.appendChild(ta);
ta.select();
var ok = doc.execCommand && doc.execCommand('copy');
doc.body.removeChild(ta);
return !!ok;
} catch (e) {
return false;
}
}
function present(opts) {
if (!opts || !opts.key) return false;
var d = build();
var value = d.querySelector('#reckeyValue');
var said = d.querySelector('#reckeySaid');
var copyBtn = d.querySelector('#reckeyCopy');
var doneBtn = d.querySelector('#reckeyDone');
value.textContent = opts.key;
said.textContent = '';
copyBtn.onclick = function () {
copy(opts.key).then(function (ok) {
said.textContent = ok
? 'Copied to your clipboard.'
: 'Could not copy automatically — select the key above and copy it.';
});
};
doneBtn.onclick = function () { close(); };
d.hidden = false;
if (global.SkriblModal) global.SkriblModal.open(d);
else value.focus();
return true;
}
function close() {
if (!node) return;
node.hidden = true;
if (global.SkriblModal) global.SkriblModal.close(node);
}
function warnIfVolatile(container) {
if (!container) return false;
var warn = container.querySelector('.reckey-warn');
var volatile_ = !(global.SkriblPosted && global.SkriblPosted.canPersist &&
global.SkriblPosted.canPersist());
if (!volatile_) {
if (warn && warn.parentNode) warn.parentNode.removeChild(warn);
return false;
}
if (!warn) {
warn = doc.createElement('p');
warn.className = 'reckey-warn';
warn.setAttribute('role', 'status');
container.insertBefore(warn, container.firstChild);
}
warn.textContent = 'This browser cannot save anything, so it cannot keep ' +
'the key that lets you take this Skribl down. You will be shown the key ' +
'once after posting — save it somewhere.';
return true;
}
var rnode = null;
function parseId(raw) {
var v = String(raw || '').trim();
if (!v) return '';
v = v.split('#')[0].split('?')[0];
if (v.indexOf('/') !== -1) {
var parts = v.split('/').filter(function (p) { return p !== ''; });
v = parts.length ? parts[parts.length - 1] : '';
}
return /^[A-Za-z0-9_-]{1,64}$/.test(v) ? v : '';
}
function buildRecover() {
if (rnode) return rnode;
var d = doc.createElement('div');
d.className = 'reckey-overlay';
d.id = 'recoverOverlay';
d.setAttribute('role', 'dialog');
d.setAttribute('aria-modal', 'true');
d.setAttribute('aria-labelledby', 'recoverTitle');
d.hidden = true;
d.innerHTML =
'<div class="reckey-sheet">' +
'<h2 id="recoverTitle" class="reckey-title">Use a delete key</h2>' +
'<p class="reckey-why">For a Skribl this browser has forgotten. Paste ' +
'its link and the key you saved.</p>' +
'<label class="reckey-label" for="recoverId">Skribl link or ID</label>' +
'<input class="reckey-input" id="recoverId" type="text" autocomplete="off" ' +
'autocapitalize="off" spellcheck="false" placeholder="https://…/s/abc123">' +
'<label class="reckey-label" for="recoverKey">Delete key</label>' +
'<input class="reckey-input" id="recoverKey" type="text" autocomplete="off" ' +
'autocapitalize="off" spellcheck="false">' +
'<div class="reckey-actions">' +
'<button type="button" class="reckey-copy" id="recoverAdd">Add to my list</button>' +
'<button type="button" class="reckey-done" id="recoverDelete">Take it down</button>' +
'</div>' +
'<p class="reckey-said" id="recoverSaid" role="status" aria-live="polite"></p>' +
'<div class="reckey-actions">' +
'<button type="button" class="reckey-copy" id="recoverCancel">Close</button>' +
'</div>' +
'</div>';
doc.body.appendChild(d);
rnode = d;
escapes(d, function () { closeRecover(); });
return d;
}
function openRecover() {
var d = buildRecover();
var idEl = d.querySelector('#recoverId');
var keyEl = d.querySelector('#recoverKey');
var said = d.querySelector('#recoverSaid');
idEl.value = ''; keyEl.value = ''; said.textContent = '';
function inputs() {
var id = parseId(idEl.value);
var key = String(keyEl.value || '').trim();
if (!id) { said.textContent = 'That does not look like a Skribl link or ID.'; return null; }
if (!key) { said.textContent = 'Paste the delete key you saved.'; return null; }
return { id: id, key: key };
}
d.querySelector('#recoverDelete').onclick = function () {
var v = inputs(); if (!v) return;
var base = global.SKRIBL_API_BASE;
if (!base) { said.textContent = 'This Skribl is not wired up.'; return; }
said.textContent = 'Taking it down…';
global.fetch(base + '/' + encodeURIComponent(v.id), {
method: 'DELETE',
headers: (function () {
var h = { 'Content-Type': 'application/json' };
if (global.SKRIBL_CSRF_TOKEN) { h['X-Skribl-CSRF'] = global.SKRIBL_CSRF_TOKEN; }
return h;
})(),
body: JSON.stringify({ deleteToken: v.key })
}).then(function (r) {
if (r.ok) {
said.textContent = 'Taken down. The link stops working now.';
if (global.SkriblPosted) global.SkriblPosted.remove(v.id);
if (global._skriblPostedUI) global._skriblPostedUI.render();
return;
}
said.textContent = r.status === 404
? 'That key does not open that Skribl — or it is already gone. '
+ 'Nothing was changed, and your key is still yours.'
: 'Could not take it down — try again.';
}).catch(function () {
said.textContent = 'Could not reach the server.';
});
};
d.querySelector('#recoverAdd').onclick = function () {
var v = inputs(); if (!v) return;
if (!global.SkriblPosted) { said.textContent = 'This browser cannot store it.'; return; }
var base = global.SKRIBL_PLAYER_BASE || '';
var kept = global.SkriblPosted.add({
id: v.id, url: base ? base + '/' + v.id : null,
title: 'Recovered Skribl', kind: null, pages: 0, has_audio: null,
tok: v.key
});
if (global._skriblPostedUI) global._skriblPostedUI.render();
said.textContent = kept && kept.durable
? 'Added to your list on this browser. The key is not checked until '
+ 'you use it.'
: 'This browser could not store it — keep your key safe.';
};
d.querySelector('#recoverCancel').onclick = function () { closeRecover(); };
d.hidden = false;
if (global.SkriblModal) global.SkriblModal.open(d);
else idEl.focus();
return true;
}
function closeRecover() {
if (!rnode) return;
rnode.hidden = true;
if (global.SkriblModal) global.SkriblModal.close(rnode);
}
var cnode = null;
function confirmClear(keyed, proceed) {
if (!cnode) {
var d = doc.createElement('div');
d.className = 'reckey-overlay';
d.id = 'clearKeysOverlay';
d.setAttribute('role', 'dialog');
d.setAttribute('aria-modal', 'true');
d.setAttribute('aria-labelledby', 'clearKeysTitle');
d.hidden = true;
d.innerHTML =
'<div class="reckey-sheet">' +
'<h2 id="clearKeysTitle" class="reckey-title">These keys are the only copies</h2>' +
'<p class="reckey-why" id="clearKeysWhy"></p>' +
'<p class="reckey-note">Clearing the list does <strong>not</strong> ' +
'delete those Skribls. It removes this browser&rsquo;s ability to ' +
'take them down.</p>' +
'<div class="reckey-actions">' +
'<button type="button" class="reckey-copy" id="clearKeysExport">Copy the keys</button>' +
'<button type="button" class="reckey-copy" id="clearKeysCancel">Cancel</button>' +
'</div>' +
'<p class="reckey-said" id="clearKeysSaid" role="status" aria-live="polite"></p>' +
'<div class="reckey-actions">' +
'<button type="button" class="reckey-done" id="clearKeysGo" disabled>Clear anyway</button>' +
'</div>' +
'</div>';
doc.body.appendChild(d);
cnode = d;
escapes(d, function () { closeClear(); });
}
var d2 = cnode;
var go = d2.querySelector('#clearKeysGo');
var said = d2.querySelector('#clearKeysSaid');
d2.querySelector('#clearKeysWhy').textContent =
keyed.length + (keyed.length === 1
? ' Skribl in this list has a delete key stored here.'
: ' Skribls in this list have delete keys stored here.');
said.textContent = '';
go.disabled = true;
var dump = keyed.map(function (e) {
return (e.url || e.id) + '  ' + e.tok;
}).join('\n');
d2.querySelector('#clearKeysExport').onclick = function () {
copy(dump).then(function (ok) {
said.textContent = ok
? 'Copied ' + keyed.length + ' key(s). Paste them somewhere safe, '
+ 'then you can clear.'
: 'Could not copy automatically — clearing stays disabled. Copy the '
+ 'keys from Your Skribl Library one at a time instead.';
go.disabled = !ok;
});
};
d2.querySelector('#clearKeysCancel').onclick = function () { closeClear(); };
go.onclick = function () { closeClear(); proceed(); };
d2.hidden = false;
if (global.SkriblModal) global.SkriblModal.open(d2);
return true;
}
function closeClear() {
if (!cnode) return;
cnode.hidden = true;
if (global.SkriblModal) global.SkriblModal.close(cnode);
}
global.SkriblRecoveryKey = {
present: present,
close: close,
copy: copy,
confirmClear: confirmClear,
closeClear: closeClear,
warnIfVolatile: warnIfVolatile,
openRecover: openRecover,
closeRecover: closeRecover,
parseId: parseId
};
})(window);
