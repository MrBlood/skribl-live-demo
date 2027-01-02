
(function () {
'use strict';
var doc = document;
var wrap = doc.getElementById('composeSheet');
if (!wrap || !window.SocialSheet) return;
var WORDS = {};
Array.prototype.forEach.call(doc.querySelectorAll('[data-compose-said] [data-word]'), function (w) {
WORDS[w.getAttribute('data-word')] = w.textContent;
});
function say(key) { return WORDS['cmp_' + key] || ''; }
function tell(box, text) {
if (!box) return;
box.textContent = text || '';
box.hidden = !text;
}
var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
var token = tokenMeta ? tokenMeta.getAttribute('content') : '';
var reduced = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
function still() { return !!(reduced && reduced.matches); }
function q(sel) { return wrap.querySelector(sel); }
function all(sel, root) { return Array.prototype.slice.call((root || wrap).querySelectorAll(sel)); }
var write = q('[data-compose-view="write"]'), pick = q('[data-compose-view="pick"]');
var words = q('[data-compose-words]'), left = q('[data-compose-left]');
var postBtn = q('[data-compose-post]'), sayBox = q('[data-compose-say]');
var draftWrap = q('[data-compose-draft]'), draftBox = draftWrap.querySelector('.skribl-inline');
var editBtn = q('[data-compose-edit]'), removeBtn = q('[data-compose-remove]');
var tools = all('[data-compose-open]'), yoursBtn = q('[data-compose-yours]');
var backBtn = q('[data-compose-back]'), pill = q('[data-compose-pill]');
var moreBtn = q('[data-compose-more]'), pickSay = q('[data-compose-pick-say]');
var lists = {};
all('[data-compose-list]').forEach(function (l) { lists[l.getAttribute('data-compose-list')] = l; });
var LIMIT = +(words.getAttribute('data-limit')) || 500;
function counted(v) {
var t = String(v || '');
if (t.normalize) t = t.normalize('NFC');
var lines = [];
t.replace(/\r\n?/g, '\n').split('\n').forEach(function (l) {
l = l.split(/\s+/).filter(Boolean).join(' ');
if (l || (lines.length && lines[lines.length - 1])) lines.push(l);
});
while (lines.length && !lines[lines.length - 1]) lines.pop();
return Array.from(lines.join('\n')).length;
}
var att = null;
var quoted = null;
var back = null;
var quoteBox = q('[data-compose-quote]');
var player = null;
var sending = false;
var view = 'write';
var tiled = null;
var WHO_START = wrap.getAttribute('data-who-start') || 'everyone';
var who = WHO_START;
var whoWrap = q('[data-compose-who]'), whoLine = q('[data-compose-who-line]'), whoCard = q('[data-compose-who-card]');
var whoWords = q('[data-compose-who-words]');
var whoSw = whoCard ? whoCard.querySelector('[data-who-switch]') : null;
var whoSay = whoCard ? whoCard.querySelector('[data-who-say]') : null;
var SW = window.SocialSwitch;
var fingers = window.matchMedia ? window.matchMedia('(hover: none) and (pointer: coarse)') : null;
var paper = q('.make-sheet');
function calm() { return !!(fingers && fingers.matches && paper); }
var openers = all('[data-make]', doc);
var sheet = window.SocialSheet(wrap, {
openers: openers, doorCloses: false, ownTouch: '.cmp-scroll, .cmp-lists',
first: function () { return view === 'pick' ? backBtn : (calm() ? paper : words); },
onSettled: function () {
if (editing && !editing.art && !sending) stopEditing();
wrap.classList.remove('is-under');
if (view !== 'write') show('write', true);
tell(pickSay, '');
lift();
whoFold();
}
});
function grow() {
words.style.height = 'auto';
if (words.scrollHeight) words.style.height = words.scrollHeight + 'px';
var n = LIMIT - counted(words.value), sr = left.parentNode && left.parentNode.querySelector('.sr');
left.textContent = n >= 0 ? String(n) : say('over').replace('{n}', String(-n));
if (sr) sr.hidden = n < 0;
}
words.addEventListener('input', function () { grow(); ready(); keep(); });
var scroller = q('.cmp-scroll');
function more() {
if (!scroller) return;
var below = scroller.scrollHeight - scroller.clientHeight - scroller.scrollTop;
var by = below > 1 ? Math.min(1, below / 34) : 0;
scroller.classList.toggle('is-more', by > 0);
if (by > 0) scroller.style.setProperty('--cmp-more', by.toFixed(2)); else scroller.style.removeProperty('--cmp-more');
}
if (scroller) {
scroller.addEventListener('scroll', more, { passive: true });
if (window.ResizeObserver) {
var sized = new ResizeObserver(more);
sized.observe(scroller);
Array.prototype.forEach.call(scroller.children, function (c) { sized.observe(c); });
}
}
words.addEventListener('keydown', function (e) {
if (e.key !== 'Enter' || !(e.ctrlKey || e.metaKey) || e.isComposing) return;
e.preventDefault();
postBtn.click();
});
grow();
if (window.SocialMentions) window.SocialMentions(words, q('#composeMentions'));
var keyboard = window.SocialKeyboard(wrap, 'cmp-kb', function () { return sheet.isOpen(); });
function lift() { keyboard.watch(); }
function can() {
if (back) return !!att;
return !!att || !!words.value.trim();
}
function ready() {
postBtn.setAttribute('aria-disabled', can() ? 'false' : 'true');
}
function playIt() {
if (player && player.play && !still()) player.play();
}
function attachPayload(payload, over, lines, at) {
att = { kind: 'payload', payload: payload, over: over, lines: lines || null,
door: over.what || 'post', made: over.pad.editor(), at: at == null ? Date.now() : at };
if (view !== 'write') show('write', true);
shown(true);
editBtn.hidden = false;
var shows = back && back.payload ? joined(back.payload, payload) : payload;
player = window.SkriblInline ? window.SkriblInline.attach(draftBox, shows) : null;
if (window.SocialGround) window.SocialGround(draftWrap, player);
keep();
if (restoring) return;
playIt();
editBtn.focus({ preventScroll: true });
}
function attachSkribl(id, payload) {
att = { kind: 'skribl', id: id, shows: payload };
shown(true);
editBtn.hidden = true;
player = window.SkriblInline ? window.SkriblInline.attach(draftBox, payload) : null;
if (window.SocialGround) window.SocialGround(draftWrap, player);
keep();
if (!restoring) playIt();
}
function shown(on) {
draftWrap.hidden = !on;
wrap.classList.toggle('has-drawing', !!on);
words.rows = on ? 1 : 3;
grow();
tell(sayBox, '');
ready();
whoFit();
showsFit();
itsFit();
}
function unattach(gone) {
if (att && att.over) {
if (gone) att.over.forget(att.door, att.made);
att.over.pad.clear();
}
if (player && player.pause) player.pause();
att = null;
player = null;
if (window.SocialGround) window.SocialGround(draftWrap, null);
who = WHO_START;
whoFold();
shown(false);
keep();
}
function has(v) {
if (v && typeof v === 'object') return Object.keys(v).length > 0;
return !!v;
}
function pagesOf(p) {
var fr = p && typeof p === 'object' && Array.isArray(p.frames) ? p.frames : null;
if (!fr || fr.length < 2 || (p.playbackMode != null && p.playbackMode !== 'flip')) return null;
for (var i = 0; i < fr.length; i++) if (!fr[i] || typeof fr[i] !== 'object' || Array.isArray(fr[i])) return null;
return fr;
}
function wordsFront(p) { return !!(p && p.bloob && p.bloob.front === 'bloob'); }
function wordsAlone(p) {
return wordsFront(p) && !(p.frames || []).some(function (f) { return f && (f.strokes && f.strokes.length || f.photo || f.baseSnapshot); });
}
function drawableHere(p) {
if (!p || typeof p !== 'object') return false;
if (wordsFront(p)) return true;
if (p.loop != null || p.under != null || p.beat != null) return false;
if (pagesOf(p)) return true;
if (!Array.isArray(p.frames) || p.frames.length !== 1) return false;
var f = p.frames[0];
if (!f || typeof f !== 'object' || Array.isArray(f)) return false;
return p.playbackMode == null || p.playbackMode === 'replay';
}
function whoFit() {
if (!whoWrap) return;
var on = !editing && !!att && !!SW && drawableHere(att.kind === 'skribl' ? att.shows : att.payload);
whoWrap.hidden = !on;
if (whoWords) whoWords.textContent = whoWords.getAttribute('data-says-' + who) || '';
}
function whoFold() {
if (!whoWrap) return;
whoCard.hidden = true;
whoLine.hidden = false;
whoLine.setAttribute('aria-expanded', 'false');
if (whoWords) whoWords.textContent = whoWords.getAttribute('data-says-' + who) || '';
}
function whoOpen() {
if (!whoWrap || !whoCard.hidden || sending) return;
var from = whoLine.getBoundingClientRect().height;
whoCard.hidden = false;
SW.press(whoSw, who, true);
SW.says(whoSay, who);
var to = whoCard.getBoundingClientRect().height;
var on = whoSw.querySelector('button[aria-pressed="true"]');
if (on) on.focus({ preventScroll: true });
whoLine.hidden = true;
whoLine.setAttribute('aria-expanded', 'true');
function seen() {
whoCard.style.overflow = '';
var box = whoCard.closest('.cmp-scroll');
if (!box) return;
var c = whoCard.getBoundingClientRect(), b = box.getBoundingClientRect();
if (c.bottom > b.bottom) box.scrollBy({ top: c.bottom - b.bottom + 8, behavior: still() ? 'auto' : 'smooth' });
}
if (!whoCard.animate) { seen(); return; }
whoCard.style.overflow = 'hidden';
var grow = whoCard.animate(still() ? [{ opacity: 0 }, { opacity: 1 }]
: [{ height: from + 'px', opacity: 0 }, { height: to + 'px', opacity: 1 }],
{ duration: still() ? 200 : 260, easing: 'cubic-bezier(0.2, 0.8, 0.2, 1)' });
grow.onfinish = grow.oncancel = seen;
}
if (whoWrap && SW) {
SW.watch(whoSw);
whoLine.addEventListener('click', whoOpen);
whoSw.addEventListener('click', function (e) {
var c = e.target.closest('button[data-choice]');
if (!c || sending) return;
who = c.getAttribute('data-choice');
keep();
SW.press(whoSw, who, false);
SW.says(whoSay, who);
});
}
var shows = q('[data-compose-shows]');
var showStart = q('[data-compose-show="start"]'), showBefore = q('[data-compose-show="before"]');
var showPaper = q('[data-compose-show="paper"]');
function showsFit() {
if (!shows) return;
var L = !editing && back && att && att.kind === 'payload' && att.over ? att.lines : null;
var paper = L && typeof L.paper === 'string' ? L.paper : null;
showSay(showStart, L && L.start);
showSay(showBefore, paper ? null : L && L.before);
paperSay(showPaper, paper);
shows.hidden = !(L && (L.start || L.before || paper !== null));
}
function showSay(btn, said) {
if (!btn) return;
btn.hidden = !said;
var w = btn.querySelector('[data-compose-show-words]');
if (w) w.textContent = said || '';
}
function paperSay(btn, paper) {
if (!btn) return;
btn.hidden = paper === null;
var w = btn.querySelector('[data-compose-show-words]'), act = btn.querySelector('[data-compose-show-act]');
if (w) w.textContent = paper || 'none';
if (act) act.textContent = paper ? 'Change' : 'Add';
}
[showStart, showBefore, showPaper].forEach(function (btn) {
if (btn) btn.addEventListener('click', function () {
if (!att || !att.over || sending) return;
att.over.art(null);
intoIts(btn);
att.over.sheet(btn, btn === showPaper ? 'paper' : btn === showStart ? 'speed' : 'wrap');
});
});
var itsWrap = q('[data-compose-its]'), itsLine = q('[data-compose-its-line]'), itsWords = q('[data-compose-its-words]');
function itsFit() {
var says = editBtn.querySelector('[data-words]');
if (says) says.textContent = says.getAttribute(att && wordsFront(att.payload) ? 'data-words' : 'data-drawing');
draftWrap.classList.toggle('is-words', !!att && wordsFront(att.payload));
if (wrapBtn) wrapBtn.hidden = !editing || !att || !att.over || wordsFront(att.payload);
if (!itsWrap) return;
var b = att && att.kind === 'payload' && att.over && att.payload && att.payload.bloob, on = !!(b && b.text) && !wordsAlone(att.payload);
itsWrap.hidden = !on;
if (on) itsWords.textContent = itsWords.getAttribute(b.for === 'me' ? 'data-says-me' : wordsFront(att.payload) ? 'data-says-front' : 'data-says-all');
}
if (itsLine) itsLine.addEventListener('click', function () {
if (!att || !att.over || sending) return;
att.over.art(editing ? null : artOffer());
intoIts(itsLine);
att.over.sheet(itsLine, 'words');
});
editBtn.addEventListener('click', function () {
if (att && att.over && !sending) { att.over.art(artOffer()); intoIts(editBtn); att.over.open(editBtn); }
});
removeBtn.addEventListener('click', function () {
if (!att || sending) return;
unattach(true);
if (tools[0]) tools[0].focus({ preventScroll: true });
});
function into(over, what) {
over.what = what;
over.keep(what);
}
function intoIts(btn) {
var a = att;
into(a.over, a.door);
if (a.over.pad.payload() === a.payload) return;
if (back && back.payload) a.over.underlay(theirs(), btn);
a.over.pad.setPayload(a.payload, a.made, a.at);
}
function theirs() { return { payload: back.payload, first: back.first, own: !!back.own, lines: true }; }
var overs = {};
tools.forEach(function (chip) {
var kind = chip.getAttribute('data-compose-open'), side = kind === 'bloob' ? 'bloob' : kind === 'pad' ? 'skribl' : '';
if (side === 'bloob') kind = 'pad';
var over = overs[kind] || (window.SocialPadOverlay ? window.SocialPadOverlay(doc.getElementById(kind === 'flip' ? 'composeFlip' : 'composePad'), {
editor: kind,
openers: tools.filter(function (c) { var k = c.getAttribute('data-compose-open'); return k === kind || kind === 'pad' && k === 'bloob'; }), apart: true,
onDone: function (payload, preview, hasAudio, lines) {
if (editing) editing.changed = true;
tiled = null;
wrap.classList.remove('is-under');
attachPayload(payload, over, lines);
},
onLost: function (words) {
if (sheet.isOpen()) tell(sayBox, words);
else if (window.SocialToast) window.SocialToast.rise(words, { plain: true, wait: 300 });
},
onAway: function () {
if (editing && editing.art && editing.over === over && !sending) { stopEditing(); return; }
if (tiled !== over) return;
tiled = null;
sheet.close();
},
onArt: function (payload, preview, title, made) {
if (editing && editing.art && editing.over === over) saveArt(payload, title, over);
else postArt(payload, title, over, made);
}
}) : null);
overs[kind] = over;
chip.addEventListener('click', function () {
if (!over || sending) return;
if (att) { tell(sayBox, say('one_drawing')); return; }
tell(sayBox, '');
into(over, back ? backKey(back) : 'post');
if (back && back.payload && kind === (back.kind || 'pad')) { over.art(null); over.underlay(theirs(), chip); return; }
over.art(artOffer());
over.open(chip, side);
});
});
function artOffer() {
if (back || quoted || editing) return null;
return { start: att || words.value.trim() ? 'post' : 'art', art: say('art_as'), post: say('art_add'), line: say('art_line'),
button: say('art_as'), busy: say('posting'), untitled: say('art_untitled') };
}
var artKey = '';
function postArt(payload, title, over, made) {
if (sending) return;
if (signedOut) {
if (!att) attachPayload(payload, over);
if (over && over.kept) over.kept();
if (over && over.close) over.close();
askSignIn(null);
return;
}
sending = true;
if (!artKey) artKey = newKey();
post(wrap.getAttribute('data-post-new'), { art: true, title: title, payload: payload, key: artKey }).then(function (j) {
if (j.ok && j.go) {
artKey = '';
if (has(j, payload)) over.forget(over.what, made);
if (att && att.over === over) att = null;
keepNow(true);
var then = doc.querySelector('[data-compose-then]');
window.location.assign((then && then.getAttribute('data-compose-then')) || j.go);
return;
}
sending = false;
over.refuse(why(j));
});
}
function has(j, payload) { return !payload || ((!payload.bloob || !!j.bloob) && (!payload.told || payload.told === payload.toldWas || !!j.told)); }
function post(url, body) {
return fetch(url, { method: 'POST', credentials: 'same-origin',
headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': token },
body: JSON.stringify(body) })
.then(function (r) {
return r.json().catch(function () { return {}; }).then(function (j) {
if (!j || typeof j !== 'object') j = {};
j.status = r.status;
return j;
});
}, function () { return { error: 'network' }; });
}
function why(j) {
if (j && j.error === 'drawback_unsupported' && j.on === 'yours' && say('drawback_' + j.why)) return say('drawback_' + j.why);
if (j && j.error && say(j.error)) return say(j.error);
if (j && j.status === 413) return say('too_big');
if (j && j.status === 429) return say('limited');
if (j && j.status === 403) return say('stale');
if (j && j.status === 401) return say('signed_out');
return say('failed');
}
postBtn.addEventListener('click', function () {
if (sending) return;
if (editing) { saveWords(); return; }
if (!can()) { tell(sayBox, say(back ? 'drawback_empty' : quoted ? 'quote_empty' : 'empty')); return; }
if (counted(words.value) > LIMIT) { tell(sayBox, say('words_long')); return; }
if (signedOut) { askSignIn(postBtn); return; }
sending = true;
postBtn.setAttribute('aria-busy', 'true');
tell(sayBox, say('posting'));
if (window.SocialViewport) window.SocialViewport.drop();
if (!postKey) { postKey = newKey(); keepNow(true); }
var body = { words: words.value, key: postKey };
if (att && att.kind === 'skribl') body.skribl = att.id;
else if (att) body.payload = att.payload;
if (quoted) body[quoted.kind === 's' ? 'quote_drawing' : quoted.kind === 'c' ? 'quote_comment' : 'quote'] = quoted.id;
if (back) { body.draw_back = back.id; if (back.side) body.draw_back_side = back.side; }
if (whoWrap && !whoWrap.hidden) body.drawback_by = who;
post(wrap.getAttribute('data-post-new'), body).then(function (j) {
var then = doc.querySelector('[data-compose-then]');
if (j.ok && j.go) {
if (has(j, body.payload)) {
forget();
if (att && att.over) att.over.forget(att.door, att.made);
postKey = '';
}
restoring = true;
try { words.value = ''; grow(); } finally { restoring = false; }
window.location.assign((then && then.getAttribute('data-compose-then')) || j.go);
return;
}
sending = false;
postBtn.removeAttribute('aria-busy');
tell(sayBox, why(j));
});
});
var swapping = null;
function show(next, now, focus) {
if (next === view && !swapping) return;
var from = next === 'pick' ? write : pick, to = next === 'pick' ? pick : write;
view = next;
if (swapping) { swapping.cancel(); swapping = null; }
function land(out) {
from.hidden = true;
if (out) out.cancel();
to.hidden = false;
if (next === 'pick' && window.SocialPill) window.SocialPill.place(pill, true);
if (now) return;
var f = focus || (next === 'pick' ? backBtn : yoursBtn);
if (f) f.focus({ preventScroll: true });
if (!to.animate) return;
swapping = to.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, easing: 'ease' });
swapping.onfinish = function () { swapping = null; };
}
if (now || !from.animate || from.hidden) { land(null); return; }
var out = swapping = from.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 140, easing: 'ease', fill: 'forwards' });
out.onfinish = function () {
swapping = null;
land(out);
};
}
var asked = {};
var next = null;
function tab() {
var b = pill.querySelector('button[aria-pressed="true"]');
return b ? b.getAttribute('data-pick') : 'drafts';
}
function ask(which, before) {
if (!before && asked[which]) return;
asked[which] = 'asking';
tell(pickSay, '');
if (before) moreBtn.disabled = true;
var url = wrap.getAttribute('data-yours') + '?tab=' + encodeURIComponent(which)
+ (before ? '&before=' + encodeURIComponent(before) : '');
fetch(url, { credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
.then(function (j) {
var list = lists[which];
if (before) {
var grid = list.querySelector('[data-compose-grid]');
var box = doc.createElement('div');
box.innerHTML = j.html || '';
Array.prototype.slice.call(box.children).forEach(function (t) { grid.appendChild(t); });
} else {
list.innerHTML = j.html || '';
if (list.animate && !list.hidden) list.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, easing: 'ease' });
}
asked[which] = 'shown';
if (which === 'drawings') next = j.next || null;
moreBtn.disabled = false;
moreBtn.hidden = !(tab() === 'drawings' && next);
}, function () {
if (!before) asked[which] = null;
moreBtn.disabled = false;
tell(pickSay, say('network'));
});
}
function choose(which) {
var b = pill.querySelector('button[data-pick="' + which + '"]');
if (!b) return;
if (window.SocialPill) window.SocialPill.choose(pill, b);
Object.keys(lists).forEach(function (k) { lists[k].hidden = k !== which; });
moreBtn.hidden = !(which === 'drawings' && next);
tell(pickSay, '');
ask(which);
}
if (yoursBtn) yoursBtn.addEventListener('click', function () {
if (sending) return;
if (att) { tell(sayBox, say('one_drawing')); return; }
tell(sayBox, '');
show('pick');
ask(tab());
});
backBtn.addEventListener('click', function () { show('write'); });
pill.addEventListener('click', function (e) {
var b = e.target.closest('button[data-pick]');
if (b) choose(b.getAttribute('data-pick'));
});
moreBtn.addEventListener('click', function () { if (next) ask('drawings', next); });
var fetching = false;
pick.addEventListener('click', function (e) {
var d = e.target.closest('[data-pick-draft]');
if (d) {
var over = overs[d.getAttribute('data-kind') === 'flip' ? 'flip' : 'pad'];
if (!over || att || sending) return;
tell(pickSay, '');
into(over, 'draft:' + d.getAttribute('data-pick-draft'));
over.openDraft(d.getAttribute('data-pick-draft'), d);
return;
}
var t = e.target.closest('[data-pick-drawing]');
if (!t || fetching || att || sending) return;
var id = t.getAttribute('data-pick-drawing');
fetching = true;
tell(pickSay, say('opening'));
fetch(wrap.getAttribute('data-skribl-api') + '/' + encodeURIComponent(id), { credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
.then(function (body) {
fetching = false;
tell(pickSay, '');
attachSkribl(id, (body && (body.skribl || body.payload)) || body);
show('write', false, removeBtn);
}, function () {
fetching = false;
tell(pickSay, say('open_failed'));
});
});
function setQuote(next, html) {
quoted = next;
quoteBox.innerHTML = next ? html : '';
quoteBox.hidden = !next;
if (next && window.SocialWhen) window.SocialWhen(quoteBox);
words.setAttribute('placeholder', say(next ? 'say_quote' : 'say'));
tell(sayBox, '');
ready();
keep();
}
var OVERTURE = 3000, READ_MS = 8000, CAPS = { keep: Infinity, trim: 250, tight: 50 };
var LET_DRY_MS = 1000;
function letDry(q) { return !!(q && q.start && q.pen === 'water' && q.wc && q.wc.do === 'done'); }
function joinedPages(orig, mine, pages) {
var mf = Array.isArray(mine.frames) ? mine.frames : [];
var has = function (m) { return !!(m && m.data); };
var frames = pages.map(function (of, i) {
var m = mf[i] || {}, op = of.strokes || [], mp = m.strokes || [];
var out = op.map(function (p) { return Object.assign({}, p); });
var t = (out.length ? out[out.length - 1].t || 0 : 0) + CAPS.tight;
mp.forEach(function (p, j) {
if (j) { var g = (p.t || 0) - (mp[j - 1].t || 0); if (g > 0) t += g; }
var c = Object.assign({}, p); c.t = Math.round(t); if (!j) c.start = true; out.push(c);
});
var f = { strokes: out, strokeGroups: (of.strokeGroups || []).concat(m.strokeGroups || []), background: of.background || null };
if (of.hold != null) f.hold = of.hold;
if (of.draw === true) f.draw = true;
if (!i) {
f.photo = has(of.photo) ? of.photo : has(orig.photo) ? orig.photo : null;
f.music = has(of.music) ? of.music : has(orig.music) ? orig.music : null;
}
return f;
});
var out = Object.assign({}, mine, { playbackMode: 'flip', fps: orig.fps, canvasSize: orig.canvasSize, frames: frames });
if (orig.subdiv != null) out.subdiv = orig.subdiv; else delete out.subdiv;
return out;
}
function joined(orig, mine) {
var pages = pagesOf(orig);
if (pages) return joinedPages(orig, mine, pages);
var of = (orig.frames && orig.frames[0]) || {}, mf = (mine.frames && mine.frames[0]) || {};
var op = of.strokes || [], mp = mf.strokes || [];
var cap = CAPS[orig.pauseMode] || CAPS.tight, at = 0, times = [];
op.forEach(function (p, i) {
if (i) { var g = (p.t || 0) - (op[i - 1].t || 0); if (g > 0) at += Math.min(g, letDry(op[i - 1]) ? Math.max(cap, LET_DRY_MS) : cap); }
times.push(at);
});
var k = at > 0 ? Math.min(1, (orig.reads >= 0 ? Math.min(READ_MS, Math.max(OVERTURE, orig.reads)) : OVERTURE) / at) : 1, out = [];
op.forEach(function (p, i) { var c = Object.assign({}, p); c.t = Math.round(times[i] * k); out.push(c); });
var t = (out.length ? out[out.length - 1].t : 0) + CAPS.tight;
mp.forEach(function (p, i) {
if (i) { var g = (p.t || 0) - (mp[i - 1].t || 0); if (g > 0) t += g; }
var c = Object.assign({}, p); c.t = Math.round(t); if (!i) c.start = true; out.push(c);
});
var has = function (m) { return !!(m && m.data); };
return Object.assign({}, mine, { canvasSize: orig.canvasSize,
frames: [Object.assign({}, mf, { strokes: out, strokeGroups: [], background: of.background || null,
photo: has(of.photo) ? of.photo : has(orig.photo) ? orig.photo : null,
music: has(of.music) ? of.music : has(orig.music) ? orig.music : null })] });
}
function backKey(b) { return 'back:' + b.id + (b.side === 'bloob' ? ':bloob' : ''); }
function drawingBack(next) {
back = next;
tools.forEach(function (chip) { chip.hidden = !!next && chip.getAttribute('data-compose-open') !== (next.kind || 'pad'); });
if (yoursBtn) yoursBtn.hidden = !!next;
var line = q('[data-compose-backline]');
if (line) {
line.textContent = '';
if (next && next.own) {
line.appendChild(doc.createTextNode(say('drawback_on') + ' '));
var bo = doc.createElement('b');
bo.textContent = say(next.payload && next.payload.reads >= 0 ? 'drawback_own_bloob' : 'drawback_own');
line.appendChild(bo);
} else if (next) {
line.appendChild(doc.createTextNode(say('drawback_on') + ' '));
var b = doc.createElement('b');
b.textContent = next.first + '\u2019s';
line.appendChild(b);
}
line.hidden = !next;
}
words.setAttribute('placeholder', say(next ? 'say_drawback' : quoted ? 'say_quote' : 'say'));
postBtn.textContent = say(next ? 'post_drawback' : 'post');
showsFit();
ready();
keep();
}
var asking = false;
function drawBack(o) {
if (sending || asking || !o || !o.id) return;
after = null;
var key = backKey({ id: o.id, side: o.side }), here = back && backKey(back) === key;
if (!here) clearOut();
if (view !== 'write') show('write', true);
if (!here) drawingBack({ id: o.id, side: o.side || '', first: o.first || '', own: !!o.own, payload: null });
sheet.open(o.from || null);
lift();
grow();
if (here && att) return;
asking = true;
tell(sayBox, say('opening'));
Promise.all([fetch(wrap.getAttribute('data-drawback-url').replace('__ID__', encodeURIComponent(o.id)) + (o.side ? '?side=' + o.side : ''), { credentials: 'same-origin' })
.then(function (r) {
return r.json().catch(function () { return {}; }).then(function (j) { j.status = r.status; return j; });
}, function () { return { error: 'network' }; }), here ? null : K.get(key)])
.then(function (got) {
var j = got[0];
asking = false;
if (!back || backKey(back) !== key) return;
if (!j || !j.payload) { putBack(got[1]); tell(sayBox, why(j)); return; }
tell(sayBox, '');
back.payload = j.payload;
back.side = j.side || back.side;
back.kind = pagesOf(j.payload) ? 'flip' : 'pad';
if (j.first) back.first = j.first;
if (j.own) back.own = true;
drawingBack(back);
if (backKey(back) === key) onto(got[1]); else K.get(backKey(back)).then(onto);
});
function onto(kept) {
if (!back || back.id !== o.id || !back.payload) return;
putBack(kept);
if (att) { playIt(); return; }
var over = overs[back.kind];
if (over) { into(over, backKey(back)); over.art(null); over.underlay(theirs(), o.from || null); }
}
}
function editor(o) {
if (sending || !o) return false;
var over = overs[o.kind === 'flip' ? 'flip' : 'pad'];
if (!over) return false;
if (first(function () { editor(o); })) return true;
if (quoted) setQuote(null);
if (view !== 'write') show('write', true);
tell(sayBox, '');
var own = !!att && !o.id && att.over === over;
tiled = att ? null : over;
wrap.classList.toggle('is-under', !!tiled);
sheet.open(o.from || null);
lift();
grow();
if (att && !own) { tell(sayBox, say('one_drawing')); return true; }
if (own) intoIts(o.from || null); else into(over, o.id ? 'draft:' + o.id : 'post');
over.art(artOffer());
if (o.id) over.openDraft(o.id, o.from || null);
else if (o.help) over.help(o.from || null);
else over.open(o.from || null);
return true;
}
function draft(o) { return !!(o && o.id) && editor(o); }
doc.addEventListener('click', function (e) {
var a = e.target.closest ? e.target.closest('a.gal-tile.is-draft[data-draft]') : null;
if (!a || a.closest('[data-studio-works]')) return;
if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
if (draft({ id: a.getAttribute('data-draft'), kind: a.getAttribute('data-kind'), from: a })) e.preventDefault();
});
openers.forEach(function (o) {
o.addEventListener('click', function (e) {
e.preventDefault();
if (!sending && !first(unquote)) unquote();
sheet.open(o);
lift();
grow();
});
});
function postOlder(o) {
if (sending || !o || !o.id) return;
if (first(function () { postOlder(o); })) return;
if (view !== 'write') show('write', true);
sheet.open(o.from || null);
lift();
grow();
if (att) {
if (!(att.kind === 'skribl' && att.id === o.id)) tell(sayBox, say('one_drawing'));
return;
}
if (fetching) return;
fetching = true;
tell(sayBox, say('opening'));
fetch(wrap.getAttribute('data-skribl-api') + '/' + encodeURIComponent(o.id), { credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
.then(function (body) {
fetching = false;
if (att || sending) return;
attachSkribl(o.id, (body && (body.skribl || body.payload)) || body);
}, function () {
fetching = false;
tell(sayBox, say('open_failed'));
});
}
var K = window.SocialKept, keepTimer = 0, restoring = false, postKey = '', missed = false;
function where() { return back ? backKey(back) : ''; }
function newKey() {
var a = new Uint8Array(16);
try { window.crypto.getRandomValues(a); } catch (e) { for (var i = 0; i < a.length; i++) a[i] = Math.floor(Math.random() * 256); }
return Array.prototype.map.call(a, function (x) { return ('0' + x.toString(16)).slice(-2); }).join('');
}
function snapshot() {
var a = null;
if (att && att.kind === 'payload') {
a = { kind: 'payload', payload: att.payload, editor: att.made || (pagesOf(att.payload) ? 'flip' : 'pad'), lines: att.lines || null,
door: att.door, at: att.at };
} else if (att) a = { kind: 'skribl', id: att.id, shows: att.shows };
var qd = quoted ? { kind: quoted.kind, id: quoted.id, html: quoteBox.innerHTML } : null;
if (!words.value.trim() && !a && !qd) return null;
return { v: 1, words: words.value, att: a, who: who, quoted: qd, key: postKey || '' };
}
function keepNow(evenSending) {
clearTimeout(keepTimer);
keepTimer = 0;
if (editing) { keepEdit(); return; }
if (bringing) missed = true;
if (restoring || asking || bringing || (sending && !evenSending)) return;
var s = snapshot();
if (!s) postKey = '';
if (s) K.put(where(), s); else K.drop(where());
}
function keep() {
if (restoring) return;
clearTimeout(keepTimer);
keepTimer = setTimeout(keepNow, 400);
}
function forget() {
clearTimeout(keepTimer);
keepTimer = 0;
K.drop(where());
}
window.addEventListener('pagehide', function () { if (keepTimer) keepNow(); });
doc.addEventListener('visibilitychange', function () { if (doc.visibilityState === 'hidden' && keepTimer) keepNow(); });
function putBack(s) {
if (!s || s.v !== 1 || att || quoted) return;
var typed = words.value.trim() ? words.value : '';
restoring = true;
try {
if (s.quoted) setQuote({ kind: s.quoted.kind, id: s.quoted.id }, s.quoted.html || '');
words.value = K.once(s.words, typed);
postKey = s.key || '';
grow();
if (s.att && s.att.kind === 'payload') {
var over = overs[s.att.editor] || overs.pad;
into(over, s.att.door || 'post');
if (!back) over.pad.setPayload(s.att.payload, s.att.editor, s.att.at || s.at);
attachPayload(s.att.payload, over, s.att.lines, s.att.at || s.at);
att.made = s.att.editor;
} else if (s.att && s.att.kind === 'skribl') attachSkribl(s.att.id, s.att.shows);
if (s.who && whoSw) {
who = s.who;
whoFold();
}
ready();
} finally { restoring = false; }
if (typed) keep();
}
function clearOut() {
if (keepTimer) keepNow();
restoring = true;
try {
if (back) drawingBack(null);
if (quoted) setQuote(null);
if (att) unattach();
words.value = '';
postKey = '';
grow();
} finally { restoring = false; }
}
var bringing = false, after = null;
function bring() {
bringing = true;
K.get('', '', function (s) { if (!back && !editing) putBack(s); }).then(brought);
}
function brought(s) {
var go = after;
bringing = false;
after = null;
if (!back) putBack(s);
if (missed) { missed = false; keep(); }
if (go) go();
}
function first(go) {
if (!back && !bringing) return false;
after = go;
if (back) clearOut();
if (!bringing) bring();
return true;
}
function unquote() { if (quoted) setQuote(null); }
var signedOut = wrap.hasAttribute('data-out');
var outWrap = doc.getElementById('composeOutSheet');
var outSheet = outWrap && window.SocialSheet ? window.SocialSheet(outWrap, {
doorCloses: false, first: function () { return outWrap.querySelector('[data-compose-signin]'); }
}) : null;
function askSignIn(from) {
keepNow(true);
if (!outSheet) return;
var title = outWrap.querySelector('#composeOutTitle');
if (title) title.textContent = outWrap.getAttribute(att ? wordsFront(att.payload) ? 'data-title-bloob' : 'data-title-drawing' : 'data-title-words') || title.textContent;
outSheet.open(from || postBtn);
}
var kept = !signedOut && /(?:^|[?&])make=kept(?:&|$)/.test(window.location.search);
if (kept) {
try {
var u = new URL(window.location.href);
u.searchParams.delete('make');
window.history.replaceState(window.history.state, '', u.pathname + u.search + u.hash);
} catch (e) {   }
}
function adopt(then) {
bringing = true;
K.get('').then(function (mine) {
if (mine) { brought(mine); then(); return; }
K.get('', '~out').then(function (o) {
brought(o);
if (o) {
K.drop('', '~out');
if (att && att.over) att.over.pad.forget('~out/' + att.door);
keepNow();
}
then();
});
});
}
if (kept) adopt(function () { sheet.open(null); lift(); grow(); });
else bring();
var padAsked = false, GOING = 'blooby.pad.going';
function going(on) { try { if (on) window.sessionStorage.setItem(GOING, '1'); else window.sessionStorage.removeItem(GOING); } catch (e) {   } }
function bringPad() {
var pad = doc.getElementById('composePad'), nav = window.navigator, app = doc.documentElement.classList.contains('is-app') && !!nav.serviceWorker;
function at(k) { return pad.getAttribute('data-' + k); }
if (padAsked || signedOut || !window.Worker || !window.fetch || (nav.connection && nav.connection.saveData)) return;
padAsked = true;
if (app) nav.serviceWorker.register(at('sw'), { scope: at('scope') }).catch(function () {   });
fetch(at('files'), { priority: 'low' }).then(function (r) { return r.ok ? r.text() : ''; }).then(function (list) {
if (!/^\/\S+\?v=/.test(list) || window.localStorage.getItem('blooby.pad') === list) { going(false); return; }
var w = new Worker(at('bring')), over = new MutationObserver(function () {
if (doc.body.classList.contains('facepad-open')) w.postMessage('stop');
});
going(app);
over.observe(doc.body, { attributes: true, attributeFilter: ['class'] });
w.onmessage = function (e) {
if (e.data === 'whole') { window.localStorage.setItem('blooby.pad', list); going(false); }
over.disconnect();
w.terminate();
};
w.postMessage({ list: list, app: app });
}).catch(function () {   });
}
openers.forEach(function (o) { o.addEventListener('pointerdown', bringPad); });
var onTheWay = false;
try { onTheWay = window.sessionStorage.getItem(GOING) === '1'; } catch (e) {   }
if (onTheWay || doc.documentElement.classList.contains('is-splashing')) {
if (doc.readyState === 'complete') bringPad(); else window.addEventListener('load', bringPad);
}
if (/(?:^|[?&])make=open(?:&|$)/.test(window.location.search)) {
try {
var o = new URL(window.location.href);
o.searchParams.delete('make');
window.history.replaceState(window.history.state, '', o.pathname + o.search + o.hash);
} catch (e) {   }
sheet.open(null);
lift();
grow();
}
(function handed() {
var q = new URLSearchParams(window.location.search);
if (q.get('make') !== 'handed') return;
q.delete('make');
var rest = q.toString();
try { window.history.replaceState(window.history.state, '', window.location.pathname + (rest ? '?' + rest : '') + window.location.hash); } catch (e) {   }
if (!window.SkriblHandoff) return;
window.SkriblHandoff.take().then(function put(got) {
if (!got || !got.payload || sending || first(function () { put(got); })) return;
var kind = got.payload.playbackMode === 'flip' ? 'flip' : 'pad';
var over = overs[kind];
if (!over) return;
unquote();
into(over, 'handed');
over.pad.setPayload(got.payload, kind, Date.now());
sheet.open(null);
lift();
grow();
attachPayload(got.payload, over);
}, function () {   });
})();
var editing = null, editTitle = q('[data-compose-editing]'), wrapBtn = q('[data-compose-wrap]');
function editOver(kind) { return overs[kind === 'flip' ? 'flip' : 'pad'] || null; }
function lineFor(n) { return say(n > 1 ? 'edit_line_backs' : n === 1 ? 'edit_line_back' : 'edit_line'); }
function fetchDrawing(id) {
return fetch(wrap.getAttribute('data-skribl-api') + '/' + encodeURIComponent(id) + '?for=edit', { credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
.then(function (body) { return (body && (body.skribl || body.payload)) || body; });
}
function editing_(on) {
wrap.classList.toggle('is-editing', on);
editTitle.hidden = !on;
postBtn.textContent = say(on ? 'save' : (back ? 'post_drawback' : 'post'));
removeBtn.hidden = on;
tools.forEach(function (c) { c.hidden = on; });
if (yoursBtn) yoursBtn.hidden = on;
if (whoWrap && on) whoWrap.hidden = true;
if (shows && on) shows.hidden = true;
}
function stash() {
var held = snapshot();
clearOut();
return held;
}
function keepEdit() {
if (editing.art) return;
if (words.value === (editing.info.words || '')) K.drop('edit:' + editing.info.save);
else K.put('edit:' + editing.info.save, { words: words.value });
}
function stopEditing() {
var was = editing;
if (!was) return;
editing = null;
if (was.over) {
was.over.art(null);
was.over.forget(was.door);
was.over.pad.clear();
}
if (was.art) return;
clearTimeout(keepTimer);
keepTimer = 0;
K.drop('edit:' + was.info.save);
restoring = true;
try {
if (att) {
if (player && player.pause) player.pause();
att = null;
player = null;
if (window.SocialGround) window.SocialGround(draftWrap, null);
shown(false);
}
words.value = '';
editing_(false);
tell(sayBox, '');
} finally { restoring = false; }
if (was.held) putBack(was.held);
grow();
ready();
}
function edit(info, from) {
if (sending || editing || !info || !info.save) return;
function go() { edit(info, from); }
if (info.art) { if (bringing) after = go; else editArt(info, from); return; }
if (first(go)) return;
var held = stash();
editing = { info: info, held: held, changed: false, art: false, over: null };
if (view !== 'write') show('write', true);
editing_(true);
words.value = info.words || '';
grow();
ready();
sheet.open(from || null);
lift();
var was = editing;
K.get('edit:' + info.save).then(function (s) {
if (editing !== was || !s || words.value !== (info.words || '')) return;
words.value = s.words || '';
grow();
ready();
});
if (!info.skribl) return;
editBtn.hidden = true;
wrapBtn.hidden = true;
tell(sayBox, say('opening'));
fetchDrawing(info.skribl).then(function (payload) {
if (editing !== was) return;
tell(sayBox, '');
if (info.drawback) {
restoring = true;
try { attachSkribl(info.skribl, payload); } finally { restoring = false; }
return;
}
var over = editOver(info.editor);
if (!over) return;
editing.over = over;
editing.door = 'edit:' + info.skribl;
into(over, editing.door);
over.pad.setPayload(payload, info.editor === 'flip' ? 'flip' : 'pad');
restoring = true;
try { attachPayload(payload, over, null, 0); } finally { restoring = false; }
removeBtn.hidden = true;
}, function () { if (editing === was) tell(sayBox, say('open_failed')); });
}
wrapBtn.addEventListener('click', function () {
if (!editing || !att || !att.over || sending) return;
att.over.art(null);
intoIts(wrapBtn);
att.over.sheet(wrapBtn, 'wrap');
});
function saveWords() {
var info = editing.info;
if (counted(words.value) > LIMIT) { tell(sayBox, say('words_long')); return; }
sending = true;
postBtn.setAttribute('aria-busy', 'true');
tell(sayBox, say('saving'));
if (window.SocialViewport) window.SocialViewport.drop();
var body = { words: words.value };
if (editing.changed && att && att.kind === 'payload') body.payload = att.payload;
post(info.save, body).then(function (j) {
if (j.ok && j.go) {
K.drop('edit:' + info.save);
if (editing.over && has(j, body.payload)) editing.over.forget(editing.door);
window.location.assign(j.go);
return;
}
sending = false;
postBtn.removeAttribute('aria-busy');
tell(sayBox, why(j));
});
}
function editArt(info, from) {
var over = editOver(info.editor);
if (!over || !info.skribl) return;
editing = { info: info, held: null, changed: false, art: true, over: over, door: 'edit:' + info.skribl };
fetchDrawing(info.skribl).then(function (payload) {
if (!editing || editing.over !== over) return;
into(over, editing.door);
over.pad.setPayload(payload, info.editor === 'flip' ? 'flip' : 'pad');
over.art({ start: 'art', only: true, top: say('save'), head: say('edit_head'), line: lineFor(info.answered || 0),
button: say('edit_save'), busy: say('saving'), untitled: say('art_untitled'), title: info.title || '' });
over.open(from || null);
}, function () { editing = null; });
}
function saveArt(payload, title, over) {
if (sending) return;
sending = true;
post(editing.info.save, { payload: payload, title: title }).then(function (j) {
if (j.ok && j.go) { if (has(j, payload)) over.forget(editing.door); window.location.assign(j.go); return; }
sending = false;
over.refuse(why(j));
});
}
function pictureData(url) {
if (!url) return Promise.resolve(null);
return fetch(url, { credentials: 'same-origin' }).then(function (r) {
var type = (r.headers.get('content-type') || '').split(';')[0];
return r.ok && !r.redirected && /^image\/(png|jpeg|webp)$/.test(type) ? r.blob() : null;
}).then(function (blob) {
if (!blob) return null;
return new Promise(function (done) {
var fr = new FileReader();
fr.onload = function () { done(typeof fr.result === 'string' ? fr.result : null); };
fr.onerror = function () { done(null); };
fr.readAsDataURL(blob);
});
}, function () { return null; });
}
function again(o) {
if (sending || editing || !o || !o.url) return;
if (first(function () { again(o); })) return;
if (quoted) setQuote(null);
if (view !== 'write') show('write', true);
sheet.open(o.from || null);
lift();
grow();
if (att) { tell(sayBox, say('one_drawing')); return; }
if (fetching) return;
fetching = true;
tell(sayBox, say('opening'));
fetch(o.url, { credentials: 'same-origin', headers: { 'Accept': 'application/json' } })
.then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
.then(function (j) {
fetching = false;
if (att || sending || !j || !j.payload) { if (!att) tell(sayBox, say('open_failed')); return; }
var kind = j.editor === 'flip' ? 'flip' : 'pad', over = editOver(kind);
if (!over) return;
return Promise.all([pictureData(j.card), pictureData(j.small), j.large ? pictureData(j.large) : null]).then(function (pics) {
if (att || sending) return;
if (pics[0]) j.payload.thumbnail = pics[0];
if (pics[1]) j.payload.thumbnailSmall = pics[1];
if (pics[0] && pics[2]) j.payload.thumbnailLarge = pics[2];
tell(sayBox, '');
into(over, 'again:' + o.url);
over.pad.setPayload(j.payload, kind, Date.now());
attachPayload(j.payload, over);
});
}, function () {
fetching = false;
tell(sayBox, say('open_failed'));
});
}
window.SocialComposer = {
edit: edit,
again: again,
open: function (from) { sheet.open(from || null); lift(); grow(); },
draft: draft,
editor: editor,
drawBack: drawBack,
drawingBack: function () { return back ? { id: back.id, first: back.first, own: !!back.own, ready: !!back.payload } : null; },
quote: function (o) {
if (sending || !o || !o.id) return;
if (first(function () { window.SocialComposer.quote(o); })) return;
if (view !== 'write') show('write', true);
setQuote({ kind: o.kind === 's' || o.kind === 'c' ? o.kind : 'p', id: o.id }, o.html || '');
sheet.open(o.from || null);
lift();
grow();
},
post: postOlder,
isOpen: sheet.isOpen,
attached: function () { return att ? { kind: att.kind, id: att.id || null } : null; },
who: function () { return whoWrap && !whoWrap.hidden ? who : null; },
drawable: drawableHere,
quoted: function () { return quoted ? { kind: quoted.kind, id: quoted.id } : null; }
};
})();
