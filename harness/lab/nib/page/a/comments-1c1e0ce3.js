
(function () {
'use strict';
var doc = document;
var root = doc.querySelector('[data-comments]');
if (!root) return;
var subject = root.getAttribute('data-subject') || '';
var subjectEl = subject ? doc.querySelector('[data-cm-subject]') : null;
var WORDS = {};
Array.prototype.forEach.call(doc.querySelectorAll('[data-comment-words] [data-word]'), function (w) {
WORDS[w.getAttribute('data-word')] = w.textContent;
});
function say(key, vars) {
var s = WORDS[key] || '';
Object.keys(vars || {}).forEach(function (k) { s = s.split('{' + k + '}').join(vars[k]); });
return s;
}
function tell(box, text) {
if (!box) return;
box.textContent = text || '';
box.hidden = !text;
}
var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
var token = tokenMeta ? tokenMeta.getAttribute('content') : '';
function answered(p) {
return p.then(function (r) {
return r.json().catch(function () { return {}; }).then(function (j) {
if (!j || typeof j !== 'object') j = {};
j.status = r.status;
return j;
});
}, function () { return { error: 'network' }; });
}
function send(url, body) {
return answered(fetch(url, { method: 'POST', credentials: 'same-origin',
headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': token },
body: JSON.stringify(body || {}) }));
}
function get(url) {
return answered(fetch(url, { credentials: 'same-origin', headers: { Accept: 'application/json' } }));
}
function why(j) {
if (j && j.error === 'rejected' && j.message) return j.message;
if (j && j.error && WORDS['c_' + j.error]) return say('c_' + j.error);
if (j && j.status === 413) return say('c_too_big');
if (j && j.status === 429) return say('c_limited');
if (j && j.status === 403) return say('c_stale');
if (j && j.status === 401) return say('c_signed_out');
if (j && j.status === 404) return say('c_gone');
return say('c_failed');
}
var bar = doc.querySelector('[data-ans-bar]');
var home = bar ? bar.parentNode : null;
var list = root.querySelector('[data-cm-list]');
var labelEl = root.querySelector('[data-cm-head]');
var countEl = root.querySelector('[data-cm-count]');
var nounEl = root.querySelector('[data-cm-noun]');
var pageSay = root.querySelector('[data-cm-page-say]');
var labelOff = 0;
function setCount(n) {
if (!countEl || typeof n !== 'number') return;
countEl.textContent = String(n);
if (nounEl) nounEl.textContent = nounEl.getAttribute(n === 1 ? 'data-one' : 'data-many') || nounEl.textContent;
if (!labelEl) return;
clearTimeout(labelOff);
if (n) {
labelEl.classList.remove('is-going');
if (labelEl.hidden) { labelEl.hidden = false; labelEl.classList.add('is-new'); }
return;
}
if (labelEl.hidden) return;
labelEl.classList.remove('is-new');
labelEl.classList.add('is-going');
labelOff = setTimeout(function () { labelEl.hidden = true; labelEl.classList.remove('is-going'); }, 420);
}
var pageCloud = doc.querySelector('.post-page > .post-row .post-count[data-none]');
function rowSays(n) {
if (!pageCloud || typeof n !== 'number') return;
var c = pageCloud.querySelector('span');
if (!c && n) { c = doc.createElement('span'); pageCloud.appendChild(c); }
if (c) { if (n) c.textContent = String(n); else pageCloud.removeChild(c); }
var none = pageCloud.getAttribute('data-none');
var noun = (nounEl && nounEl.getAttribute(n === 1 ? 'data-one' : 'data-many')) || '';
pageCloud.setAttribute('aria-label', !n || !noun ? none
: n + ' ' + noun + (pageCloud.hasAttribute('data-cm-new') ? ' · ' + none : ''));
}
function counted(n, by) {
if (!subjectEl) { setCount(n); rowSays(n); return; }
var now = Math.max(0, (+(countEl && countEl.textContent) || 0) + by);
setCount(now);
var row = subjectEl.querySelector(':scope > .cm-row .post-count');
if (!row) return;
var c = row.querySelector('span');
if (!c && now) { c = doc.createElement('span'); row.appendChild(c); }
if (c) { if (now) c.textContent = String(now); else row.removeChild(c); }
}
var CHAIN_MAX = 10;
function plural(n, one, many) { return n === 1 ? say(one) : say(many, { n: n }); }
function proto(name) {
var t = doc.querySelector('template[' + name + ']');
return t ? t.content.firstElementChild.cloneNode(true) : null;
}
function tallyTo(li, n) {
if (n) li.setAttribute('data-replies', String(n)); else li.removeAttribute('data-replies');
var acts = li.querySelector(':scope > .cm-main > .cm-acts');
var host = acts && (acts.querySelector('[data-cm-answer]') || acts.querySelector('.cm-tally'));
if (host) {
var c = host.querySelector('.cm-n');
if (n && !c && !host.classList.contains('cm-tally')) {
c = proto('data-cm-n-proto');
host.insertBefore(c, host.querySelector('.cm-word'));
}
if (c) { if (n) c.textContent = String(n); else c.parentNode.removeChild(c); }
if (host.hasAttribute('data-cm-answer')) {
if (n) host.setAttribute('aria-label', plural(n, 'c_reply_one', 'c_reply_many'));
else host.removeAttribute('aria-label');
}
}
var rm = li.nextElementSibling;
if (rm && rm.classList.contains('cm-rm') && rm.getAttribute('data-rm') === li.getAttribute('data-comment')) {
if (n) {
rm.setAttribute('data-n', String(n));
rm.querySelector('[data-rm-words]').textContent = plural(n, 'c_more_one', 'c_more_many');
} else rm.parentNode.removeChild(rm);
}
}
function recount(counts) {
Object.keys(counts || {}).forEach(function (id) {
var li = doc.getElementById('c-' + id);
if (li) tallyTo(li, +counts[id] || 0);
});
}
function glowCount(li) {
var acts = li.querySelector(':scope > .cm-main > .cm-acts');
var c = acts && acts.querySelector('[data-cm-answer], .cm-tally');
if (!c) return;
c.classList.add('is-glow');
setTimeout(function () { c.classList.remove('is-glow'); }, GLOW_MS);
}
function landing(top, first) {
if (!first || top.classList.contains('is-gone')) return null;
if (top.parentNode === list) {
if (top.querySelector(':scope > .cm-chain')) return null;
var ol = doc.createElement('ol');
ol.className = 'cm-chain';
top.insertBefore(ol, fold && fold.parentNode === top ? fold : null);
return { parent: ol, before: null };
}
var chain = top.parentNode;
if (!chain || !chain.classList || !chain.classList.contains('cm-chain') || top.nextElementSibling) return null;
if (chain.querySelectorAll(':scope > .cm').length >= CHAIN_MAX) return null;
return { parent: chain, before: null };
}
function band(li) {
if (!li || !li.parentNode || !li.parentNode.hasAttribute || !li.parentNode.hasAttribute('data-cm-list')) return;
var prev = li.previousElementSibling, next = li.nextElementSibling;
while (prev && !prev.classList.contains('cm')) prev = prev.previousElementSibling;
while (next && !next.classList.contains('cm')) next = next.nextElementSibling;
li.classList.toggle('is-band', prev ? !prev.classList.contains('is-band') : next ? !next.classList.contains('is-band') : true);
}
function settle(el) {
if (window.SocialWhen) window.SocialWhen(el);
if (window.SkriblInline) window.SkriblInline.mount(el);
fitQuiet(el);
}
function fitQuiet(el) {
var all = el.matches && el.matches('.cm.is-quiet') ? [el] : [];
Array.prototype.forEach.call(el.querySelectorAll ? el.querySelectorAll('.cm.is-quiet') : [], function (li) { all.push(li); });
all.forEach(function (li) {
var f = li.querySelector(':scope > .cm-fold-line');
if (f) li.style.setProperty('--cm-fold-h', Math.ceil(f.getBoundingClientRect().height) + 'px');
});
}
var refit = 0;
window.addEventListener('resize', function () {
cancelAnimationFrame(refit);
refit = requestAnimationFrame(function () { fitQuiet(root); });
});
var EASE = 'cubic-bezier(0.4, 0, 0.2, 1)';
function show(li) {
var f = li.querySelector(':scope > .cm-fold-line');
var main = li.querySelector(':scope > .cm-main'), face = li.querySelector(':scope > .face-ring');
if (!f || !main || li.hasAttribute('data-showing')) return;
li.setAttribute('data-showing', '');
var had = doc.activeElement === f;
var was = main.getBoundingClientRect().height;
main.style.height = 'auto';
var h = main.getBoundingClientRect().height;
main.style.height = was + 'px';
void main.offsetHeight;
var rm = still(), fade = rm ? 'opacity 0.22s ease 0.16s' : 'opacity 0.24s ease 0.18s';
main.style.transition = (rm ? 'height 0s linear 0.16s' : 'height 0.34s ' + EASE + ' 0.06s') + ', ' + fade;
if (face) face.style.transition = fade;
f.style.transition = 'opacity 0.16s ease';
main.style.height = h + 'px';
f.style.opacity = '0';
f.style.pointerEvents = 'none';
[face, main].forEach(function (x) { if (x) { x.style.visibility = 'visible'; x.style.opacity = '1'; } });
var done = false, t = 0;
function end() {
if (done) return;
done = true;
clearTimeout(t);
main.removeEventListener('transitionend', on);
if (f.parentNode) f.parentNode.removeChild(f);
li.classList.remove('is-quiet');
li.removeAttribute('data-showing');
li.style.removeProperty('--cm-fold-h');
[face, main].forEach(function (x) {
if (!x) return;
['height', 'transition', 'visibility', 'opacity'].forEach(function (k) { x.style.removeProperty(k); });
});
if (had) {
var next = main.querySelector('.cm-acts button');
if (next) next.focus({ preventScroll: true });
}
}
function on(e) { if (e.target === main && e.propertyName === 'opacity') end(); }
main.addEventListener('transitionend', on);
t = setTimeout(end, 800);
}
function hideFold(li, words) {
var main = li.querySelector(':scope > .cm-main'), face = li.querySelector(':scope > .face-ring');
if (!main || li.classList.contains('is-quiet') || li.hasAttribute('data-showing')) return;
li.setAttribute('data-showing', '');
var f = doc.createElement('button');
f.type = 'button';
f.className = 'cm-fold-line';
f.setAttribute('data-cm-show', '');
var ic = doc.querySelector('[data-cm-fold-ic]');
f.innerHTML = '<span class="cm-fold-ic"></span><span class="cm-fold-words"></span>';
if (ic) f.firstChild.innerHTML = ic.innerHTML;
f.lastChild.textContent = words + ' ';
var sh = doc.createElement('span');
sh.className = 'cm-show';
sh.textContent = say('c_show');
f.lastChild.appendChild(sh);
f.style.opacity = '0';
li.insertBefore(f, li.firstChild);
var fh = Math.ceil(f.getBoundingClientRect().height);
var was = main.getBoundingClientRect().height, to = Math.max(0, fh - 12);
main.style.height = was + 'px';
main.style.overflow = 'hidden';
void main.offsetHeight;
var rm = still();
main.style.transition = (rm ? 'height 0s linear 0.16s' : 'height 0.34s ' + EASE + ' 0.06s') + ', opacity 0.16s ease';
if (face) face.style.transition = 'opacity 0.16s ease';
f.style.transition = rm ? 'opacity 0.22s ease 0.16s' : 'opacity 0.24s ease 0.18s';
main.style.height = to + 'px';
[face, main].forEach(function (x) { if (x) x.style.opacity = '0'; });
f.style.opacity = '1';
var done = false, t = 0;
function end() {
if (done) return;
done = true;
clearTimeout(t);
f.removeEventListener('transitionend', on);
li.style.setProperty('--cm-fold-h', fh + 'px');
li.classList.add('is-quiet');
li.removeAttribute('data-showing');
[face, main].forEach(function (x) {
if (!x) return;
['height', 'transition', 'opacity', 'overflow'].forEach(function (k) { x.style.removeProperty(k); });
});
['transition', 'opacity'].forEach(function (k) { f.style.removeProperty(k); });
}
function on(e) { if (e.target === f && e.propertyName === 'opacity') end(); }
f.addEventListener('transitionend', on);
t = setTimeout(end, 800);
}
fitQuiet(root);
var reduced = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
function still() { return !!(reduced && reduced.matches); }
var desk = window.matchMedia ? window.matchMedia('(min-width: 900px)') : null;
function onDesk() { return !!(desk && desk.matches); }
function reveal(el) {
var r = el.getBoundingClientRect(), floor = window.innerHeight;
var nav = doc.querySelector('body > .nav');
if (nav) {
var b = nav.getBoundingClientRect();
if (b.top > floor / 2) floor = b.top;
}
if (bar && !onDesk()) floor = Math.min(floor, bar.getBoundingClientRect().top);
var over = r.bottom - (floor - 12);
if (over > 0) window.SocialScroll.by(Math.min(over, r.top - 12), still() ? 'auto' : 'smooth');
}
function after(el, prop, ms, fn) {
if (still()) { fn(); return null; }
var done = false, t = 0;
function on(e) { if (e.target === el && e.propertyName === prop) end(); }
function off() { done = true; clearTimeout(t); el.removeEventListener('transitionend', on); }
function end() { if (done) return; off(); fn(); }
el.addEventListener('transitionend', on);
t = setTimeout(end, ms);
return off;
}
var box = doc.querySelector('[data-cm-box]');
var fold = doc.querySelector('[data-cm-fold]');
var foldIn = fold ? fold.querySelector('.cm-fold-in') : null;
var sayers = Array.prototype.slice.call(doc.querySelectorAll('[data-cm-new]'));
var icon = bar ? bar.querySelector('.cm-say') : null;
var words = box ? box.querySelector('[data-cm-words]') : null;
var label = box ? box.querySelector('[data-cm-label]') : null;
var left = box ? box.querySelector('[data-cm-left]') : null;
var postBtn = box ? box.querySelector('[data-cm-post]') : null;
var sayBox = box ? box.querySelector('[data-cm-say]') : null;
var hint = words ? words.getAttribute('placeholder') : '';
var LIMIT = words ? (+words.getAttribute('maxlength') || 500) : 500;
var answering = null;
var sending = false;
var draftWrap = box ? box.querySelector('[data-cm-draft]') : null;
var draftBox = draftWrap ? draftWrap.querySelector('.skribl-inline') : null;
var chips = box ? Array.prototype.slice.call(box.querySelectorAll('[data-cm-open]')) : [];
var draft = null;
var sheetWrap = box ? doc.getElementById('commentBoxSheet') : null;
var slot = sheetWrap ? sheetWrap.querySelector('[data-cm-slot]') : null;
var sheetTitle = sheetWrap ? sheetWrap.querySelector('[data-cm-sheet-title]') : null;
var homeTitle = sheetTitle ? sheetTitle.textContent : '';
var quote = sheetWrap ? sheetWrap.querySelector('[data-cm-quote]') : null;
var postWords = doc.querySelector('.post-page > .post-words');
var sheetOpeners = [];
var sheetAfter = null;
var sheet = sheetWrap && window.SocialSheet ? window.SocialSheet(sheetWrap, {
openers: sheetOpeners, doorCloses: false, ownTouch: '.composer-words, .composer-draft',
first: function () { return words; },
onSettled: function () {
if (sheet.isOpen()) return;
answering = null;
lift();
var then = sheetAfter;
sheetAfter = null;
if (then) then();
}
}) : null;
function grow() {
if (!words) return;
words.style.height = 'auto';
if (words.scrollHeight) words.style.height = words.scrollHeight + 'px';
var n = LIMIT - words.value.length;
left.textContent = n <= 100 ? say('c_left', { n: n }) : '';
holdPost();
}
if (words) { words.addEventListener('input', function () { grow(); keep(); }); grow(); }
if (words && window.SocialMentions) window.SocialMentions(words, box.querySelector('#cmMentions'));
function pressed(btn, on) { if (btn) btn.setAttribute('aria-expanded', on ? 'true' : 'false'); }
function topOf(li) {
var t = li;
while (t.parentNode && t.parentNode.classList && t.parentNode.classList.contains('cm-chain')) t = t.parentNode.closest('.cm');
return t;
}
function aim(li) {
if (!li && subjectEl) li = subjectEl;
var name = li ? li.getAttribute('data-first') || '' : '';
words.setAttribute('placeholder', li ? say('c_answer', { name: name }) : hint);
label.textContent = li ? say('c_answer_label', { name: name }) : say('c_say');
if (sheetTitle) sheetTitle.textContent = li ? say('c_answer_label', { name: name }) : homeTitle;
if (quote) {
var w = !li ? postWords : li === subjectEl ? li.querySelector(':scope > .post-words')
: li.querySelector(':scope > .cm-main .cm-words');
var text = w ? w.textContent.replace(/\s+/g, ' ').trim() : '';
quote.textContent = text ? say('c_quote', { words: text }) : '';
quote.hidden = !text;
}
}
function house() {
var want = onDesk() || !slot ? foldIn : slot;
if (want && box.parentNode !== want) want.appendChild(box);
}
function named() {
sayers.forEach(function (b) {
if (onDesk()) { b.removeAttribute('aria-haspopup'); b.setAttribute('aria-controls', 'commentFold'); }
else { b.setAttribute('aria-haspopup', 'dialog'); b.setAttribute('aria-controls', 'commentBoxSheet'); }
});
}
if (box) named();
var keyboard = sheet && window.SocialKeyboard
? window.SocialKeyboard(sheetWrap, 'cm-kb', function () { return sheet.isOpen(); }) : null;
function lift() { if (keyboard) keyboard.watch(); }
function rise(li, btns) {
if (!sheet || sheet.isOpen()) return;
house();
var to = li || subjectEl;
answering = to ? { id: to.getAttribute('data-comment'), btn: btns[0] } : null;
aim(li);
tell(sayBox, '');
sheetOpeners.length = 0;
btns.forEach(function (b) { if (b) sheetOpeners.push(b); });
sheet.open(btns[0]);
grow();
lift();
}
var at = null;
var homeBtn = null;
var closing = false;
var foldOff = null;
var afterFold = null;
function placeOf() { return fold.parentNode === home ? root : fold.parentNode; }
function placeFold(top) {
if (top) { if (fold.parentNode !== top) top.appendChild(fold); }
else if (fold.parentNode !== home) home.appendChild(fold);
}
function unfold(top) {
var where = top || root;
if (at === where) return;
if (at) { afterFold = function () { unfold(top); }; shutFold('quick'); return; }
if (closing && placeOf() !== where) { afterFold = function () { unfold(top); }; return; }
if (foldOff) foldOff();
foldOff = null;
closing = false;
afterFold = null;
house();
placeFold(top);
fold.classList.remove('is-quick', 'is-still');
foldIn.hidden = false;
void fold.offsetHeight;
fold.classList.add('is-open');
at = where;
words.focus({ preventScroll: true });
grow();
foldOff = after(fold, 'grid-template-rows', 500, function () {
foldOff = null;
if (at !== where) return;
fold.classList.add('is-still');
reveal(box);
});
}
function shutFold(how, done) {
if (!at) { if (done) done(); return; }
if (foldOff) foldOff();
fold.classList.remove('is-still');
fold.classList.toggle('is-quick', how === 'quick');
fold.classList.remove('is-open');
at = null;
closing = true;
foldOff = after(fold, 'grid-template-rows', 500, function () {
foldOff = null;
closing = false;
fold.classList.remove('is-quick');
placeFold(null);
foldIn.hidden = true;
if (done) done();
var next = afterFold;
afterFold = null;
if (next) next();
});
}
function putAway(stay) {
var was = answering;
answering = null;
afterFold = null;
pressed(was && was.btn, false);
pressed(icon, false);
var inside = !stay && box.contains(doc.activeElement);
var from = homeBtn;
homeBtn = null;
shutFold('quick');
if (inside) {
var back = was && was.btn && was.btn.isConnected ? was.btn : from && from.isConnected ? from : icon;
if (back) back.focus({ preventScroll: true });
}
}
function sayNew(btn) {
if (!box || sending) return;
if (!onDesk()) { rise(null, btn === icon ? [icon] : [btn, icon]); return; }
if (at === root) { putAway(); return; }
if (answering) pressed(answering.btn, false);
answering = subjectEl ? { id: subject, btn: btn } : null;
homeBtn = !subjectEl && btn !== icon ? btn : null;
aim(null);
tell(sayBox, '');
pressed(icon, true);
unfold(null);
}
function answer(li, btn) {
if (!box || sending) return;
if (!onDesk()) { rise(li, [btn]); return; }
var top = topOf(li), id = li.getAttribute('data-comment');
if (at === top && answering && answering.id === id) { putAway(); return; }
if (answering) pressed(answering.btn, false);
pressed(icon, false);
answering = { id: id, btn: btn };
aim(li);
tell(sayBox, '');
pressed(btn, true);
if (at === top) { words.focus({ preventScroll: true }); return; }
unfold(top);
}
if (box) {
doc.addEventListener('keydown', function (e) {
if (e.key !== 'Escape' || !at || sending || !onDesk()) return;
if (doc.querySelector('.make.is-open, .facepad.is-open')) return;
e.preventDefault();
putAway();
});
doc.addEventListener('pointerdown', function (e) {
if (!at || sending || !onDesk()) return;
var t = e.target;
if (!t || !t.closest || fold.contains(t)) return;
if (t.closest('[data-cm-new], [data-cm-answer], .make, .facepad')) return;
putAway(true);
}, true);
if (desk && desk.addEventListener) {
desk.addEventListener('change', function () {
if (sheet && sheet.isOpen()) sheet.close(true);
if (at) putAway();
named();
});
}
}
function attach(payload, over, lines, at) {
draft = { payload: payload, over: over, lines: lines || null, at: at || Date.now() };
draftWrap.hidden = false;
showsSay(lines || null);
var drawn = draftBox && window.SkriblInline ? window.SkriblInline.attach(draftBox, payload) : null;
if (window.SocialGround) window.SocialGround(draftWrap, drawn);
chips.forEach(function (c) { c.hidden = true; });
tell(sayBox, '');
keep();
if (filling) return;
var edit = box.querySelector('[data-cm-edit]');
if (edit) edit.focus({ preventScroll: true });
}
function unattach(focus) {
if (draft && draft.over) { draft.over.forget(FOR, draft.over.pad.editor()); draft.over.pad.clear(); }
draft = null;
showsSay(null);
if (draftWrap) draftWrap.hidden = true;
if (window.SocialGround) window.SocialGround(draftWrap, null);
chips.forEach(function (c) { c.hidden = false; });
keep();
if (focus && chips[0]) chips[0].focus({ preventScroll: true });
}
var shows = box ? box.querySelector('[data-cm-shows]') : null;
var showStart = box ? box.querySelector('[data-cm-show="start"]') : null;
var showBefore = box ? box.querySelector('[data-cm-show="before"]') : null;
var showPaper = box ? box.querySelector('[data-cm-show="paper"]') : null;
function showSay(btn, said) {
if (!btn) return;
btn.hidden = !said;
var w = btn.querySelector('[data-cm-show-words]');
if (w) w.textContent = said || '';
}
function paperSay(btn, paper) {
if (!btn) return;
btn.hidden = paper === null;
var w = btn.querySelector('[data-cm-show-words]'), act = btn.querySelector('[data-cm-show-act]');
if (w) w.textContent = paper || 'none';
if (act) act.textContent = paper ? 'Change' : 'Add';
}
function showsSay(L) {
if (!shows) return;
var paper = L && typeof L.paper === 'string' ? L.paper : null;
showSay(showStart, L && L.start);
showSay(showBefore, paper ? null : L && L.before);
paperSay(showPaper, paper);
shows.hidden = !(L && (L.start || L.before || paper !== null));
}
[showStart, showBefore, showPaper].forEach(function (btn) {
if (btn) btn.addEventListener('click', function () {
if (!draft || !draft.over || sending) return;
draft.over.sheet(btn, btn === showPaper ? 'paper' : btn === showStart ? 'speed' : 'wrap');
});
});
var FOR = 'say:' + root.getAttribute('data-new'), overs = {};
chips.forEach(function (chip) {
var wrap = doc.getElementById(chip.getAttribute('data-cm-open') === 'flip' ? 'commentFlip' : 'commentPad');
var over = window.SocialPadOverlay ? window.SocialPadOverlay(wrap, {
editor: chip.getAttribute('data-cm-open'),
openers: [chip],
onDone: function (payload, preview, hasAudio, lines) { attach(payload, over, lines); },
onLost: function (words) { tell(sayBox, words); }
}) : null;
if (over) { over.keep(FOR); overs[chip.getAttribute('data-cm-open')] = over; }
chip.addEventListener('click', function () {
if (!over || sending) return;
tell(sayBox, '');
over.open(chip);
});
});
if (box && draftWrap) {
box.querySelector('[data-cm-edit]').addEventListener('click', function (e) {
if (draft && draft.over && !sending) draft.over.open(e.currentTarget);
});
box.querySelector('[data-cm-remove]').addEventListener('click', function () {
if (!draft || sending) return;
unattach(true);
});
}
var K = window.SocialKept, keepTimer = 0, filling = false;
function keepNow() {
clearTimeout(keepTimer);
keepTimer = 0;
if (filling || sending || !K || !words) return;
if (!words.value.trim() && !draft) { K.drop(FOR); return; }
K.put(FOR, { words: words.value, drawing: draft
? { payload: draft.payload, editor: draft.over.pad.editor(), lines: draft.lines, at: draft.at } : null });
}
function keep() {
if (filling) return;
clearTimeout(keepTimer);
keepTimer = setTimeout(keepNow, 400);
}
window.addEventListener('pagehide', function () { if (keepTimer) keepNow(); });
doc.addEventListener('visibilitychange', function () { if (doc.visibilityState === 'hidden' && keepTimer) keepNow(); });
function fill(s) {
if (!s || draft) return;
var typed = words.value.trim() ? words.value : '';
filling = true;
try {
words.value = K.once(s.words, typed);
grow();
var d = s.drawing, over = d && (overs[d.editor] || overs.pad);
if (over) {
over.pad.setPayload(d.payload, d.editor, d.at);
attach(d.payload, over, d.lines, d.at);
}
} finally { filling = false; }
if (typed) keep();
}
if (words && K) K.get(FOR, '', fill).then(fill);
function arrive(li, parent, before, extra, then, out) {
var x = '-' + (out || 10) + 'px';
li.style.opacity = '0';
li.style.clipPath = 'inset(0 ' + x + ' 100% ' + x + ')';
var was = parent.getBoundingClientRect().height;
parent.insertBefore(li, before);
band(li);
settle(li);
var h = li.getBoundingClientRect().height;
extra = (extra || 0) + Math.max(0, parent.getBoundingClientRect().height - was - h);
if (still()) li.style.clipPath = '';
else {
li.style.marginBottom = -(h + extra) + 'px';
li.style.clipPath = 'inset(0 ' + x + ' ' + h + 'px ' + x + ')';
}
void li.offsetHeight;
li.classList.add('is-growing');
li.style.marginBottom = '';
if (!still()) li.style.clipPath = 'inset(0 ' + x + ' 0px ' + x + ')';
li.style.opacity = '';
function done() {
li.classList.remove('is-growing');
li.style.clipPath = '';
if (then) then();
}
if (still()) setTimeout(done, 300);
else after(li, 'margin-bottom', 600, done);
}
var postWord = postBtn ? postBtn.textContent : '';
function holdPost() {
if (!postBtn || postBtn.style.minWidth) return;
var was = postBtn.textContent;
postBtn.textContent = say('c_posting');
var w = postBtn.getBoundingClientRect().width;
postBtn.textContent = was;
if (w > 0) postBtn.style.minWidth = Math.ceil(w) + 'px';
}
function busy(on) {
postBtn.disabled = on;
postBtn.textContent = on ? say('c_posting') : postWord;
sayBox.classList.toggle('sr', on);
tell(sayBox, on ? say('c_posting') : '');
}
if (box) {
postBtn.addEventListener('click', function () {
if (sending) return;
if (!words.value.trim() && !draft) { tell(sayBox, say('c_empty')); return; }
sending = true;
busy(true);
var body = { words: words.value };
if (draft) body.payload = draft.payload;
if (answering) body.answer_to = answering.id;
send(root.getAttribute('data-new'), body).then(function (j) {
if (!(j.ok && j.html)) { sending = false; busy(false); tell(sayBox, why(j)); return; }
function tidy() {
sending = false;
busy(false);
words.value = '';
grow();
if (draft) unattach(false);
keepNow();
}
var holder = doc.createElement('div');
holder.innerHTML = j.html;
var li = holder.querySelector('.cm');
if (!li) { tidy(); return; }
var top = j.under ? doc.getElementById('c-' + j.under) : null;
var under = !!top;
var was = answering;
answering = null;
afterFold = null;
homeBtn = null;
pressed(was && was.btn, false);
pressed(icon, false);
if (sheet && sheet.isOpen()) { sheetAfter = tidy; sheet.close(true); }
else if (!at) tidy();
if (under) {
recount(j.counts);
var spot = landing(top, (+(j.counts || {})[j.under] || 0) === 1);
if (spot) {
arrive(li, spot.parent, spot.before, 0, function () { reveal(li); });
glow(li);
} else glowCount(top);
if (at) shutFold('posted', tidy);
counted(j.count, 1);
var back = spot ? li.querySelector('[data-cm-answer]') : was && was.btn;
if (back && doc.contains(back)) back.focus({ preventScroll: true });
return;
}
if (subject && j.under === subject) {
arrive(li, list, null, 0, function () { reveal(li); });
} else {
arrive(li, list, list.firstChild, 0);
}
if (at) shutFold('posted', tidy);
counted(j.count, 1);
glow(li);
var next = subject && j.under === subject ? li.querySelector('[data-cm-answer]') : icon;
if (next) next.focus({ preventScroll: true });
});
});
}
var outWrap = box ? null : doc.getElementById('commentOutSheet');
var out = outWrap && window.SocialSheet ? window.SocialSheet(outWrap, {
openers: sayers, doorCloses: false,
first: function () { return outWrap.querySelector('.post-sheet-acts [data-make-close]'); }
}) : null;
var cloud = !subjectEl ? doc.querySelector('.post-page > .post-row .post-count[data-cm-new]') : null;
function absolute(url) { return new URL(url, window.location.href).href; }
function copy(url, box, row, said) {
function byHand() { tell(box, say('c_copy_by_hand', { url: url })); }
tell(box, '');
if (navigator.clipboard && navigator.clipboard.writeText) {
navigator.clipboard.writeText(url).then(function () { window.SocialCopied(row, say(said || 'c_copied_row'), say('c_copied')); }, byHand);
} else byHand();
}
var menuWrap = doc.getElementById('commentSheet');
var reportWrap = doc.getElementById('commentReportSheet');
function firstAct(wrap) {
return function () {
return Array.prototype.filter.call(wrap.querySelectorAll('.post-act'), function (b) { return !b.hidden; })[0] || null;
};
}
var menu = menuWrap && window.SocialSheet ? window.SocialSheet(menuWrap, { doorCloses: false, first: firstAct(menuWrap) }) : null;
var report = reportWrap && window.SocialSheet
? window.SocialSheet(reportWrap, { doorCloses: false, ownTouch: '.post-note',
first: function () { return reportWrap.querySelector('input[name=reason]'); } })
: null;
var current = null, opener = null;
doc.addEventListener('click', function (e) {
if (!e.target || !e.target.closest) return;
if (!root.contains(e.target) && !(subjectEl && subjectEl.contains(e.target)) && !(bar && bar.contains(e.target))
&& !(cloud && cloud.contains(e.target))) return;
var q = e.target.closest('[data-cm-show]');
if (q) {
e.preventDefault();
show(q.closest('.cm'));
return;
}
var a = e.target.closest('[data-cm-answer]');
if (a && box) {
e.preventDefault();
answer(a.closest('.cm'), a);
return;
}
var n = e.target.closest('[data-cm-new]');
if (n) {
e.preventDefault();
if (box) sayNew(n);
else if (out) out.open(n);
return;
}
var bub = e.target.closest('.cm-bubble, .cm.is-gone > .cm-main');
if (bub && !e.target.closest('a, button, input, textarea, .cm-art') && !e.defaultPrevented) {
var sel = window.getSelection && window.getSelection();
var to = bub.closest('.cm');
if (to && to.getAttribute('data-url') && !(sel && !sel.isCollapsed && bub.contains(sel.anchorNode))) {
window.location.assign(to.getAttribute('data-url'));
return;
}
}
var m = e.target.closest('[data-cm-menu]');
if (m && menu) {
e.preventDefault();
var li = m.closest('.cm') || m.closest('[data-cm-subject]');
current = { li: li, id: li.getAttribute('data-comment'), first: li.getAttribute('data-first') || '',
mine: li.hasAttribute('data-mine'), url: absolute(li.getAttribute('data-url') || ''),
page: li === subjectEl };
opener = m;
var postMine = root.hasAttribute('data-post-mine');
var bm = menuWrap.querySelector('[data-cm-act=bookmark]');
if (bm) {
var kept = li.hasAttribute('data-marked');
bm.hidden = !li.hasAttribute('data-markable') || !window.SocialMark;
bm.classList.toggle('is-marked', kept);
bm.querySelector('[data-bm-words]').textContent = say(kept ? 'c_bm_remove' : 'c_bm_add');
}
menuWrap.querySelector('[data-cm-act=delete]').hidden = !current.mine;
menuWrap.querySelector('[data-cm-act=remove]').hidden = current.mine || !postMine;
var hd = menuWrap.querySelector('[data-cm-act=hide]');
if (hd) {
var hid = li.hasAttribute('data-hid');
hd.hidden = current.mine || !postMine || current.page || !root.getAttribute('data-hide');
hd.querySelector('[data-cm-hide-name]').textContent = say(hid ? 'c_unhide' : 'c_hide');
hd.querySelector('[data-cm-hide-say]').textContent = say(hid ? 'c_unhide_say' : 'c_hide_say');
}
menuWrap.querySelector('[data-cm-act=report]').hidden = current.mine;
tell(menuWrap.querySelector('[data-cm-sheet-say]'), '');
window.SocialCopied.back();
Array.prototype.forEach.call(menuWrap.querySelectorAll('.post-act'), function (b) { b.disabled = false; });
menu.open(m);
}
});
function becomePlace(li, words) {
var face = li.querySelector(':scope > .face-ring'), main = li.querySelector(':scope > .cm-main');
if (!main) return;
if (fold && li.contains(fold)) putAway();
var parts = [face, main].filter(Boolean);
function swap() {
var from = main.getBoundingClientRect().height;
var ring = doc.createElement('span');
ring.className = 'cm-gone-face';
ring.setAttribute('aria-hidden', 'true');
var line = doc.createElement('p');
line.className = 'cm-gone';
line.textContent = words;
li.classList.add('is-gone');
li.removeAttribute('data-mine');
li.removeAttribute('data-first');
if (face) face.replaceWith(ring);
main.textContent = '';
main.appendChild(line);
main.style.removeProperty('opacity');
main.style.removeProperty('transition');
var to = main.getBoundingClientRect().height;
line.style.opacity = '0';
if (!still()) { main.style.height = from + 'px'; main.style.overflow = 'hidden'; }
void main.offsetHeight;
line.style.transition = 'opacity 0.24s ease ' + (still() ? '0s' : '0.08s');
line.style.opacity = '1';
if (still()) return;
main.style.transition = 'height 0.32s ' + EASE;
main.style.height = to + 'px';
after(main, 'height', 600, function () {
['height', 'overflow', 'transition'].forEach(function (k) { main.style.removeProperty(k); });
});
}
if (still()) { swap(); return; }
parts.forEach(function (x) { x.style.transition = 'opacity 0.16s ease'; x.style.opacity = '0'; });
setTimeout(swap, 170);
}
function drop(li) {
if (fold && li.contains(fold)) putAway();
li.classList.add('is-going');
var gone = false;
function off() {
if (gone) return;
gone = true;
var ol = li.parentNode;
if (ol) ol.removeChild(li);
if (ol && ol.classList.contains('cm-chain') && !ol.querySelector(':scope > .cm') && ol.parentNode) {
ol.parentNode.removeChild(ol);
}
}
li.addEventListener('transitionend', function (e) { if (e.target === li) off(); });
setTimeout(off, 400);
}
var hiding = {};
function hideAct(li, want, from, undoing) {
var id = li.getAttribute('data-comment');
if (hiding[id]) return;
hiding[id] = true;
send(root.getAttribute('data-hide').replace('__ID__', encodeURIComponent(id)), { hidden: want }).then(function (j) {
hiding[id] = false;
var T = window.SocialToast;
if (!j.ok) { if (T) T.rise(why(j), { plain: true }); return; }
if (want) {
li.setAttribute('data-hid', '');
hideFold(li, say(li.hasAttribute('data-reply') ? 'c_hid_reply' : 'c_hid'));
} else {
li.removeAttribute('data-hid');
if (li.classList.contains('is-quiet')) show(li);
}
if (T) T.rise(say(want ? 'c_hidden_done' : 'c_shown_done'), {
plain: true, undo: undoing ? null : function () {
if (from && from.isConnected) from.focus({ preventScroll: true });
hideAct(li, !want, from, true);
} });
});
}
if (menuWrap) {
menuWrap.addEventListener('click', function (e) {
var b = e.target.closest('[data-cm-act]');
if (!b || !current) return;
var act = b.getAttribute('data-cm-act'), sayIt = menuWrap.querySelector('[data-cm-sheet-say]');
if (act === 'copy') { copy(current.url, sayIt, b); return; }
if (act === 'bookmark' && window.SocialMark) {
menu.close(!!window.SocialMark.out);
window.SocialMark.act(current.li, opener);
return;
}
if (act === 'hide') {
menu.close();
hideAct(current.li, !current.li.hasAttribute('data-hid'), opener, false);
return;
}
if (act === 'share') {
if (navigator.share) navigator.share({ url: current.url }).catch(function () {   });
else copy(current.url, sayIt, b, 'c_copied_share');
return;
}
if (act === 'report' && report) {
menu.close(true);
var form = reportWrap.querySelector('[data-report-form]');
form.reset();
var go = reportWrap.querySelector('[data-cm-report-send]');
go.disabled = false;
go.hidden = false;
var c = reportWrap.querySelector('.post-sheet-acts [data-make-close]');
if (c && c.hasAttribute('data-was')) { c.textContent = c.getAttribute('data-was'); c.removeAttribute('data-was'); }
tell(reportWrap.querySelector('[data-cm-report-say]'), '');
report.open(opener);
return;
}
b.disabled = true;
tell(sayIt, say('c_deleting'));
var li = current.li;
send(root.getAttribute('data-drop').replace('__ID__', encodeURIComponent(current.id)), {}).then(function (j) {
b.disabled = false;
if (!j.ok) { tell(sayIt, why(j)); return; }
tell(sayIt, '');
menu.close(true);
if (current.page) {
if (j.place) window.location.reload();
else window.location.assign(subjectEl.getAttribute('data-up') || '/');
return;
}
counted(j.count, -1);
if (j.place) becomePlace(li, j.words || '');
else drop(li);
(j.dropped || []).forEach(function (id) { var x = doc.getElementById('c-' + id); if (x) drop(x); });
recount(j.counts);
});
});
}
if (reportWrap) {
reportWrap.querySelector('[data-report-form]').addEventListener('submit', function (e) {
e.preventDefault();
if (!current) return;
var go = reportWrap.querySelector('[data-cm-report-send]'), sayIt = reportWrap.querySelector('[data-cm-report-say]');
var picked = reportWrap.querySelector('input[name=reason]:checked');
if (!picked) { tell(sayIt, say('c_pick')); return; }
go.disabled = true;
tell(sayIt, say('c_sending'));
send(reportWrap.getAttribute('data-report'),
{ kind: 'comment', target: current.id, reason: picked ? picked.value : 'other',
note: (reportWrap.querySelector('.post-note').value || '').trim() })
.then(function (j) {
if (j.status === 202) {
tell(sayIt, say('c_reported'));
go.hidden = true;
var c = reportWrap.querySelector('.post-sheet-acts [data-make-close]');
if (c) { c.setAttribute('data-was', c.textContent); c.textContent = say('c_done'); }
return;
}
go.disabled = false;
tell(sayIt, j.status === 429 ? say('c_report_limited') : why(j));
});
});
}
var more = root.querySelector('[data-cm-next]');
function loadMore() {
var next = more ? more.getAttribute('data-cm-next') : '';
if (!next) return Promise.resolve(false);
more.disabled = true;
return fetch(root.getAttribute('data-more') + '?before=' + encodeURIComponent(next), { credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
.then(function (j) {
var holder = doc.createElement('div');
holder.innerHTML = j.html || '';
Array.prototype.slice.call(holder.children).forEach(function (li) { list.appendChild(li); band(li); settle(li); });
if (j.next) more.setAttribute('data-cm-next', j.next);
else { more.setAttribute('data-cm-next', ''); more.hidden = true; }
more.disabled = false;
return true;
}, function () {
more.disabled = false;
tell(pageSay, say('c_network'));
return false;
});
}
if (more) more.addEventListener('click', function () { loadMore(); });
var GLOW_MS = 900, FADE_MS = 1500, LAND_PAGES = 10;
function playOwn() { if (window.SocialPlayOwn) window.SocialPlayOwn(); }
function glow(li) {
var main = li.querySelector(':scope > .cm-main');
if (main) {
var own = main.getBoundingClientRect().bottom - li.getBoundingClientRect().top + 2;
li.style.setProperty('--cm-own', Math.max(0, Math.round(own)) + 'px');
}
li.classList.add('is-landed');
var done = false;
function end() {
if (done) return;
done = true;
li.classList.remove('is-landed', 'is-fading');
li.style.removeProperty('--cm-own');
}
setTimeout(function () {
li.classList.add('is-fading');
li.addEventListener('transitionend', function (e) { if (e.target === li && e.pseudoElement === '::before') end(); });
setTimeout(end, FADE_MS + 400);
}, GLOW_MS);
}
function drawOnce(art) {
if (still() || doc.documentElement.getAttribute('data-watch-self') === 'tap' || !window.SkriblInline) return;
var players = window.SkriblInline.mount(art);
var after = window.BloobySplash ? window.BloobySplash.after : function (fn) { fn(); };
if (players && players[0] && players[0].play && !players[0].el.classList.contains('is-wrapped')) after(function () { players[0].play(); });
}
function landed(li, brought) {
if (brought) li.scrollIntoView({ block: 'center', behavior: still() ? 'auto' : 'smooth' });
glow(li);
var art = li.querySelector(':scope > .cm-main .cm-art');
if (art) drawOnce(art); else playOwn();
}
(function land() {
var m = /^#(c-[A-Za-z0-9_-]+)$/.exec(window.location.hash || '');
if (!m) return;
var pages = 0;
(function look() {
var li = doc.getElementById(m[1]);
if (li && li.classList.contains('cm')) { landed(li, pages > 0); return; }
if (pages >= LAND_PAGES || !more || !more.getAttribute('data-cm-next')) { playOwn(); return; }
pages++;
loadMore().then(function (got) { if (got) look(); else playOwn(); });
})();
})();
if (window.location.hash === '#say') {
try { window.history.replaceState(window.history.state, '', window.location.pathname + window.location.search); }
catch (e) {   }
if (box) sayNew(icon);
}
})();
