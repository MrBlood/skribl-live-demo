
(function () {
'use strict';
var doc = document;
var WORDS = {};
['[data-word]', '[data-post-words] [data-word]'].forEach(function (sel) {
Array.prototype.forEach.call(doc.querySelectorAll(sel), function (w) {
WORDS[w.getAttribute('data-word')] = w.textContent;
});
});
function say(key, vars) {
var s = WORDS[key] || '';
Object.keys(vars || {}).forEach(function (k) { s = s.split('{' + k + '}').join(vars[k]); });
return s;
}
function tell(box, text) {
if (!box) return;
if (box === pageSay && window.SocialSay) { window.SocialSay(box, text); return; }
box.textContent = text || '';
box.hidden = !text;
}
var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
var token = tokenMeta ? tokenMeta.getAttribute('content') : '';
var reduced = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
var pageSay = doc.querySelector('[data-feed-say], [data-page-say]');
function post(url, body, headers) {
var h = { 'Content-Type': 'application/json' };
Object.keys(headers || {}).forEach(function (k) { h[k] = headers[k]; });
return fetch(url, { method: 'POST', credentials: 'same-origin', headers: h, body: JSON.stringify(body || {}) })
.then(function (r) {
return r.json().catch(function () { return {}; }).then(function (j) {
if (!j || typeof j !== 'object') j = {};
j.status = r.status;
return j;
});
}, function () { return { error: 'network' }; });
}
function why(j) {
if (!j) return say('failed');
if (j.error === 'rejected' && j.message) return j.message;
if (WORDS[j.error]) return say(j.error);
if (j.status === 413) return say('too_big');
if (j.status === 429) return say('limited');
if (j.status === 403) return say('stale');
if (j.status === 401) return say('signed_out');
return say('failed');
}
var when = window.SocialWhen || function () {};
when();
function absolute(url) { return new URL(url, window.location.href).href; }
function copy(url, box, row, said, spoken) {
function byHand() { tell(box, say('copy_by_hand', { url: url })); }
tell(box, '');
if (navigator.clipboard && navigator.clipboard.writeText) {
navigator.clipboard.writeText(url).then(function () { window.SocialCopied(row, say(said || 'copied_row'), say(spoken || 'copied')); }, byHand);
} else byHand();
}
function share(url, box, row) {
if (navigator.share) {
navigator.share({ url: url }).catch(function () {   });
} else copy(url, box, row, 'copied_share');
}
function postOf(el) {
var cm = el.closest('.cm[data-comment], .cm-page[data-comment]');
if (cm && !el.closest('.post-card')) {
return { el: cm, id: cm.getAttribute('data-comment'), url: absolute(cm.getAttribute('data-url') || ''),
skribl: '', mine: cm.hasAttribute('data-mine'), del: '', kind: 'c',
handle: cm.getAttribute('data-handle') || '', first: cm.getAttribute('data-first') || '',
muted: false, markable: cm.hasAttribute('data-markable'), marked: cm.hasAttribute('data-marked'),
repost: cm.getAttribute('data-repost') || '', quoted: cm.getAttribute('data-quoted') || '' };
}
var p = el.closest('[data-post]') || doc.querySelector('.post-page[data-post]');
if (!p) return null;
return { el: p, id: p.getAttribute('data-post'), url: absolute(p.getAttribute('data-url')),
skribl: p.getAttribute('data-skribl'), mine: p.hasAttribute('data-mine'),
del: p.getAttribute('data-del'), kind: p.getAttribute('data-kind') || 'p',
handle: p.getAttribute('data-handle') || '', first: p.getAttribute('data-first') || '',
muted: p.hasAttribute('data-muted'), markable: p.hasAttribute('data-markable'),
marked: p.hasAttribute('data-marked'), repost: p.getAttribute('data-repost') || '',
quoted: p.getAttribute('data-quoted') || '',
pinnable: p.hasAttribute('data-pinnable'), pinned: p.hasAttribute('data-pinned'),
quiet: p.hasAttribute('data-quiet'), detachable: p.getAttribute('data-detachable'),
edit: p.getAttribute('data-edit') || '', again: p.getAttribute('data-again') || '',
studio: p.getAttribute('data-studio') || '', studioName: p.getAttribute('data-studio-name') || '',
tell: p.getAttribute('data-tell') || '', front: p.getAttribute('data-front') || '' };
}
function keyOf(p) { return (p.kind === 'c' ? 'c:' : 'p:') + p.id; }
function kindWords(p) {
var k = p && p.kind === 'c' ? 'c' : 'p';
Array.prototype.forEach.call(doc.querySelectorAll('[data-kind-word]'), function (el) {
var w = say('kw_' + el.getAttribute('data-kind-word') + '_' + k);
if (w) el.textContent = w;
});
}
var current = null;
var menuWrap = doc.getElementById('postSheet');
var reportWrap = doc.getElementById('reportSheet');
var deleteWrap = doc.getElementById('deleteSheet');
var menu = menuWrap && window.SocialSheet ? window.SocialSheet(menuWrap, { doorCloses: false }) : null;
var report = reportWrap && window.SocialSheet
? window.SocialSheet(reportWrap, { doorCloses: false, ownTouch: '.post-note',
first: function () { return reportWrap.querySelector('input[name=reason]'); } })
: null;
var del = deleteWrap && window.SocialSheet
? window.SocialSheet(deleteWrap, { doorCloses: false, first: function () { return deleteWrap.querySelector('[data-make-close]:not(.make-scrim):not(.make-grip)'); } })
: null;
var studioWrap = doc.getElementById('studioSheet');
var studio = studioWrap && window.SocialSheet
? window.SocialSheet(studioWrap, { doorCloses: false, first: function () { return studioWrap.querySelector('[data-make-close]:not(.make-scrim):not(.make-grip)'); } })
: null;
var opener = null;
var whoCard = menuWrap ? menuWrap.querySelector('[data-who-card]') : null;
var whoSw = whoCard ? whoCard.querySelector('[data-who-switch]') : null;
var whoSay = whoCard ? whoCard.querySelector('[data-who-say]') : null;
var SW = window.SocialSwitch;
if (whoSw && SW) SW.watch(whoSw);
function whoOf(p) { return p && p.mine && p.kind === 'p' ? p.el.getAttribute('data-who') : null; }
var qCard = menuWrap ? menuWrap.querySelector('[data-quote-by-card]') : null;
var qSw = qCard ? qCard.querySelector('[data-quote-switch]') : null;
var qSay = qCard ? qCard.querySelector('[data-quote-say]') : null;
if (qSw && SW) SW.watch(qSw);
function quoteOf(p) { return p && p.mine && p.kind === 'p' ? p.el.getAttribute('data-quote-by') : null; }
var qBusy = false;
function quoteSet(p, want) {
var was = quoteOf(p);
if (!was || want === was || qBusy) return;
qBusy = true;
SW.press(qSw, want, false);
SW.says(qSay, want);
tell(menuWrap.querySelector('[data-post-say]'), '');
post(qCard.getAttribute('data-quote-url').replace('__ID__', encodeURIComponent(p.id)), { by: want }, { 'X-Social-CSRF': token })
.then(function (j) {
qBusy = false;
if (!j.ok) {
if (current === p) { SW.press(qSw, was, false); SW.says(qSay, was); tell(menuWrap.querySelector('[data-post-say]'), markWhy(j)); }
return;
}
Array.prototype.forEach.call(doc.querySelectorAll('.post-card[data-post], .post-page[data-post]'), function (el) {
if (el.getAttribute('data-post') === p.id && el.hasAttribute('data-quote-by')) el.setAttribute('data-quote-by', want);
});
});
}
var cCard = menuWrap ? menuWrap.querySelector('[data-comment-by-card]') : null;
var cSw = cCard ? cCard.querySelector('[data-comment-switch]') : null;
var cSay = cCard ? cCard.querySelector('[data-comment-say]') : null;
if (cSw && SW) SW.watch(cSw);
function commentOf(p) { return p && p.mine && p.kind === 'p' ? p.el.getAttribute('data-comment-by') : null; }
var cBusy = false;
function commentSet(p, want) {
var was = commentOf(p);
if (!was || want === was || cBusy) return;
cBusy = true;
SW.press(cSw, want, false);
SW.says(cSay, want);
tell(menuWrap.querySelector('[data-post-say]'), '');
post(cCard.getAttribute('data-comment-url').replace('__ID__', encodeURIComponent(p.id)), { by: want }, { 'X-Social-CSRF': token })
.then(function (j) {
cBusy = false;
if (!j.ok) {
if (current === p) { SW.press(cSw, was, false); SW.says(cSay, was); tell(menuWrap.querySelector('[data-post-say]'), markWhy(j)); }
return;
}
Array.prototype.forEach.call(doc.querySelectorAll('.post-card[data-post], .post-page[data-post]'), function (el) {
if (el.getAttribute('data-post') !== p.id || !el.hasAttribute('data-comment-by')) return;
el.setAttribute('data-comment-by', want);
el.dispatchEvent(new CustomEvent('social:commentby', { bubbles: true, detail: { by: want } }));
});
});
}
function detachAct(p, out, opener, undoing) {
var row = menuWrap.querySelector('[data-act="detach"]');
post(row.getAttribute('data-detach').replace('__ID__', encodeURIComponent(p.id)), { out: out }, { 'X-Social-CSRF': token })
.then(function (j) {
if (!j.ok) { markSay(markWhy(j), null, MARK_WAIT); return; }
Array.prototype.forEach.call(doc.querySelectorAll('.post-card[data-post], .post-page[data-post]'), function (el) {
if (el.getAttribute('data-post') !== p.id) return;
el.setAttribute('data-detachable', out ? 'out' : 'in');
var q = el.querySelector('[data-quote-card]');
if (!q) return;
if (out) {
if (!q._dtWas) q._dtWas = q.outerHTML;
var n = doc.createElement('p');
n.className = 'qt-card is-gone';
n.setAttribute('data-quote-card', '');
n._dtWas = q._dtWas;
n.textContent = say('dt_note');
q.replaceWith(n);
} else if (q._dtWas) {
var box = doc.createElement('div');
box.innerHTML = q._dtWas;
q.replaceWith(box.firstChild);
} else if (el.getAttribute('data-url')) {
fetch(el.getAttribute('data-url'), { credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.text() : ''; })
.then(function (html) {
var got = new DOMParser().parseFromString(html, 'text/html')
.querySelector('[data-post="' + p.id + '"] [data-quote-card]');
if (got && q.isConnected && !got.classList.contains('is-gone')) q.replaceWith(doc.importNode(got, true));
});
}
});
markSay(say(out ? 'dt_done' : 'dt_undone'), undoing ? null : function () {
if (opener && opener.isConnected) opener.focus({ preventScroll: true });
detachAct(p, !out, opener, true);
}, MARK_WAIT, true);
});
}
function whoShow(by, first) {
if (!whoSw || !SW) return;
SW.press(whoSw, by, first);
SW.says(whoSay, by);
}
doc.addEventListener('click', function (e) {
var m = e.target.closest('[data-post-menu], [data-who-change]');
if (m && menu) {
e.preventDefault();
current = postOf(m);
if (!current) return;
opener = m;
kindWords(current);
Array.prototype.forEach.call(menuWrap.querySelectorAll('[data-mine-only]'), function (b) { b.hidden = !current.mine; });
Array.prototype.forEach.call(menuWrap.querySelectorAll('[data-theirs]'), function (b) { b.hidden = current.mine; });
var who = menuWrap.querySelector('[data-block-who]');
if (who) who.textContent = say('block_who', { handle: current.handle });
var bm = menuWrap.querySelector('[data-act="bookmark"]');
if (bm) {
bm.hidden = !current.markable;
bm.classList.toggle('is-marked', current.marked);
bm.querySelector('[data-bm-words]').textContent = say(current.marked ? 'bm_remove' : 'bm_add');
}
var pn = menuWrap.querySelector('[data-act="pin"]');
if (pn) {
pn.hidden = !(current.pinnable && current.kind === 'p');
pn.querySelector('[data-pin-words]').textContent = say(current.pinned ? 'pin_remove' : 'pin_add');
}
var qt = menuWrap.querySelector('[data-act="quiet"]');
if (qt) {
qt.hidden = !(current.kind === 'p' && menuWrap.hasAttribute('data-quiet'));
qt.querySelector('[data-quiet-name]').textContent = say(current.quiet ? 'qt_remove' : 'qt_add');
qt.querySelector('[data-quiet-say]').textContent = say(current.quiet ? 'qt_remove_say' : 'qt_add_say');
}
var ca = menuWrap.querySelector('[data-act="copy-art"]');
if (ca) ca.hidden = !(current.skribl && current.kind !== 'c' && menuWrap.hasAttribute('data-art-link'));
Array.prototype.forEach.call(menuWrap.querySelectorAll('[data-of-drawing]'), function (e) {
e.textContent = e.getAttribute(current.front === 'alone' && e.hasAttribute('data-of-alone') ? 'data-of-alone' : current.front && e.hasAttribute('data-of-words') ? 'data-of-words' : 'data-of-drawing');
});
var ed = menuWrap.querySelector('[data-act="edit"]');
if (ed) ed.hidden = !(current.mine && current.edit && current.kind === 'p');
var tl = menuWrap.querySelector('[data-act="describe"]');
if (tl) tl.hidden = !(current.mine && current.tell && tellSheet);
var bs = menuWrap.querySelector('[data-act="studio"]');
if (bs) bs.hidden = !(current.studio && current.mine && current.kind === 'p' && studio);
var dt = menuWrap.querySelector('[data-act="detach"]');
if (dt) {
dt.hidden = !current.detachable;
dt.querySelector('[data-detach-words]').textContent = say(current.detachable === 'out' ? 'dt_back' : 'dt_out');
}
var mu = menuWrap.querySelector('[data-act="mute"]');
if (mu) {
mu.setAttribute('data-muted', current.muted ? 'true' : 'false');
mu.querySelector('[data-mute-name]').textContent = say(current.muted ? 'mu_unmute' : 'mu_mute', { handle: current.handle });
mu.querySelector('[data-mute-say]').textContent = say(current.muted ? 'mu_say_un' : 'mu_say');
}
tell(menuWrap.querySelector('[data-post-say]'), '');
window.SocialCopied.back();
var by = whoOf(current), qby = quoteOf(current), cby = commentOf(current);
if (whoCard) whoCard.hidden = !by || !SW;
if (cCard) cCard.hidden = !cby || !SW;
if (qCard) qCard.hidden = !qby || !SW;
menu.open(m);
if (by) whoShow(by, true);
if (cby && cSw) { SW.press(cSw, cby, true); SW.says(cSay, cby); }
if (qby && qSw) { SW.press(qSw, qby, true); SW.says(qSay, qby); }
return;
}
});
var whoBusy = false, whoNext = null;
function whoSet(p, want) {
var was = whoOf(p);
if (!was || want === was) return;
if (whoBusy) { whoNext = want; whoShow(want, false); return; }
whoBusy = true;
whoShow(want, false);
tell(menuWrap.querySelector('[data-post-say]'), '');
post(whoCard.getAttribute('data-who-url').replace('__ID__', encodeURIComponent(p.id)), { by: want }, { 'X-Social-CSRF': token })
.then(function (j) {
whoBusy = false;
var next = whoNext;
whoNext = null;
if (!j.ok) {
if (current === p) { whoShow(was, false); tell(menuWrap.querySelector('[data-post-say]'), markWhy(j)); }
return;
}
Array.prototype.forEach.call(doc.querySelectorAll('.post-card[data-post], .post-page[data-post]'), function (el) {
if (el.getAttribute('data-post') !== p.id || !el.hasAttribute('data-who')) return;
el.setAttribute('data-who', want);
el.dispatchEvent(new CustomEvent('social:who', { bubbles: true, detail: { by: want } }));
});
if (next && next !== want) whoSet(p, next);
});
}
doc.addEventListener('social:who', function (e) {
var page = e.target && e.target.closest ? e.target.closest('.post-page') : null;
var note = page ? page.querySelector('[data-db-who]') : null;
if (!note) return;
var by = e.detail && e.detail.by, w = note.querySelector('[data-db-who-words]');
var text = w ? w.getAttribute('data-says-' + by) : '';
if (w && text) w.textContent = text;
note.hidden = !text;
});
doc.addEventListener('social:commentby', function (e) {
var page = e.target && e.target.closest ? e.target.closest('.post-page') : null;
var note = page ? page.querySelector('[data-cm-who]') : null;
if (!note) return;
var by = e.detail && e.detail.by, w = note.querySelector('[data-cm-who-words]');
var text = w ? w.getAttribute('data-says-' + by) : '';
if (w && text) w.textContent = text;
note.hidden = !text;
});
var editing = false;
function editAct(p, row) {
if (editing || !window.SocialComposer || !window.SocialComposer.edit) return;
editing = true;
var box = menuWrap.querySelector('[data-post-say]');
fetch(p.edit, { credentials: 'same-origin', headers: { 'Accept': 'application/json' } })
.then(function (r) { return r.json().catch(function () { return {}; }); }, function () { return {}; })
.then(function (j) {
editing = false;
if (!j || !j.ok) { tell(box, say('edit_failed')); return; }
menu.close(true);
window.SocialComposer.edit(j, opener || row);
});
}
var tellWrap = doc.getElementById('tellSheet'), tellBox = tellWrap && tellWrap.querySelector('textarea');
var tellSays = doc.getElementById('tellSays'), telling = null, UNSENT = 'blooby.told.', going = {}, sent = Promise.resolve();
var tellSheet = tellWrap && window.SocialSheet ? window.SocialSheet(tellWrap, { doorCloses: false, ownTouch: '.post-note', first: function () { return tellBox; }, onSettled: tellSend }) : null;
if (tellSheet && window.SocialKeyboard) window.SocialKeyboard(tellWrap, 'ask-kb', function () { return tellSheet.isOpen(); });
function unsent(to, words) {
try {
var L = window.localStorage, k = UNSENT + to, old = Date.now() - 14 * 864e5, read = function (x) { try { return JSON.parse(L.getItem(x)) || {}; } catch (e) { return {}; } };
if (words === null) L.removeItem(k);
else if (words !== undefined) L.setItem(k, JSON.stringify({ t: words, at: Date.now() }));
else {
Object.keys(L).forEach(function (x) { if (x.indexOf(UNSENT) === 0 && !(read(x).at > old)) L.removeItem(x); });
words = read(k).t;
return typeof words === 'string' ? words : null;
}
} catch (e) {   }
return null;
}
function tidy(words) { return words.replace(/\s+/g, ' ').trim(); }
function tellLeft() {
var n = tellBox.maxLength - tellBox.value.length;
tellSays.textContent = tellSays.getAttribute('data-says') + (n > 60 ? '' : ' ' + (n > 0 ? tellSays.getAttribute('data-left').split('{n}').join(n) : tellSays.getAttribute('data-most')));
}
var TELL_FIT = 'blooby.tell';
function tellFit() {
var s = tellSheet.sheet, b = tellWrap.querySelector('[data-tell-pic] > *'), more = tellSheet.isOpen() && tellWrap.style.getPropertyValue('--ask-kb') ? s.scrollHeight - s.clientHeight : 0;
if (more <= 1 || !b) return;
var h = Math.max(48, b.offsetHeight - more);
s.style.setProperty('--tell-high', h + 'px');
try { window.localStorage.setItem(TELL_FIT, JSON.stringify({ w: window.innerWidth, h: h })); } catch (e) {   }
}
function tellOpen(p, opener) {
var box = p.el.querySelector('.skribl-inline'), img = box && !box.hasAttribute('data-skribl-wrap') && box.querySelector('img.skribl-inline-poster');
var pic = tellWrap.querySelector('[data-tell-pic]'), was = unsent(p.tell);
telling = { p: p, had: p.tell in going ? going[p.tell] : p.el.getAttribute('data-told') || '', meant: false };
pic.textContent = '';
pic.hidden = !img;
if (img) {
var b = doc.createElement('span'), i = img.cloneNode(false);
b.className = 'skribl-inline is-shaped';
b.style.cssText = box.style.cssText;
i.loading = 'eager';
b.appendChild(i);
pic.appendChild(b);
}
tellBox.value = was !== null ? was : telling.had;
tellLeft();
if (tidy(tellBox.value) !== telling.had) tellSays.textContent = tellSays.getAttribute('data-off');
var fit = null;
try { fit = JSON.parse(window.localStorage.getItem(TELL_FIT)); } catch (e) {   }
if (fit && fit.w === window.innerWidth) tellSheet.sheet.style.setProperty('--tell-high', fit.h + 'px'); else tellSheet.sheet.style.removeProperty('--tell-high');
tellSheet.open(opener);
[500, 1200].forEach(function (ms) { setTimeout(tellFit, ms); });
tellBox.setSelectionRange(tellBox.value.length, tellBox.value.length);
}
if (tellBox) {
tellBox.addEventListener('input', function () { tellLeft(); if (telling) { telling.meant = true; unsent(telling.p.tell, tellBox.value); } });
tellWrap.querySelector('button').addEventListener('click', function () { if (telling) telling.meant = true; });
}
function tellSend() {
var t = telling, words = tidy(tellBox.value), to = t && t.p.tell;
telling = null;
if (!t || !t.meant) return;
if (words === t.had) { unsent(to, null); return; }
going[to] = words;
sent = sent.then(function () { return post(to, { told: words }, { 'X-Social-CSRF': token }); }).then(function (j) {
if (going[to] === words) delete going[to];
if (!j.ok) {
if (telling && telling.p.tell === to) telling.had = t.p.el.getAttribute('data-told') || '';
markSay(markWhy(j) + ' ' + say('tell_kept'), null, 0, true);
return;
}
if (tidy(unsent(to) || '') === words) unsent(to, null);
Array.prototype.forEach.call(doc.querySelectorAll('[data-told][data-skribl]'), function (el) {
if (el.getAttribute('data-skribl') === j.skribl || el === t.p.el) el.setAttribute('data-told', j.told);
});
Array.prototype.forEach.call(doc.querySelectorAll('.skribl-inline[data-skribl-id]'), function (el) {
if (el.getAttribute('data-skribl-id') === j.skribl) el.dispatchEvent(new CustomEvent('skribl:told', { detail: j.heard }));
});
markSay(say(j.told ? 'tell_done' : 'tell_off'), null, 0, true);
});
}
function whole(pill) {
var s = menu.sheet, more = pill.closest('.post-acts').getBoundingClientRect().bottom + parseFloat(getComputedStyle(s).paddingBottom) - s.getBoundingClientRect().bottom;
if (more > 0) s.scrollBy({ top: more, behavior: reduced && reduced.matches ? 'auto' : 'smooth' });
}
if (menuWrap) {
menuWrap.addEventListener('click', function (e) {
var c = e.target.closest('[data-who-card] [data-choice]');
if (c && current) { whoSet(current, c.getAttribute('data-choice')); whole(c); return; }
var qc = e.target.closest('[data-quote-by-card] [data-choice]');
if (qc && current) { quoteSet(current, qc.getAttribute('data-choice')); whole(qc); return; }
var cc = e.target.closest('[data-comment-by-card] [data-choice]');
if (cc && current) { commentSet(current, cc.getAttribute('data-choice')); whole(cc); return; }
var a = e.target.closest('[data-act]');
if (!a || !current) return;
var act = a.getAttribute('data-act'), box = menuWrap.querySelector('[data-post-say]');
if (act === 'copy') copy(current.url, box, a);
else if (act === 'copy-art' && current.skribl) {
copy(absolute(menuWrap.getAttribute('data-art-link').replace('__ID__', encodeURIComponent(current.skribl))), box, a, null, current.front ? 'copied_bloob' : 'copied_art');
}
else if (act === 'share') share(current.url, box, a);
else if (act === 'bookmark') {
if (markOut) {
menu.close(true);
markOut.open(opener);
} else if (menuWrap.hasAttribute('data-bookmark-p')) {
menu.close();
markAct(current, !current.marked, opener, false);
}
}
else if (act === 'edit' && current.mine && current.edit) editAct(current, a);
else if (act === 'describe' && current.tell && tellSheet) {
menu.close(true);
tellOpen(current, opener);
}
else if (act === 'detach' && current.detachable) {
menu.close();
detachAct(current, current.detachable !== 'out', opener, false);
}
else if (act === 'quiet' && menuWrap.hasAttribute('data-quiet')) {
menu.close();
quietAct(current, !current.quiet, opener, false);
}
else if (act === 'pin' && menuWrap.hasAttribute('data-pin')) {
menu.close();
pinAct(current, !current.pinned, opener, false);
}
else if (act === 'report' && report) {
menu.close(true);
resetReport();
report.open(opener);
} else if (act === 'block' && window.SocialSafety) {
menu.close(true);
window.SocialSafety.block(current.handle, opener);
} else if (act === 'mute' && window.SocialMute) {
menu.close();
window.SocialMute.act({ handle: current.handle, first: current.first, muted: current.muted, opener: opener });
} else if (act === 'delete' && current.kind === 'c') {
var was = current;
a.disabled = true;
tell(box, say('deleting'));
post(was.del, {}, { 'X-Social-CSRF': token }).then(function (j) {
a.disabled = false;
if (!j.ok) { tell(box, why(j)); return; }
tell(box, '');
menu.close(true);
foldAway(was.el, say('deleted_c'));
});
} else if (act === 'studio' && studio && current.studio) {
menu.close(true);
tell(studioWrap.querySelector('[data-studio-say]'), '');
var lede = studioWrap.querySelector('[data-studio-lede]');
lede.textContent = current.studioName
? lede.getAttribute('data-named').split('{name}').join(current.studioName)
: lede.getAttribute('data-it');
studio.open(opener);
} else if (act === 'delete' && del) {
menu.close(true);
tell(deleteWrap.querySelector('[data-delete-say]'), '');
deleteWrap.querySelector('[data-lede-p]').hidden = current.kind === 's';
deleteWrap.querySelector('[data-lede-s]').hidden = current.kind !== 's';
del.open(opener);
}
});
}
var markOutWrap = doc.getElementById('bookmarkOutSheet');
var markOut = markOutWrap && window.SocialSheet ? window.SocialSheet(markOutWrap, {
doorCloses: false, first: function () { return markOutWrap.querySelector('.post-sheet-acts [data-make-close]'); }
}) : null;
var MARK_WAIT = 300, MENUS = '[data-post-menu], [data-cm-menu]';
function markUrl(p) {
var tpl = menuWrap.getAttribute(p.kind === 's' ? 'data-bookmark-s' : p.kind === 'c' ? 'data-bookmark-c' : 'data-bookmark-p') || '';
return tpl.replace('__ID__', encodeURIComponent(p.kind === 's' ? p.skribl : p.id));
}
function markShow(p, on) {
var k = keyOf(p);
Array.prototype.forEach.call(doc.querySelectorAll('.post-card[data-post], .post-page[data-post], .cm[data-comment], .cm-page[data-comment]'), function (el) {
var o = postOf(el);
if (!o || keyOf(o) !== k) return;
if (on) el.setAttribute('data-marked', ''); else el.removeAttribute('data-marked');
});
}
function markWhy(j) {
if (j && j.error && WORDS['bm_' + j.error]) return say('bm_' + j.error);
if (j && j.status === 429) return say('bm_limited');
if (j && j.status === 401) return say('bm_signed_out');
if (j && j.status === 403) return say('bm_stale');
if (j && j.status === 404) return say('bm_gone');
return say('bm_failed');
}
function markSay(text, undo, wait, plain) {
if (window.SocialToast) window.SocialToast.rise(text, plain ? { undo: undo || null, wait: wait, clear: MENUS, plain: true }
: { undo: undo || null, wait: wait, clear: MENUS, icon: 'mark' });
else tell(pageSay, text);
}
var marks = {};
function markAct(p, want, opener, undoing) {
var key = p.kind + ':' + p.id, st = marks[key] || (marks[key] = { busy: false });
st.want = want;
st.p = p;
st.opener = opener;
st.undoing = !!undoing;
markShow(p, want);
if (!st.busy) markSend(st, Date.now());
}
function markSend(st, t0) {
var want = st.want, p = st.p;
st.busy = true;
post(markUrl(p), { bookmarked: want }, { 'X-Social-CSRF': token }).then(function (j) {
st.busy = false;
if (j.ok && st.want !== want) { markSend(st, t0); return; }
var wait = Math.max(0, MARK_WAIT - (Date.now() - t0));
if (j.ok) {
markSay(say(want ? 'bm_added' : 'bm_removed'), st.undoing ? null : function () {
if (st.opener && st.opener.isConnected) st.opener.focus({ preventScroll: true });
markAct(p, !want, st.opener, true);
}, wait);
return;
}
st.want = !want;
markShow(p, !want);
markSay(markWhy(j), null, wait);
});
}
function pinShow(id, on) {
Array.prototype.forEach.call(doc.querySelectorAll('.post-card[data-post], .post-page[data-post]'), function (el) {
var o = postOf(el);
if (!o || o.kind !== 'p' || o.id !== id) return;
if (on) el.setAttribute('data-pinned', ''); else el.removeAttribute('data-pinned');
});
}
function quietShow(id, on) {
Array.prototype.forEach.call(doc.querySelectorAll('.post-card[data-post], .post-page[data-post]'), function (el) {
var o = postOf(el);
if (!o || o.kind !== 'p' || o.id !== id) return;
if (on) el.setAttribute('data-quiet', ''); else el.removeAttribute('data-quiet');
});
}
var quietBusy = false;
function quietAct(p, want, opener, undoing) {
if (quietBusy) return;
quietBusy = true;
var t0 = Date.now();
quietShow(p.id, want);
post(menuWrap.getAttribute('data-quiet').replace('__ID__', encodeURIComponent(p.id)), { quiet: want }, { 'X-Social-CSRF': token })
.then(function (j) {
quietBusy = false;
var wait = Math.max(0, MARK_WAIT - (Date.now() - t0));
if (!j.ok) {
quietShow(p.id, !want);
markSay(markWhy(j), null, wait);
return;
}
markSay(say(want ? 'qt_done' : 'qt_undone'), undoing ? null : function () {
if (opener && opener.isConnected) opener.focus({ preventScroll: true });
quietAct(p, !want, opener, true);
}, wait, true);
});
}
var pinBusy = false;
function pinAct(p, want, opener, undoing) {
if (pinBusy) return;
pinBusy = true;
var t0 = Date.now();
pinShow(p.id, want);
post(menuWrap.getAttribute('data-pin').replace('__ID__', encodeURIComponent(p.id)), { pinned: want }, { 'X-Social-CSRF': token })
.then(function (j) {
pinBusy = false;
var wait = Math.max(0, MARK_WAIT - (Date.now() - t0));
if (!j.ok) {
pinShow(p.id, !want);
markSay(markWhy(j), null, wait);
return;
}
var was = want && j.was ? j.was : null;
if (was) pinShow(was, false);
var text = say(want ? (was ? 'pin_moved' : 'pin_added') : 'pin_removed');
markSay(text, undoing ? null : function () {
if (opener && opener.isConnected) opener.focus({ preventScroll: true });
if (was) pinAct({ kind: 'p', id: was }, true, opener, true);
else pinAct(p, !want, opener, true);
}, wait, true);
});
}
window.SocialMark = {
out: !!markOut,
act: function (el, from) {
var p = postOf(el);
if (!p) return;
kindWords(p);
if (markOut) { markOut.open(from); return; }
if (menuWrap && menuWrap.hasAttribute('data-bookmark-c')) markAct(p, !p.marked, from, false);
}
};
var rpWrap = doc.getElementById('repostSheet');
var rpSheet = rpWrap && window.SocialSheet ? window.SocialSheet(rpWrap, { doorCloses: false }) : null;
var rpOutWrap = doc.getElementById('repostOutSheet');
var rpOut = rpOutWrap && window.SocialSheet ? window.SocialSheet(rpOutWrap, {
doorCloses: false, first: function () { return rpOutWrap.querySelector('.post-sheet-acts [data-make-close]'); }
}) : null;
var rpNow = null, rpFrom = null;
var GLIDE = { duration: 220, easing: 'cubic-bezier(0.2, 0.8, 0.2, 1)' };
function still() { return !!(reduced && reduced.matches); }
function rpButtons(p) {
var k = keyOf(p);
return Array.prototype.filter.call(doc.querySelectorAll('.post-card[data-post] .post-row .rp-btn, .post-page[data-post] > .post-row .rp-btn, .cm-acts .rp-btn, .cm-page > .cm-row .rp-btn'),
function (b) { var o = postOf(b); return !!o && keyOf(o) === k; });
}
function rpGrow(b, change) {
var w0 = b.getBoundingClientRect().width;
if (b._grow) b._grow.cancel();
change();
var w1 = b.getBoundingClientRect().width;
if (still() || !b.animate || Math.abs(w1 - w0) < 0.5) return;
b.style.overflow = 'hidden';
var a = b._grow = b.animate([{ width: w0 + 'px' }, { width: w1 + 'px' }], GLIDE);
a.onfinish = a.oncancel = function () { if (b._grow === a) { b._grow = null; b.style.overflow = ''; } };
}
function rpFade(el, from, to, done) {
if (!el.animate) { if (done) done(); return null; }
var a = el.animate([{ opacity: from }, { opacity: to }], { duration: to ? 200 : 150, easing: 'ease', fill: 'forwards' });
a.onfinish = function () { if (done) done(a); };
return a;
}
function rpCount(b, n) {
var span = b.querySelector('.rp-n');
if (n > 0) {
if (span) {
span.textContent = String(n);
if (span._going) {
var was = parseFloat(getComputedStyle(span).opacity);
span._going.cancel();
span._going = null;
rpFade(span, isFinite(was) ? was : 0, 1, function (a) { if (a) a.cancel(); });
}
return;
}
span = doc.createElement('span');
span.className = 'rp-n';
span.textContent = String(n);
rpGrow(b, function () { b.appendChild(span); b.classList.remove('is-zero'); });
rpFade(span, 0, 1, function (a) { if (a) a.cancel(); });
} else if (span && !span._going) {
span._going = rpFade(span, 1, 0, function () {
if (!span._going) return;
span._going = null;
rpGrow(b, function () { span.remove(); b.classList.add('is-zero'); });
});
if (!span._going) { span.remove(); b.classList.add('is-zero'); }
}
}
function rpShow(p, on, n) {
rpButtons(p).forEach(function (b) {
b.classList.toggle('is-on', on);
rpCount(b, n);
b.setAttribute('aria-label', say(on ? 'rp_reposted' : 'rp_repost')
+ (n > 0 ? ', ' + say(n === 1 ? 'rp_one' : 'rp_many', { n: n }) : ''));
});
}
var rps = {};
function rpState(p, b) {
var st = rps[keyOf(p)];
if (!st) {
var span = b && b.querySelector('.rp-n'), on = !!b && b.classList.contains('is-on');
var n = span ? parseInt(span.textContent, 10) || 0 : 0;
st = rps[keyOf(p)] = { on: on, n: n, sure: on, sureN: n, busy: false, p: p };
}
return st;
}
function rpWhy(j) {
if (j && j.error && WORDS['rp_' + j.error]) return say('rp_' + j.error);
if (j && j.status === 429) return say('rp_limited');
if (j && j.status === 401) return say('rp_signed_out');
if (j && j.status === 403) return say('rp_stale');
if (j && j.status === 404) return say('rp_gone');
return say('rp_failed');
}
function rpSay(text) {
if (window.SocialToast) window.SocialToast.rise(text, { plain: true, wait: 300, clear: '[data-repost-menu], ' + MENUS });
else tell(pageSay, text);
}
function rpAct(p, want) {
var st = rpState(p, rpButtons(p)[0]);
if (st.on !== want) {
st.on = want;
st.n = Math.max(0, st.n + (want ? 1 : -1));
}
rpShow(p, st.on, st.n);
rpSend(st);
}
function rpSend(st) {
if (st.busy) return;
st.busy = true;
var want = st.on;
post(st.p.repost, { reposted: want }, { 'X-Social-CSRF': token }).then(function (j) {
st.busy = false;
if (j.ok) {
st.sure = !!j.reposted;
st.sureN = +j.n || 0;
if (st.on !== want) { rpSend(st); return; }
st.on = st.sure;
st.n = st.sureN;
rpShow(st.p, st.on, st.n);
return;
}
st.on = st.sure;
st.n = st.sureN;
rpShow(st.p, st.on, st.n);
rpSay(rpWhy(j));
});
}
var quoting = false;
function quote(p, from) {
if (quoting || !p.quoted || !window.SocialComposer || !window.SocialComposer.quote) return;
quoting = true;
rpSheet.close(true);
fetch(p.quoted, { credentials: 'same-origin' })
.then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { j.status = r.status; return j; }); },
function () { return { error: 'network' }; })
.then(function (j) {
quoting = false;
if (j && typeof j.html === 'string' && j.status === 200) {
window.SocialComposer.quote({ kind: p.kind, id: p.kind === 's' ? p.skribl : p.id, html: j.html, from: from });
return;
}
if (from && from.isConnected) from.focus({ preventScroll: true });
rpSay(rpWhy(j));
});
}
doc.addEventListener('skribl:ended', function (e) { ended(e.target); });
doc.addEventListener('skribl:written', function (e) { ended(e.detail.box, true); });
function ended(box, words) {
var art = box && box.closest ? box.closest('.post-art') : null;
var root = art && art.closest('[data-post], .post-page');
var pen = root && root.querySelector('.post-row .db-pen');
var kind = words ? 'wd-end' : 'db-end';
if (!art || !pen || box.querySelector(':scope > .' + kind)) return;
var lit = root.querySelector('.ans-bar .ans-draw');
var end = doc.createElement('div');
end.className = kind;
var again = doc.createElement('button');
again.type = 'button';
again.className = 'db-again';
again.innerHTML = '<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" focusable="false"><path d="M4 2.5l9 5.5-9 5.5z" fill="currentColor"/></svg>';
again.appendChild(doc.createTextNode(say('db_again') || 'Watch again'));
end.appendChild(again);
if (lit) lit.classList.add('is-go');
var go = doc.createElement('button');
go.type = 'button';
go.className = 'db-go';
go.setAttribute('data-drawback', pen.getAttribute('data-drawback'));
go.setAttribute('data-drawback-first', pen.getAttribute('data-drawback-first') || '');
if (pen.hasAttribute('data-drawback-own')) go.setAttribute('data-drawback-own', '');
go.innerHTML = (pen.querySelector('svg') || { outerHTML: '' }).outerHTML;
go.appendChild(doc.createTextNode(say('db_go') || 'Draw back'));
function goWhere() {
var full = box.classList.contains('is-immersive');
if (full && !go.parentNode) end.appendChild(go);
else if (!full && go.parentNode) go.remove();
}
if (lit) goWhere();
else end.appendChild(go);
if (words && art.querySelector('[data-skribl-name]')) { end.classList.add('has-name'); if (!lit) again.remove(); }
go.addEventListener('click', function (ev) {
ev.preventDefault();
ev.stopPropagation();
var up = sideUp(go);
away();
var open = function () {
if (window.SocialComposer && window.SocialComposer.drawBack) {
window.SocialComposer.drawBack({ id: go.getAttribute('data-drawback'), first: go.getAttribute('data-drawback-first'),
own: go.hasAttribute('data-drawback-own'), side: up, from: pen });
}
};
if (!box.classList.contains('is-immersive')) { open(); return; }
var left = false, wait = 0, out = new MutationObserver(function () { if (!box.classList.contains('is-immersive')) then(); });
function then() {
if (left) return;
left = true;
out.disconnect();
clearTimeout(wait);
window.requestAnimationFrame(open);
}
out.observe(box, { attributes: true, attributeFilter: ['class'] });
wait = setTimeout(then, 1500);
box.dispatchEvent(new CustomEvent('skribl:leavefull', { bubbles: true }));
});
box.appendChild(end);
var band = null;
function wide() { return (again.offsetParent ? again.offsetWidth + 8 : 0) + (go.offsetParent ? go.offsetWidth : 0) > box.clientWidth - 8; }
function place() {
var br = box.getBoundingClientRect();
end.classList.remove('is-snug', 'is-one');
if (wide()) end.classList.add('is-snug');
if (go.parentNode && (words || !box.closest('.wt-slide')) && wide()) end.classList.replace('is-snug', 'is-one');
if (box.classList.contains('is-immersive')) {
var st = box.closest('.skribl-post-stage'), bar = st && st.querySelector('.player-bar');
if (bar && bar !== band) { band = bar; if (fit) fit.observe(bar); }
var top = bar && (bar.querySelector('.player-progress:not([hidden])') || bar);
if (top && top.getClientRects().length) end.style.bottom = Math.max(12, br.bottom - top.getBoundingClientRect().top + 12) + 'px';
return;
}
var cv = box.querySelector('canvas, img'), cr = cv ? cv.getBoundingClientRect() : br;
end.style.bottom = words ? Math.max(4, Math.min(12, 0.18 * br.width - 44)) + 'px' : Math.max(12, br.bottom - cr.bottom + 12) + 'px';
}
var fit = window.ResizeObserver ? new ResizeObserver(place) : null;
if (fit) fit.observe(box);
place();
box.classList.add('db-ended');
void end.offsetHeight;
end.classList.add('is-up');
var view = words && box.querySelector('.skribl-words-view');
function aside() { var up = view.scrollTop < view.scrollHeight - view.clientHeight - 4; end.classList.toggle('is-up', !up); end.inert = up; }
if (view) { view.addEventListener('scroll', aside, { passive: true }); aside(); }
function away() {
if (!end.parentNode) return;
watch.disconnect();
if (fit) fit.disconnect();
if (view) view.removeEventListener('scroll', aside);
end.remove();
box.classList.remove('db-ended');
if (lit) lit.classList.remove('is-go');
}
again.addEventListener('click', function (ev) {
ev.preventDefault();
ev.stopPropagation();
away();
var p = box._skriblInline;
if (p && p.play) p.play();
});
var watch = new MutationObserver(function () {
if (box.classList.contains('is-playing')) { away(); return; }
if (lit) goWhere();
});
watch.observe(box, { attributes: true, attributeFilter: ['class'] });
}
doc.addEventListener('social:eye', function (e) {
var cell = e.target, strip = cell && cell.closest ? cell.closest('[data-db-strip]') : null;
if (!strip) return;
var off = !!(e.detail && e.detail.hidden), h = strip.querySelector('[data-db-hidden]');
var label = strip.querySelector('.db-title'), n = strip.querySelector('[data-db-n]'), noun = strip.querySelector('[data-db-noun]');
var shown = Math.max(0, (n ? +n.textContent || 0 : 0) + (off ? -1 : 1));
var hidden = Math.max(0, (h ? +h.textContent || 0 : 0) + (off ? 1 : -1));
if (n) n.textContent = String(shown);
if (noun) noun.textContent = noun.getAttribute(shown === 1 ? 'data-one' : 'data-many');
if (label) label.hidden = !shown;
var note = strip.querySelector('[data-db-note]');
if (h) h.textContent = String(hidden);
if (note) note.hidden = !hidden;
var page = strip.closest('.post-page'), pen = page ? page.querySelector(':scope > .post-row .db-pen') : null;
if (!pen) return;
var c = pen.querySelector('span'), now = Math.max(0, (c ? +c.textContent || 0 : 0) + (e.detail && e.detail.hidden ? -1 : 1));
if (!c && now) { c = doc.createElement('span'); pen.appendChild(c); }
if (c) { if (now) c.textContent = String(now); else pen.removeChild(c); }
pen.setAttribute('aria-label', (say('db_go') || 'Draw back')
+ (now ? ', ' + now + ' ' + (now === 1 ? say('db_one') || 'draw-back' : say('db_many') || 'draw-backs') : ''));
});
doc.addEventListener('click', function (e) {
var more = e.target.closest ? e.target.closest('[data-db-more]') : null;
var grid = doc.querySelector('[data-db-grid]'), next = more ? more.getAttribute('data-db-next') : '';
if (!more || !grid || !next || more.disabled) return;
more.disabled = true;
fetch(more.getAttribute('data-db-more') + '?before=' + encodeURIComponent(next), { credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
.then(function (j) {
var box = doc.createElement('div');
box.innerHTML = j.html || '';
Array.prototype.slice.call(box.children).forEach(function (t) {
if (!(reduced && reduced.matches)) t.classList.add('is-new');
grid.appendChild(t);
});
more.setAttribute('data-db-next', j.next || '');
more.hidden = !j.next;
more.disabled = false;
}, function () {
more.disabled = false;
tell(pageSay, say('network'));
});
});
function sideUp(from) {
var root = from.closest('[data-post], .post-page'), n = root && root.querySelector('.post-art [data-skribl-name], .post-art [data-skribl-words]');
return !n ? '' : n._two ? n._two.side() : n.matches('[data-front], [data-skribl-words]') ? 'bloob' : 'skribl';
}
doc.addEventListener('click', function (e) {
var d = e.target.closest('[data-drawback]');
if (!d || !window.SocialComposer || !window.SocialComposer.drawBack) return;
e.preventDefault();
window.SocialComposer.drawBack({ id: d.getAttribute('data-drawback'), first: d.getAttribute('data-drawback-first'),
own: d.hasAttribute('data-drawback-own'), side: sideUp(d), from: d });
});
doc.addEventListener('click', function (e) {
var b = e.target.closest('[data-repost-menu]');
if (b && rpSheet) {
e.preventDefault();
var p = postOf(b);
if (!p) return;
rpNow = p;
rpFrom = b;
var st = rpState(p, b), row = rpWrap.querySelector('[data-rp="repost"]');
row.hidden = !p.repost;
var postRow = rpWrap.querySelector('[data-rp="post"]');
if (postRow) postRow.hidden = !(!p.repost && p.kind === 's' && p.mine && p.skribl
&& window.SocialComposer && window.SocialComposer.post);
row.querySelector('[data-rp-name]').textContent = say(st.on ? 'rp_undo' : 'rp_do');
row.querySelector('[data-rp-say]').textContent = say(st.on ? 'rp_undo_say' : 'rp_do_say');
rpWrap.querySelector('[data-rp="quote"]').hidden = !p.quoted;
var againRow = rpWrap.querySelector('[data-rp="again"]');
if (againRow) againRow.hidden = !(p.again && p.mine && p.kind === 'p' && window.SocialComposer && window.SocialComposer.again);
rpSheet.open(b);
return;
}
var o = e.target.closest('[data-repost-out]');
if (o && rpOut) {
e.preventDefault();
kindWords(postOf(o));
rpOut.open(o);
}
});
if (rpWrap) {
rpWrap.addEventListener('click', function (e) {
var a = e.target.closest('[data-rp]');
if (!a || !rpNow) return;
if (a.getAttribute('data-rp') === 'repost') {
rpSheet.close();
rpAct(rpNow, !rpState(rpNow).on);
} else if (a.getAttribute('data-rp') === 'again') {
rpSheet.close();
window.SocialComposer.again({ url: rpNow.again, from: rpFrom });
} else if (a.getAttribute('data-rp') === 'post') {
rpSheet.close();
window.SocialComposer.post({ id: rpNow.skribl, from: rpFrom });
} else {
quote(rpNow, rpFrom);
}
});
}
function resetReport() {
var form = reportWrap.querySelector('[data-report-form]');
form.reset();
var send = reportWrap.querySelector('[data-report-send]');
send.disabled = false;
send.hidden = false;
var c = reportWrap.querySelector('.post-sheet-acts [data-make-close]');
if (c && c.hasAttribute('data-was')) { c.textContent = c.getAttribute('data-was'); c.removeAttribute('data-was'); }
tell(reportWrap.querySelector('[data-report-say]'), '');
}
if (reportWrap) {
reportWrap.querySelector('[data-report-form]').addEventListener('submit', function (e) {
e.preventDefault();
if (!current) return;
var send = reportWrap.querySelector('[data-report-send]'), box = reportWrap.querySelector('[data-report-say]');
var picked = reportWrap.querySelector('input[name=reason]:checked');
if (!picked) { tell(box, say('pick')); return; }
send.disabled = true;
tell(box, say('sending'));
var drawing = current.kind === 's';
post(reportWrap.getAttribute('data-report'),
{ kind: drawing ? 'drawing' : current.kind === 'c' ? 'comment' : 'post', target: drawing ? current.skribl : current.id,
reason: picked ? picked.value : 'other', note: (reportWrap.querySelector('.post-note').value || '').trim() },
{ 'X-Social-CSRF': token })
.then(function (j) {
if (j.status === 202) {
tell(box, say('reported'));
send.hidden = true;
var c = reportWrap.querySelector('.post-sheet-acts [data-make-close]');
if (c) { c.setAttribute('data-was', c.textContent); c.textContent = say('done'); }
return;
}
send.disabled = false;
tell(box, j.status === 429 ? say('report_limited') : j.error === 'network' ? say('network') : say('failed'));
});
});
}
var FOLD_EASE = 'cubic-bezier(0.4, 0, 0.2, 1)';
function foldAway(card, words) {
var list = card.parentElement, panel = card.closest('[data-prof-panel]');
var cards = Array.prototype.slice.call(list.querySelectorAll(':scope > .post-card'));
var at = cards.indexOf(card), next = cards[at + 1] || cards[at - 1] || null;
var to = next ? next.querySelector('.post-more') : doc.querySelector('.prof-tab[aria-current="page"]');
if (to) to.focus({ preventScroll: true });
tell(pageSay, '');
var gap = parseFloat(getComputedStyle(list).rowGap) || 0, still = !!(reduced && reduced.matches);
function gone() {
card.remove();
var none = panel && panel.querySelector('[data-prof-none]');
if (none && !list.querySelector('.post-card') && none.hidden) {
none.hidden = false;
if (none.animate) none.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, easing: 'ease' });
}
if (window.SocialToast) window.SocialToast.rise(words || say('deleted'), { plain: true, clear: '[data-prof-list] .post-card [data-post-menu]' });
else tell(pageSay, words || say('deleted'));
}
if (!card.animate) { gone(); return; }
card.style.pointerEvents = 'none';
var out = card.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 200, easing: 'ease', fill: 'forwards' });
out.onfinish = function () {
card.style.opacity = '0';
if (still) { gone(); return; }
var room = doc.createElement('div'), h = card.getBoundingClientRect().height;
room.style.overflow = 'hidden';
list.insertBefore(room, card);
room.appendChild(card);
var shut = room.animate([{ height: h + 'px', marginBottom: '0px' }, { height: '0px', marginBottom: -gap + 'px' }],
{ duration: 340, easing: FOLD_EASE, fill: 'forwards' });
shut.onfinish = function () { room.remove(); gone(); };
};
}
if (deleteWrap) {
deleteWrap.querySelector('[data-delete-now]').addEventListener('click', function (e) {
if (!current) return;
var b = e.currentTarget, box = deleteWrap.querySelector('[data-delete-say]'), was = current;
b.disabled = true;
tell(box, say('deleting'));
post(current.del || deleteWrap.getAttribute('data-delete').replace('__ID__', encodeURIComponent(current.id)), {},
{ 'X-Social-CSRF': token })
.then(function (j) {
var card = was.el;
if (j.ok && card && card.classList.contains('post-card') && card.closest('[data-profile]')) {
del.close(true);
b.disabled = false;
tell(box, '');
foldAway(card);
return;
}
if (j.ok && j.go) { window.location.assign(j.go); return; }
b.disabled = false;
tell(box, why(j));
});
});
}
if (studioWrap) {
studioWrap.querySelector('[data-studio-now]').addEventListener('click', function (e) {
if (!current || !current.studio) return;
var b = e.currentTarget, box = studioWrap.querySelector('[data-studio-say]');
b.disabled = true;
tell(box, say('moving'));
post(current.studio, {}, { 'X-Social-CSRF': token }).then(function (j) {
if (j.ok && j.go) { window.location.assign(j.go); return; }
b.disabled = false;
tell(box, why(j));
});
});
}
var OWN = 'a, button, input, textarea, select, label, summary, [role="button"], [role="slider"], [role="group"], [tabindex]';
var ART = '.post-art';
var press = null;
doc.addEventListener('pointerdown', function (e) { press = { x: e.clientX, y: e.clientY }; }, true);
function moved(e) {
return e.detail > 0 && !!press && Math.abs(e.clientX - press.x) + Math.abs(e.clientY - press.y) > 6;
}
function selectedIn(card) {
var s = window.getSelection ? window.getSelection() : null;
return !!s && !s.isCollapsed && !!String(s).trim() && (card.contains(s.anchorNode) || card.contains(s.focusNode));
}
function tapped(e) {
var card = e.target && e.target.closest ? e.target.closest('.post-card') : null;
if (!card || e.defaultPrevented) return null;
var own = e.target.closest(OWN);
if (own && card.contains(own)) return null;
if (moved(e) || selectedIn(card)) return null;
return card;
}
function openCard(e) {
var card = e.target && e.target.closest ? e.target.closest('.post-card') : null;
if (!card) return;
var a = e.target.closest('a');
if (a && card.contains(a)) {
if (moved(e) && selectedIn(card)) e.preventDefault();
return;
}
if (e.button !== 0 || !tapped(e)) return;
var url = card.getAttribute('data-url');
if (!url) return;
if (e.ctrlKey || e.metaKey || e.shiftKey) window.open(url, '_blank', 'noopener');
else window.location.assign(url);
}
function inArt(e) { return !!(e.target && e.target.closest && e.target.closest(ART)); }
doc.addEventListener('click', function (e) { if (inArt(e)) openCard(e); }, true);
doc.addEventListener('click', function (e) { if (!inArt(e)) openCard(e); });
doc.addEventListener('auxclick', function (e) {
if (e.button !== 1) return;
var card = tapped(e);
if (card && card.getAttribute('data-url')) window.open(card.getAttribute('data-url'), '_blank', 'noopener');
});
if (doc.querySelector('.post-page')) try {
var here = new URL(window.location.href);
if (here.searchParams.has('note')) { here.searchParams.delete('note'); window.history.replaceState(window.history.state, '', here.pathname + here.search + here.hash); }
} catch (e) {   }
var page = doc.querySelector('.post-page[data-autoplay]');
function playOwn() {
if (!page || (reduced && reduced.matches) || !window.SkriblInline) return;
if (doc.documentElement.getAttribute('data-watch-self') === 'tap') return;
var players = window.SkriblInline.mount(page.querySelector('.post-art') || page);
var after = window.BloobySplash ? window.BloobySplash.after : function (fn) { fn(); };
if (players && players[0] && players[0].play && !players[0].el.classList.contains('is-wrapped')) after(function () { players[0].play(); });
}
window.SocialPlayOwn = playOwn;
var onWords = page && page.querySelector('.post-art :is([data-skribl-two], [data-skribl-name], [data-skribl-words])[data-at]');
if (onWords) page.addEventListener('skribl:turned', function back(e) {
if (e.detail.side !== 'skribl') return;
page.removeEventListener('skribl:turned', back);
playOwn();
});
else if (window.location.hash === '#sign' && page && window.SocialSign) leapt(function () { window.SocialSign.first(playOwn); });
else if (!(/^#c-/.test(window.location.hash || '') && doc.querySelector('[data-comments]'))) leapt(playOwn);
function leapt(f) { if (window.BloobyLeap) window.BloobyLeap.then(f); else f(); }
var peek = doc.querySelector('[data-pp-peek]');
var peekHead = peek ? (doc.querySelector('.db-strip .db-head') || doc.querySelector('.db-strip .db-row')) : null;
if (peek && peekHead) {
var peekStale = false, peekAsked = false, peekFoot = 0;
['.nav', '.ans-bar'].forEach(function (sel) {
var el = doc.querySelector(sel);
if (el && window.getComputedStyle(el).position === 'fixed') peekFoot += el.getBoundingClientRect().height;
});
var peekLook = function () {
peekAsked = false;
var edge = window.innerHeight - peekFoot - Math.max(44, peek.offsetHeight);
var there = peekHead.getClientRects().length > 0 && peekHead.getBoundingClientRect().top >= edge;
peek.classList.toggle('is-on', !peekStale && there);
};
var peekAsk = function () { if (!peekAsked) { peekAsked = true; window.requestAnimationFrame(peekLook); } };
window.SocialScroll.on(peekAsk);
window.addEventListener('resize', peekAsk);
window.addEventListener('pageshow', peekAsk);
peekLook();
peek.addEventListener('click', function (e) {
var to = doc.getElementById('dbTitle') || peekHead;
if (!to) return;
e.preventDefault();
var y = to.getBoundingClientRect().top + window.SocialScroll.y() - 96;
var still = !!(reduced && reduced.matches);
window.SocialScroll.to(Math.max(0, y), still ? 'auto' : 'smooth');
if (!to.hasAttribute('tabindex')) to.setAttribute('tabindex', '-1');
try { to.focus({ preventScroll: true }); } catch (err2) {   }
});
doc.addEventListener('social:eye', function () { peekStale = true; peek.classList.remove('is-on'); });
}
doc.addEventListener('click', function (e) {
var b = e.target && e.target.closest ? e.target.closest('.hands-seg > button[data-hands]') : null;
var box = b ? b.closest('[data-hands-box]') : null;
if (!box || b.getAttribute('aria-pressed') === 'true') return;
var want = b.getAttribute('data-hands');
var was = box.querySelector('[data-hands-view]:not([hidden])');
var now = box.querySelector('[data-hands-view="' + want + '"]');
if (!now || now === was) return;
var Inline = window.SkriblInline;
var before = was && Inline ? Inline.mount(was)[0] : null;
var playing = !!(before && before.state && before.state().state === 'playing');
Array.prototype.forEach.call(b.parentNode.querySelectorAll('button[data-hands]'), function (o) {
o.setAttribute('aria-pressed', o === b ? 'true' : 'false');
});
if (window.SocialPill) window.SocialPill.choose(b.parentNode, b);
if (before && before.pause) before.pause();
if (was) was.hidden = true;
now.classList.remove('is-in');
now.hidden = false;
void now.offsetWidth;
now.classList.add('is-in');
var after = Inline ? Inline.mount(now)[0] : null;
if (playing && after && after.play) after.play();
});
var feed = doc.querySelector('[data-feed]');
var more = doc.querySelector('[data-feed-next]');
if (feed && more) {
more.addEventListener('click', function () {
var next = more.getAttribute('data-feed-next');
if (!next) return;
more.disabled = true;
fetch(feed.getAttribute('data-more') + '?before=' + encodeURIComponent(next), { credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
.then(function (j) {
var box = doc.createElement('div');
box.innerHTML = j.html || '';
var added = Array.prototype.slice.call(box.children);
added.forEach(function (c) { feed.appendChild(c); });
added.forEach(function (c) { when(c); });
if (window.SkriblInline) window.SkriblInline.mount(feed);
if (j.next) more.setAttribute('data-feed-next', j.next);
else { more.setAttribute('data-feed-next', ''); more.hidden = true; }
more.disabled = false;
}, function () {
more.disabled = false;
tell(pageSay, say('network'));
});
});
}
})();
