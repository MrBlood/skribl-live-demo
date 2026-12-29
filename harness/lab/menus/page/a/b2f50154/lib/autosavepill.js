
(function () {
'use strict';
var cfg = { pending: function () { return false; }, open: null, dismiss: null };
var bound = false;
var acknowledged = false;
function ensureDismiss(pill) {
var x = document.getElementById('autosaveStatusDismiss');
if (x) return x;
x = document.createElement('button');
x.type = 'button';
x.id = 'autosaveStatusDismiss';
x.className = 'autosave-dismiss';
if (window.SkriblMarks) window.SkriblMarks.into(x, 'close', '\u2715'); else x.textContent = '\u2715';
x.hidden = true;
pill.appendChild(x);
return x;
}
function ensureReadd(pill, x) {
var b = document.getElementById('autosaveStatusReadd');
if (b) return b;
b = document.createElement('button');
b.type = 'button';
b.id = 'autosaveStatusReadd';
b.className = 'autosave-readd';
b.textContent = 'Re-add';
b.hidden = true;
pill.insertBefore(b, x);
return b;
}
function hide(pill) {
cancelAnimationFrame(pill._showRaf);
pill.classList.remove('show');
clearTimeout(pill._hideTimer);
pill._hideTimer = setTimeout(function () { pill.hidden = true; }, 300);
}
function setActionable(pill, txt, on, amber) {
pill.classList.toggle('actionable', !!on);
var x = ensureDismiss(pill);
var readd = ensureReadd(pill, x);
readd.hidden = !on;
if (on) readd.title = 'Open the drawer holding the missing file';
if (on) {
txt.setAttribute('role', 'button');
txt.setAttribute('tabindex', '0');
txt.setAttribute('title', 'Open the drawer holding the missing file');
} else {
txt.removeAttribute('role');
txt.removeAttribute('tabindex');
txt.removeAttribute('title');
}
x.hidden = !amber;
if (amber) {
x.setAttribute('aria-label', on ? 'Dismiss — keep the drawing without its media'
: 'Dismiss this warning for now');
x.title = on ? 'Keep the drawing without its media' : 'Hide this warning for now';
}
if (bound) return;
bound = true;
var go = function (e) {
if (!pill.classList.contains('actionable')) return;
e.stopPropagation(); e.preventDefault();
if (cfg.open) cfg.open();
};
txt.addEventListener('click', go);
readd.addEventListener('click', go);
txt.addEventListener('keydown', function (e) {
if (e.key === 'Enter' || e.key === ' ' || e.key === 'Spacebar') go(e);
});
x.addEventListener('click', function (e) {
e.stopPropagation(); e.preventDefault();
if (pill.classList.contains('actionable')) { if (cfg.dismiss) cfg.dismiss(); hide(pill); return; }
acknowledged = true;
hide(pill);
});
}
var FAILURE = { failed: 1, full: 1, 'saved-no-media': 1 };
var lastAnnounced = null;
function announce(pill, msg) {
if (msg === lastAnnounced) return;
lastAnnounced = msg;
var el = document.getElementById('autosaveAnnounce');
if (!el) {
el = document.createElement('div');
el.id = 'autosaveAnnounce';
el.className = 'vis-hidden';
el.setAttribute('role', 'status');
el.setAttribute('aria-live', 'assertive');
el.setAttribute('aria-atomic', 'true');
pill.parentNode.insertBefore(el, pill.nextSibling);
}
el.textContent = '';
el.textContent = msg;
el.dataset.announced = String((parseInt(el.dataset.announced, 10) || 0) + 1);
}
function show(state) {
var pill = document.getElementById('autosaveStatus');
var txt = document.getElementById('autosaveStatusText');
if (!pill || !txt) return;
clearTimeout(pill._hideTimer);
var pending = state === 'saved-no-media' && !!(cfg.pending && cfg.pending());
if (state === 'saved-no-media' && !pending && acknowledged) { hide(pill); return; }
if (state !== 'saving') acknowledged = false;
pill.hidden = false;
pill.classList.remove('saving', 'failed', 'partial');
if (state === 'saving') { pill.classList.add('saving'); txt.textContent = 'Saving…'; }
else if (state === 'failed') { pill.classList.add('failed'); txt.textContent = 'Autosave failed'; }
else if (state === 'full') { pill.classList.add('failed'); txt.textContent = 'Storage full — not saved'; }
else if (state === 'saved-no-media') {
pill.classList.add('partial');
txt.textContent = pending ? 'Media missing' : 'Saved without media';
}
else { txt.textContent = 'Saved'; }
if (FAILURE[state]) announce(pill, txt.textContent);
else if (state === 'saved' && lastAnnounced !== null && lastAnnounced !== 'Saved') announce(pill, 'Saved');
setActionable(pill, txt, pending, state === 'saved-no-media');
cancelAnimationFrame(pill._showRaf);
pill._showRaf = requestAnimationFrame(function () { pill.classList.add('show'); });
if (state !== 'saving' && state !== 'failed' && state !== 'full' && state !== 'saved-no-media') {
pill._hideTimer = setTimeout(function () {
pill.classList.remove('show');
pill._hideTimer = setTimeout(function () { pill.hidden = true; }, 300);
}, 1600);
}
}
window.SkriblAutosavePill = {
configure: function (c) { cfg = Object.assign(cfg, c || {}); },
show: show
};
})();
