
(function () {
'use strict';
var doc = document;
var meta = doc.querySelector('meta[name="social-csrf"]');
var token = meta ? meta.getAttribute('content') : '';
var words = {};
['[data-word]', '[data-profile-words] [data-word]'].forEach(function (sel) {
Array.prototype.forEach.call(doc.querySelectorAll(sel), function (w) {
words[w.getAttribute('data-word')] = w.textContent;
});
});
function say(key, vars) {
var s = words[key] || words.failed || '';
Object.keys(vars || {}).forEach(function (k) { s = s.split('{' + k + '}').join(vars[k]); });
return s;
}
var box = doc.querySelector('[data-say]');
function show(text) {
if (!box) return;
box.textContent = text || '';
box.hidden = !text;
}
var page = doc.querySelector('[data-profile]');
var shareBtn = doc.querySelector('[data-share]');
if (page && shareBtn) {
shareBtn.addEventListener('click', function () {
var url = page.getAttribute('data-share-url');
var title = page.getAttribute('data-share-title');
if (navigator.share) {
navigator.share({ title: title, url: url }).catch(function () {   });
return;
}
function byHand() { show(say('copy_by_hand', { url: url })); }
if (navigator.clipboard && navigator.clipboard.writeText) {
navigator.clipboard.writeText(url).then(function () { show(say('copied')); }, byHand);
} else {
byHand();
}
});
}
var bio = doc.getElementById('editBio');
var count = doc.querySelector('[data-bio-count]');
if (bio && count) {
var limit = +bio.getAttribute('maxlength') || 160;
var counted = function () { count.textContent = Math.max(0, limit - bio.value.length) + ' left.'; };
bio.addEventListener('input', counted);
counted();
}
var form = doc.querySelector('form[data-edit-profile]');
if (form && window.SocialKept) keepProfile(form, window.SocialKept, counted);
function keepProfile(form, K, after) {
var names = ['name', 'bio', 'link'].filter(function (n) { return form.elements[n]; }), timer = 0;
function typed() { return names.map(function (n) { return form.elements[n].value; }).join('\u0000'); }
var was = typed();
function now() {
clearTimeout(timer);
timer = 0;
if (typed() === was) { K.drop('profile'); return; }
var v = {};
names.forEach(function (n) { v[n] = form.elements[n].value; });
K.put('profile', { over: was, typed: v });
}
K.get('profile').then(function (s) {
if (!s || s.over !== was || typed() !== was) return;
names.forEach(function (n) { if (typeof s.typed[n] === 'string') form.elements[n].value = s.typed[n]; });
if (after) after();
});
form.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(now, 400); });
window.addEventListener('pagehide', function () { if (timer) now(); });
doc.addEventListener('visibilitychange', function () { if (doc.visibilityState === 'hidden' && timer) now(); });
form.addEventListener('click', function (e) {
if (e.target.closest && e.target.closest('a.btn')) { clearTimeout(timer); timer = 0; K.drop('profile'); }
});
}
var padApi = drawYourFace();
yourFace(padApi);
function drawYourFace() {
var wrap = doc.getElementById('facePad');
if (!wrap || !window.SocialPadOverlay) return null;
var openers = doc.querySelectorAll('[data-face-open]');
var saving = false;
var drawn = null;
var guided = null;
var being = 'face';
function into(what) { being = what; over.keep(what); }
var over = window.SocialPadOverlay(wrap, { openers: openers,
onDone: function (payload) { if (drawn) drawn(payload); else keep(payload); } });
if (!over) return null;
Array.prototype.forEach.call(openers, function (b) {
b.addEventListener('click', function (e) {
e.preventDefault();
if (saving) return;
show('');
guided = null;
into('face');
over.open(b.closest('#faceSheet') || b.tagName !== 'BUTTON' ? doc.querySelector('button[data-face-sheet]') : b);
});
});
function why(j) {
if (!j) return say('failed');
if (j.error === 'rejected' && j.message) return j.message;
if (j.status === 413) return say('too_big');
if (j.status === 429) return say('limited');
if (j.status === 403) return say('stale');
if (j.status === 401) return say('signed_out');
if (j.error === 'network') return say('network');
return say('failed');
}
function busy(on) {
saving = on;
Array.prototype.forEach.call(doc.querySelectorAll('button[data-face-open], button[data-face-trace], button[data-face-edit], button[data-face-sheet], button[data-face-use]'), function (b) {
b.disabled = on; b.setAttribute('aria-busy', on ? 'true' : 'false');
});
}
function keep(payload, tell, other) {
var said = tell || show;
busy(true);
said(say('saving'));
fetch(wrap.getAttribute('data-save'), {
method: 'POST', credentials: 'same-origin',
headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': token },
body: JSON.stringify({ payload: payload })
}).then(function (r) {
return r.json().catch(function () { return {}; }).then(function (j) {
if (!j || typeof j !== 'object') j = {};
j.status = r.status;
return j;
});
}, function () { return { error: 'network' }; }).then(function (j) {
if (j.ok && j.go) { if (!other) over.forget(being); window.location.assign(wrap.getAttribute('data-then') || j.go); return; }
busy(false);
said(why(j));
});
}
function trace(file) {
if (saving || !file) return;
show('');
guided = file;
into('face');
over.guide(file, doc.querySelector('button[data-face-sheet]'));
}
function edit(payload) {
if (saving || !payload) return;
show('');
guided = null;
into('face-edit:' + ((doc.getElementById('faceSheet') || wrap).getAttribute('data-face') || ''));
over.pad.setPayload(payload);
over.open(doc.querySelector('button[data-face-sheet]'));
}
function reopen() {
var back = doc.querySelector('button[data-face-sheet]');
if (guided) over.guide(guided, back); else over.open(back);
}
return { keep: keep, busy: busy, trace: trace, edit: edit, reopen: reopen,
whenDrawn: function (fn) { drawn = fn; }, isSaving: function () { return saving; } };
}
function yourFace(padApi) {
var wrap = doc.getElementById('faceSheet');
if (!wrap || !window.SocialSheet) return;
var F = window.SkriblFaceFrame;
var sheet = wrap.querySelector('.make-sheet');
var openers = doc.querySelectorAll('[data-face-sheet]');
var steps = Array.prototype.slice.call(wrap.querySelectorAll('.face-step'));
var grid = wrap.querySelector('[data-face-grid]');
var none = wrap.querySelector('[data-face-none]');
var more = wrap.querySelector('[data-face-more]');
var input = wrap.querySelector('[data-face-input]');
var stage = wrap.querySelector('[data-face-stage]');
var art = wrap.querySelector('[data-face-art]');
var artBox = art ? art.querySelector('.skribl-inline') : null;
var slider = wrap.querySelector('[data-face-size]');
var maker = doc.querySelector('[data-skribl-face-maker] .skribl-inline');
var listUrl = wrap.getAttribute('data-list') || '';
var api = (wrap.getAttribute('data-skribl') || '').replace(/\/+$/, '');
var posterTpl = wrap.getAttribute('data-poster') || '';
var me = wrap.getAttribute('data-me') || '';
var current = wrap.getAttribute('data-face') || '';
var reduced = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
var SIDE = 707;
var RING = 0.88;
var cursor = null, listed = false, loading = false;
var drawing = null, sq = null, W = 0, H = 0, startSide = 0;
var source = null;
var ctl = window.SocialSheet(wrap, {
openers: openers,
doorCloses: false,
ownTouch: '.face-scroll, .face-stage, .face-size',
first: function () { return firstIn(currentStep()); },
onOpen: function () { drawLead(); if (pillThere) pillThere(); },
onSettled: function () { go('doors', true); }
});
var pillThere = null;
var leadMe = wrap.querySelector('[data-face-lead]');
var leadOnce = wrap.querySelector('template[data-face-once]');
function drawLead() {
if (!leadMe || !leadOnce || !window.SkriblFace) return;
if (currentStep() !== stepEl('doors')) return;
if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
leadMe.textContent = '';
leadMe.appendChild(leadOnce.content.cloneNode(true));
window.SkriblFace.mount(leadMe);
}
(function pace() {
var row = wrap.querySelector('[data-face-pace]'), SW = window.SocialSwitch;
if (!row || !SW) return;
var sw = row.querySelector('[data-pace-switch]'), says = row.querySelector('[data-pace-say]');
var pressed = sw.querySelector('button[aria-pressed="true"]'), on = pressed ? pressed.getAttribute('data-choice') : '';
var kept = on, last = 0;
function to(want) {
on = want;
SW.press(sw, want, false);
SW.says(says, want);
var once = leadOnce && leadOnce.content.querySelector('[data-skribl-face]');
if (once) once.setAttribute('data-skribl-secs', want);
var face = leadMe && leadMe.querySelector('[data-skribl-face]');
if (!(window.SkriblFace && window.SkriblFace.again && face && window.SkriblFace.again(face, want))) drawLead();
}
SW.watch(sw);
pillThere = function () { SW.press(sw, on, true); };
sw.addEventListener('click', function (e) {
var b = e.target.closest ? e.target.closest('button[data-choice]') : null;
if (!b) return;
var want = b.getAttribute('data-choice'), mine = ++last;
sayIn('doors', '');
to(want);
if (want === kept) return;
fetch(row.getAttribute('data-face-pace'), {
method: 'POST', credentials: 'same-origin',
headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': token },
body: JSON.stringify({ secs: +want })
}).then(function (r) { return r.ok ? '' : 'pace_failed'; }, function () { return 'network'; }).then(function (bad) {
if (!bad) { kept = want; return; }
if (mine !== last) return;
to(kept);
sayIn('doors', say(bad));
});
});
})();
function stepEl(name) { return wrap.querySelector('.face-step[data-step="' + name + '"]'); }
function currentStep() { return steps.filter(function (s) { return !s.hidden; })[0] || steps[0]; }
function firstIn(step) {
return step ? step.querySelector('.face-tile, .make-door, [data-face-stage], button:not([disabled])') : null;
}
function sayIn(name, text) {
if (name === 'doors' && !ctl.isOpen()) { show(text || ''); return; }
var step = stepEl(name), box = step && step.querySelector('[data-face-say]');
if (!box || (box.textContent === (text || '') && box.hidden === !text)) return;
regrow(function () {
box.textContent = text || '';
box.hidden = !text;
});
}
var glideOff = null;
function glideHeight(h0, h1) {
if (glideOff) glideOff();
sheet.style.height = h0 + 'px';
void sheet.offsetHeight;
sheet.classList.add('is-resizing');
sheet.style.height = h1 + 'px';
var timer = 0;
function off() { sheet.removeEventListener('transitionend', done); clearTimeout(timer); glideOff = null; }
function done(e) {
if (e && (e.target !== sheet || e.propertyName !== 'height')) return;
off();
sheet.classList.remove('is-resizing');
sheet.style.height = '';
}
glideOff = off;
timer = setTimeout(done, 420);
sheet.addEventListener('transitionend', done);
}
function regrow(change) {
var live = ctl.isOpen() && !wrap.hidden && !(reduced && reduced.matches);
var h0 = live ? sheet.getBoundingClientRect().height : 0;
change();
if (!live) return;
var held = sheet.style.height;
sheet.style.height = '';
var h1 = sheet.offsetHeight;
sheet.style.height = held;
if (Math.abs(h1 - h0) > 1) glideHeight(h0, h1);
}
function go(name, quiet) {
var next = stepEl(name), cur = currentStep();
if (!next) return;
if (next !== cur) {
var swap = function () {
steps.forEach(function (s) { s.hidden = s !== next; s.classList.remove('is-in'); });
['pick', 'place'].forEach(function (n) {
var box = stepEl(n) && stepEl(n).querySelector('[data-face-say]');
if (box) { box.textContent = ''; box.hidden = true; }
});
};
if (!quiet && ctl.isOpen()) { regrow(swap); next.classList.add('is-in'); } else swap();
}
if (!quiet && ctl.isOpen()) {
var first = firstIn(next);
if (first) first.focus({ preventScroll: true });
}
if (name === 'place') fit();
}
function openPicker() {
if (listed || !listUrl) { go('pick'); return; }
var went = false;
var timer = setTimeout(function () { if (!went) { went = true; go('pick'); } }, 350);
list(false, function () { clearTimeout(timer); if (!went) { went = true; go('pick'); } });
}
Array.prototype.forEach.call(openers, function (b) {
b.addEventListener('click', function (e) {
e.preventDefault();
if (padApi && padApi.isSaving()) return;
go('doors', true);
ctl.open(b.tagName === 'BUTTON' ? b : doc.querySelector('button[data-face-sheet]'));
});
});
wrap.addEventListener('click', function (e) {
var to = e.target.closest('[data-face-go]');
if (!to) return;
var name = to.getAttribute('data-face-go');
if (name === 'pick' && source === 'pad' && padApi) { ctl.close(true); padApi.reopen(); return; }
if (name === 'pick') openPicker(); else go(name);
});
doc.addEventListener('click', function (e) {
var to = e.target.closest ? e.target.closest('[data-face-go="pick"]') : null;
if (!to || wrap.contains(to)) return;
e.preventDefault();
if (padApi && padApi.isSaving()) return;
go('pick', true);
ctl.open(to);
if (!listed) list(false, function () {});
});
if (padApi && padApi.whenDrawn) padApi.whenDrawn(function (payload) {
if (!F || !F.inspect) { padApi.keep(payload); return; }
F.inspect(payload).then(function (why) {
if (why) { padApi.keep(payload); return; }
source = 'pad';
place(payload, 'fit');
ctl.open(doc.querySelector('button[data-face-sheet]') || doc.querySelector('button[data-face-open]'));
fit();
});
});
var editDoor = wrap.querySelector('[data-face-edit]');
if (editDoor && padApi && current && api) {
editDoor.addEventListener('click', function () {
if (padApi.isSaving()) return;
sayIn('doors', say('opening'));
fetch(api + '/' + encodeURIComponent(current), { credentials: 'same-origin' })
.then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
.then(function (body) {
sayIn('doors', '');
ctl.close(true);
padApi.edit((body && (body.skribl || body.payload)) || body);
})
.catch(function () { sayIn('doors', say('open_failed')); });
});
}
wrap.addEventListener('click', function (e) {
if (e.target.closest('[data-face-open]')) ctl.close(true);
}, true);
var photo = wrap.querySelector('[data-face-photo]');
var traceDoors = doc.querySelectorAll('[data-face-trace]');
if (traceDoors.length && photo && padApi) {
Array.prototype.forEach.call(traceDoors, function (traceDoor) {
traceDoor.addEventListener('click', function () {
if (padApi.isSaving()) return;
sayIn('doors', '');
photo.value = '';
photo.click();
});
});
photo.addEventListener('change', function () {
var f = photo.files && photo.files[0];
photo.value = '';
if (!f) return;
if (!/^image\/(jpeg|png|gif|webp)$/.test(f.type || '')) { sayIn('doors', say('not_photo')); return; }
ctl.close(true);
padApi.trace(f);
});
}
function tileFrame(w, h) {
var SC = window.SkriblShareCard;
if (!SC || !SC.drawingRect || !(w > 0 && h > 0)) return null;
var r = SC.drawingRect(w, h), x = r.x + 3, y = r.y + 3, rw = r.w - 6, rh = r.h - 6;
if (!(rw > 0 && rh > 0)) return null;
var A = 4 / 3, a = rw / rh, box;
if (a >= A) box = { w: 100, h: 100 * A / a, l: 0 };
else box = { w: 100 * a / A, h: 100, l: 0 };
box.l = (100 - box.w) / 2;
box.t = (100 - box.h) / 2;
return { box: box, img: { w: 1200 / rw * 100, l: -x / rw * 100, t: -y / rh * 100 } };
}
function pct(n) { return n.toFixed(4) + '%'; }
function tile(it) {
var b = doc.createElement('button');
b.type = 'button';
b.className = 'face-tile';
var pic = doc.createElement('span');
pic.className = 'face-pic';
var fr = tileFrame(+it.canvas_w, +it.canvas_h);
if (fr && posterTpl && /^[A-Za-z0-9_-]{1,64}$/.test(it.id || '')) {
var inner = doc.createElement('span');
inner.className = 'face-pic-in';
inner.style.left = pct(fr.box.l); inner.style.top = pct(fr.box.t);
inner.style.width = pct(fr.box.w); inner.style.height = pct(fr.box.h);
var img = doc.createElement('img');
img.alt = '';
img.loading = 'lazy';
img.decoding = 'async';
img.src = posterTpl.replace('__ID__', encodeURIComponent(it.id));
img.style.width = pct(fr.img.w); img.style.left = pct(fr.img.l); img.style.top = pct(fr.img.t);
inner.appendChild(img);
pic.appendChild(inner);
}
var name = doc.createElement('b');
name.textContent = it.title || (it.kind === 'flip' ? 'Untitled flip' : 'Untitled drawing');
b.appendChild(pic);
b.appendChild(name);
b.addEventListener('click', function () { pickPosted(it.id); });
return b;
}
function list(append, done) {
if (loading || !listUrl || !me) { if (done) done(); return; }
loading = true;
fetch(listUrl + '?limit=24&user_id=' + encodeURIComponent(me) + (append && cursor ? '&cursor=' + encodeURIComponent(cursor) : ''),
{ credentials: 'same-origin' })
.then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
.then(function (body) {
loading = false;
listed = true;
regrow(function () {
if (!append) grid.textContent = '';
((body && body.items) || []).forEach(function (it) {
if (!it || (it.kind && it.kind !== 'pad') || it.id === current) return;
grid.appendChild(tile(it));
});
cursor = (body && body.next_cursor) || null;
more.hidden = !cursor;
none.hidden = grid.children.length > 0 || !!cursor;
});
if (done) done();
}, function () {
loading = false;
if (done) done();
sayIn('pick', say('list_failed'));
});
}
more.addEventListener('click', function () { list(true); });
var asked = 0;
function ready(p, where) {
if (!F) { sayIn(where, say('unreadable')); return; }
var mine = ++asked;
F.inspect(p).then(function (why) {
if (mine !== asked) return;
if (why) { sayIn(where, say(why)); return; }
sayIn(where, '');
source = 'pick';
place(p);
});
}
function pickPosted(id) {
if (!api) return;
sayIn('pick', say('opening'));
fetch(api + '/' + encodeURIComponent(id), { credentials: 'same-origin' })
.then(function (r) {
if (r.status === 404) throw new Error('gone');
if (!r.ok) throw new Error('HTTP ' + r.status);
return r.json();
})
.then(function (body) { ready((body && (body.skribl || body.payload)) || body, 'pick'); })
.catch(function (e) { sayIn('pick', say(e && e.message === 'gone' ? 'gone' : 'open_failed')); });
}
wrap.querySelector('[data-face-file]').addEventListener('click', function () { input.click(); });
input.addEventListener('change', function () {
var file = input.files && input.files[0];
input.value = '';
if (!file) return;
var reader = new FileReader();
reader.onload = function () {
var p;
try { p = JSON.parse(reader.result); } catch (e) { sayIn('pick', say('unreadable')); return; }
ready(p, 'pick');
};
reader.onerror = function () { sayIn('pick', say('unreadable')); };
reader.readAsText(file);
});
function place(p, how) {
drawing = p;
W = +p.canvasSize.cssWidth;
H = +p.canvasSize.cssHeight;
sq = (how === 'fit' && F.fit && F.fit(p)) || F.start(W, H);
startSide = sq.side;
go('place');
if (artBox && window.SkriblInline) {
var player = window.SkriblInline.attach(artBox, p, { ambient: true });
var waited = 0;
(function whole() {
if (!player) return;
var s = player.state();
if (!s.loaded) { if (++waited < 240) window.requestAnimationFrame(whole); return; }
player.seek(s.totalMs);
})();
}
fit();
}
function fit() {
if (!sq || !stage || !art) return;
var S = stage.clientWidth;
if (!S) return;
var D = S * RING, m = (S - D) / 2, k = D / sq.side;
art.style.left = (m - sq.x * k) + 'px';
art.style.top = (m - sq.y * k) + 'px';
art.style.width = (W * k) + 'px';
art.style.height = (H * k) + 'px';
if (slider) {
var r = F.range(W, H), lo = Math.log(r.max), hi = Math.log(r.min);
slider.value = String(Math.round(1000 * (Math.log(sq.side) - lo) / (hi - lo)));
slider.setAttribute('aria-valuetext', Math.round(100 * startSide / sq.side) + '%');
}
}
function moveBy(dx, dy) {
var k = (stage.clientWidth * RING) / sq.side;
sq = F.clamp({ x: sq.x - dx / k, y: sq.y - dy / k, side: sq.side }, W, H);
fit();
}
function sizeTo(side) {
var cx = sq.x + sq.side / 2, cy = sq.y + sq.side / 2;
sq = F.clamp({ x: cx - side / 2, y: cy - side / 2, side: side }, W, H);
fit();
}
if (slider) slider.addEventListener('input', function () {
if (!sq) return;
var r = F.range(W, H), lo = Math.log(r.max), hi = Math.log(r.min);
sizeTo(Math.exp(lo + (hi - lo) * (+slider.value / 1000)));
});
var held = {};
function heldIds() { return Object.keys(held); }
stage.addEventListener('pointerdown', function (e) {
if (!sq) return;
e.preventDefault();
try { stage.setPointerCapture(e.pointerId); } catch (err) {   }
held[e.pointerId] = { x: e.clientX, y: e.clientY };
stage.classList.add('is-moving');
});
stage.addEventListener('pointermove', function (e) {
var p = held[e.pointerId];
if (!p || !sq) return;
var ids = heldIds();
if (ids.length >= 2) {
var other = held[ids[0] === String(e.pointerId) ? ids[1] : ids[0]];
var d0 = Math.hypot(p.x - other.x, p.y - other.y), d1 = Math.hypot(e.clientX - other.x, e.clientY - other.y);
if (d0 > 0 && d1 > 0) sizeTo(sq.side * d0 / d1);
} else {
moveBy(e.clientX - p.x, e.clientY - p.y);
}
p.x = e.clientX;
p.y = e.clientY;
});
function letGo(e) {
delete held[e.pointerId];
if (!heldIds().length) stage.classList.remove('is-moving');
}
stage.addEventListener('pointerup', letGo);
stage.addEventListener('pointercancel', letGo);
stage.addEventListener('keydown', function (e) {
if (!sq) return;
var step = e.shiftKey ? 32 : 8, dx = 0, dy = 0;
if (e.key === 'ArrowLeft') dx = -step;
else if (e.key === 'ArrowRight') dx = step;
else if (e.key === 'ArrowUp') dy = -step;
else if (e.key === 'ArrowDown') dy = step;
else if (e.key === '+' || e.key === '=') { e.preventDefault(); sizeTo(sq.side / 1.1); return; }
else if (e.key === '-' || e.key === '_') { e.preventDefault(); sizeTo(sq.side * 1.1); return; }
else return;
e.preventDefault();
moveBy(dx, dy);
});
window.addEventListener('resize', fit);
wrap.querySelector('[data-face-use]').addEventListener('click', function () {
if (!drawing || !sq || !F) return;
if (!padApi || !maker) { sayIn('place', say('failed')); return; }
if (padApi.isSaving()) return;
var made;
try { made = F.place(drawing, sq, SIDE); } catch (err) { sayIn('place', say(err && err.message === 'photo' ? 'photo' : 'failed')); return; }
padApi.busy(true);
sayIn('place', say('making'));
(F.cards ? F.cards(made, maker) : F.card(made, maker).then(function (url) { return { full: url, small: null }; }))
.then(function (pics) {
made.thumbnail = pics.full;
if (pics.small) made.thumbnailSmall = pics.small;
padApi.keep(made, function (text) { sayIn('place', text); }, source === 'pick');
}, function () {
padApi.busy(false);
sayIn('place', say('failed'));
});
});
}
})();
