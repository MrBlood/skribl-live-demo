
(function () {
'use strict';
var doc = document;
var WORDS = {};
Array.prototype.forEach.call(doc.querySelectorAll('[data-mute-words] [data-word]'), function (w) {
WORDS[w.getAttribute('data-word')] = w.textContent;
});
function say(key, vars) {
var s = WORDS[key] || '';
Object.keys(vars || {}).forEach(function (k) { s = s.split('{' + k + '}').join(vars[k]); });
return s;
}
var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
var token = tokenMeta ? tokenMeta.getAttribute('content') : '';
var reduced = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
function still() { return !!(reduced && reduced.matches); }
var EASE = 'cubic-bezier(0.4, 0, 0.2, 1)';
var UNDO_MS = 7000, SAY_MS = 2800, WAIT_MS = 300, CARD_DELAY = 0.18, FEED_GAP = 16;
function post(url, body) {
return fetch(url, { method: 'POST', credentials: 'same-origin',
headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': token },
body: JSON.stringify(body || {}) })
.then(function (r) {
return r.json().catch(function () { return {}; }).then(function (j) {
if (!j || typeof j !== 'object') j = {};
j.status = r.status;
return j;
});
}, function () { return { error: 'network' }; });
}
function why(j) {
if (j && j.error && WORDS['mu_' + j.error]) return say('mu_' + j.error);
if (j && j.status === 429) return say('mu_limited');
if (j && j.status === 401) return say('mu_signed_out');
if (j && j.status === 403) return say('mu_stale');
if (j && j.status === 404) return say('mu_gone');
return say('mu_failed');
}
function shown(el) { return !!el && el.isConnected && el.getClientRects().length > 0; }
var box = doc.querySelector('[data-mute-toasts]');
var toUndo = false;
function rise(text, then, wait, o) {
if (!window.SocialToast) return;
var f = !!(then && toUndo);
if (then) toUndo = false;
window.SocialToast.rise(text, Object.assign({}, o || {}, { undo: then || null, wait: wait || 0, focusUndo: f }));
}
function fall() { if (window.SocialToast) window.SocialToast.fall(); }
function keep(el, move) {
var had = el && el.contains(doc.activeElement) ? doc.activeElement : null;
move();
if (had && doc.activeElement !== had && had.isConnected) had.focus({ preventScroll: true });
}
function roomOf(el) {
var p = el.parentElement;
if (p && p.classList.contains('mu-room')) return p;
var r = doc.createElement('div');
r.className = 'mu-room';
keep(el, function () {
el.parentNode.insertBefore(r, el);
r.appendChild(el);
});
return r;
}
function unroom(r) {
if (!r.parentNode) return;
var el = r.firstElementChild;
keep(el, function () {
if (el) r.parentNode.insertBefore(el, r);
r.parentNode.removeChild(r);
});
}
function settled(r, prop, ms, fn) {
var t = 0;
function off() { clearTimeout(t); r.removeEventListener('transitionend', on); if (r.__muOff === off) r.__muOff = null; }
function end() { off(); fn(); }
function on(e) { if (e.target === r && e.propertyName === prop) end(); }
r.addEventListener('transitionend', on);
t = setTimeout(end, ms);
r.__muOff = off;
}
function freeze(r) {
if (r.__muOff) r.__muOff();
var h = r.getBoundingClientRect().height, cs = getComputedStyle(r), op = cs.opacity, mb = cs.marginBottom;
r.style.transition = 'none';
r.style.height = h + 'px';
r.style.opacity = op;
r.style.marginBottom = mb;
return h;
}
function shut(el, gap, delay, then) {
var r = roomOf(el);
freeze(r);
void r.offsetHeight;
r.style.transition = still()
? 'opacity 0.2s ease ' + delay + 's, height 0s linear ' + (delay + 0.2) + 's, margin-bottom 0s linear ' + (delay + 0.2) + 's'
: 'opacity 0.2s ease ' + delay + 's, height 0.34s ' + EASE + ' ' + (delay + 0.16) + 's, margin-bottom 0.34s ' + EASE + ' ' + (delay + 0.16) + 's';
r.style.opacity = '0';
r.style.height = '0px';
r.style.marginBottom = (-gap) + 'px';
r.setAttribute('data-mute-shut', '');
settled(r, 'height', (delay + 0.7) * 1000, function () { if (then) then(r); });
return r;
}
function open(el, delay) {
var r = roomOf(el);
var from = freeze(r), mb = r.style.marginBottom;
r.style.height = 'auto';
r.style.marginBottom = '';
var h = r.getBoundingClientRect().height;
r.style.height = from + 'px';
r.style.marginBottom = mb;
void r.offsetHeight;
r.style.transition = still()
? 'height 0s linear ' + delay + 's, margin-bottom 0s linear ' + delay + 's, opacity 0.22s ease ' + delay + 's'
: 'height 0.34s ' + EASE + ' ' + delay + 's, margin-bottom 0.34s ' + EASE + ' ' + delay + 's, opacity 0.22s ease ' + (delay + 0.2) + 's';
r.style.height = h + 'px';
r.style.marginBottom = '0px';
r.style.opacity = '1';
r.removeAttribute('data-mute-shut');
settled(r, 'opacity', (delay + 0.7) * 1000, function () { unroom(r); });
return r;
}
function cardsOf(handle) {
var feed = doc.querySelector('[data-feed]');
if (!feed) return [];
return Array.prototype.filter.call(feed.querySelectorAll('.post-card[data-handle]'), function (c) {
return c.getAttribute('data-handle') === handle;
});
}
function fold(handle) {
cardsOf(handle).forEach(function (c) {
if (c.contains(doc.activeElement)) toUndo = true;
shut(c, FEED_GAP, CARD_DELAY);
});
}
function unfold(handle, delay) {
cardsOf(handle).forEach(function (c) {
var p = c.parentElement;
if (p && p.classList.contains('mu-room') && p.hasAttribute('data-mute-shut')) open(c, delay || 0);
});
}
var prof = doc.querySelector('[data-profile][data-handle]');
var tpl = doc.querySelector('template[data-mute-line-tpl]');
function lineFor(handle) {
return prof && prof.getAttribute('data-handle') === handle ? prof.querySelector('[data-mute-line]') : null;
}
function lineOpen(handle, delay) {
if (!prof || !tpl || prof.getAttribute('data-handle') !== handle) return;
var p = lineFor(handle);
if (!p) {
p = tpl.content.firstElementChild.cloneNode(true);
tpl.parentNode.insertBefore(p, tpl);
var r = roomOf(p);
r.style.height = '0px';
r.style.opacity = '0';
}
open(p, delay);
}
function lineShut(handle, delay) {
var p = lineFor(handle);
if (!p) return;
p.removeAttribute('data-mute-line');
shut(p, 0, delay || 0, function (r) { if (r.parentNode) r.parentNode.removeChild(r); });
}
function mark(handle, on) {
Array.prototype.forEach.call(doc.querySelectorAll('.post-card[data-handle], .post-page[data-handle]'), function (a) {
if (a.getAttribute('data-handle') !== handle) return;
if (on) a.setAttribute('data-muted', ''); else a.removeAttribute('data-muted');
});
var person = doc.getElementById('personSheet');
var row = person && person.getAttribute('data-handle') === handle ? person.querySelector('[data-safety="mute"]') : null;
if (row) {
row.setAttribute('data-muted', on ? 'true' : 'false');
row.querySelector('[data-mute-name]').textContent = say(on ? 'mu_unmute' : 'mu_mute', { handle: handle });
row.querySelector('[data-mute-say]').textContent = say(on ? 'mu_say_un' : 'mu_say');
}
}
var busy = {};
function act(o) {
if (!box || !o || !o.handle || busy[o.handle]) return;
busy[o.handle] = true;
var want = !o.muted, t0 = Date.now();
function show(on, delay) {
if (on) { fold(o.handle); lineOpen(o.handle, delay); }
else { unfold(o.handle, 0); lineShut(o.handle, 0); }
mark(o.handle, on);
}
show(want, CARD_DELAY);
post(box.getAttribute(want ? 'data-mute' : 'data-unmute').replace('__H__', encodeURIComponent(o.handle)), {}).then(function (j) {
busy[o.handle] = false;
var wait = WAIT_MS - (Date.now() - t0);
if (j.ok) {
if (want) {
rise(say(j.following ? 'mu_muted_following' : 'mu_muted', { first: o.first }), function () {
act({ handle: o.handle, first: o.first, muted: true, opener: o.opener, undoing: true });
}, wait);
} else {
rise(say('mu_back', { first: o.first }), null, wait);
if (o.undoing && shown(o.opener)) o.opener.focus({ preventScroll: true });
}
return;
}
toUndo = false;
show(!want, 0);
rise(why(j), null, wait);
});
}
doc.addEventListener('click', function (e) {
var b = e.target && e.target.closest ? e.target.closest('[data-mute-unmute]') : null;
if (!b || !prof) return;
e.preventDefault();
var more = doc.querySelector('[data-person-menu]');
if (more) more.focus({ preventScroll: true });
act({ handle: prof.getAttribute('data-handle'), first: prof.getAttribute('data-first') || '', muted: true,
opener: more });
});
window.SocialMute = { act: act };
})();
