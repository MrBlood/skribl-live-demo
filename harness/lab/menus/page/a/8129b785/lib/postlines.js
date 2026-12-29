
(function (global) {
'use strict';
var doc = global.document, way = (/[?&]lines=(\w)/.exec(global.location.search) || [])[1] || (global.PHONE || {}).lines, sheet = doc.getElementById('postSheet');
if (!way || !sheet) return;
var fields = sheet.querySelector('.post-fields'), $ = function (q) { return sheet.querySelector(q); }, on = function (q) { var b = $(q + ' button.on'); return b ? b.textContent.trim() : ''; };
var CH = '<svg class="post-line-ch" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 10l5 5 5-5"/></svg>';
var IC = {
words: '<path d="M6 4h8.4L18 7.8V20H6z"/><path d="M9 11.2h6M9 14h6M9 16.8h3.6"/>',
wrap: '<path d="M4.6 10.4h14.8V20H4.6z"/><path d="M3.6 7h16.8v3.4H3.6zM12 7v13"/><path d="M12 7C9.4 7 7.6 6 7.9 4.6 8.3 3.1 11 3.6 12 7zM12 7c2.6 0 4.4-1 4.1-2.4C15.7 3.1 13 3.6 12 7z"/>',
speed: '<path d="M4.4 17.4a8.6 8.6 0 1 1 15.2 0"/><path d="M12 13.4l4-4.6"/><circle cx="12" cy="13.6" r="1.3" fill="currentColor"/>',
plays: '<path d="M8.2 8.2c-2.4 0-4.2 1.7-4.2 3.8s1.8 3.8 4.2 3.8c3.6 0 4-7.6 7.6-7.6 2.4 0 4.2 1.7 4.2 3.8s-1.8 3.8-4.2 3.8c-3.6 0-4-7.6-7.6-7.6z"/>'
};
var ALL = [
{ key: 'words', name: 'Its words', small: 'Words', of: ['#postItsBloob', '#postComes'],
says: function () { return on('#postItsBloobSeg') === 'Just for me' ? 'Just for you' : 'Go with it' + (come() ? ' · ' + come() : ''); }, brief: function () { return on('#postItsBloobSeg') === 'Just for me' ? 'For you' : come() || 'With it'; } },
{ key: 'wrap', name: 'Wrap', small: 'Wrap', first: 'What shows before Play.', of: ['#postWrap'], says: wrapped, brief: function () { var w = wrapped(); return /finished/i.test(w) ? 'Finished' : paper() || w; } },
{ key: 'speed', name: 'Viewers start at', small: 'Speed', of: ['.post-speed'], says: function () { return on('#postSpeedSeg'); }, brief: function () { return on('#postSpeedSeg'); } },
{ key: 'plays', name: 'Plays', small: 'Plays', of: ['#postPlays'], says: function () { return on('#postPlaysSeg') || 'Forever'; }, brief: function () { return /loop/i.test(on('#postPlaysSeg')) ? 'On a loop' : on('#postPlaysSeg') || 'Forever'; } }
];
function come() { var b = $('#postComes:not([hidden]) [aria-pressed="true"]'); return b ? b.textContent.trim() : ''; }
function paper() { var t = $('#postWrapPaper:not([hidden]) .post-wrap-tile[aria-pressed="true"]'); return t ? t.getAttribute('aria-label') : ''; }
function wrapped() { var p = paper(); return p ? p + ' paper' : ($('#postWrapHint').textContent || '').split('.')[0]; }
var up = null, lines = [], card = doc.createElement('div'), room = doc.createElement('div'), row = doc.createElement('div');
card.className = 'post-lines way-' + way; card.id = 'postLines';
sheet.classList.add('has-lines', 'way-' + way);
ALL.forEach(function (L) {
L.els = L.of.map($).filter(Boolean);
if (!L.els.length) return;
lines.push(L);
L.btn = doc.createElement('button'); L.btn.type = 'button'; L.btn.setAttribute('aria-expanded', 'false'); L.btn.dataset.line = L.key;
L.room = doc.createElement('div'); L.room.className = 'post-line-room'; L.room.id = 'postRoom-' + L.key; L.room.hidden = true;
L.btn.setAttribute('aria-controls', L.room.id);
if (way === 'a') { L.btn.className = 'post-line'; L.btn.innerHTML = '<b>' + L.name + '</b><span class="post-line-says"></span>' + CH; }
else { L.btn.className = 'post-four-one'; L.btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true">' + IC[L.key] + '</svg><b>' + L.small + '</b><span class="post-line-says"></span>'; }
});
fields.insertBefore(card, $('#postItsBloob') || $('#postWrap'));
if (way === 'b') { row.className = 'post-four'; row.setAttribute('role', 'group'); row.setAttribute('aria-label', 'How it goes'); card.appendChild(row); }
lines.forEach(function (L) {
var box = doc.createElement('div'); box.className = 'post-line-box';
if (way === 'a') { var it = doc.createElement('div'); it.className = 'post-line-it'; it.appendChild(L.btn); it.appendChild(L.room); card.appendChild(it); L.it = it; }
else { row.appendChild(L.btn); card.appendChild(L.room); }
L.room.appendChild(box); L.els.forEach(function (e) { box.appendChild(e); });
if (way === 'a' && L.first) { var h = doc.createElement('span'); h.className = 'post-speed-hint'; h.textContent = L.first; L.els[0].insertBefore(h, L.els[0].firstChild); }
L.btn.addEventListener('click', function () { open(up === L && way === 'a' ? null : L); });
new MutationObserver(say).observe(L.room, { subtree: true, attributes: true, attributeFilter: ['class', 'aria-pressed', 'hidden'], childList: true, characterData: true });
});
function there(L) { return !L.els[0].hidden; }
function say() {
lines.forEach(function (L) {
var t = way === 'a' ? L.says() : L.brief(), el = L.btn.querySelector('.post-line-says'), here = there(L);
if (el.textContent !== t) el.textContent = t;
if (way === 'b' && L.btn.hidden !== !here) L.btn.hidden = !here;
});
}
function open(L, now) {
if (L === up) return;
var was = up, H = global.SkriblPostSheet && global.SkriblPostSheet.current; up = L;
lines.forEach(function (o) { var k = o === L; o.btn.setAttribute(way === 'a' ? 'aria-expanded' : 'aria-pressed', String(k)); o.btn.classList.toggle('is-up', k); });
function change() { lines.forEach(function (o) { o.room.hidden = o !== L; }); }
if (now || !H) { change(); return; }
if (way === 'a') H.settle([was && was.room, L && L.room], change);
else { H.settle([card.__roomy = card.__roomy || roomy()], change); if (L && L.room.animate && !global.matchMedia('(prefers-reduced-motion: reduce)').matches) L.room.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 220, easing: 'ease' }); }
if (way === 'a' && L) follow(L);
}
var going = 0;
function follow(L) {
var t0 = 0, me = ++going, foot = doc.getElementById('postFoot'), pic = doc.getElementById('postPreview');
(function step(now) {
if (me !== going || up !== L) return;
t0 = t0 || now || 0;
var s = sheet.getBoundingClientRect().top + 12, cut = s - pic.getBoundingClientRect().top, by = L.room.getBoundingClientRect().bottom - foot.getBoundingClientRect().top + 12;
if (cut > 0.5) sheet.scrollTop -= cut; else if (by > 0.5) sheet.scrollTop += Math.min(by, -cut);
if (!now || now - t0 < 480) global.requestAnimationFrame(step);
})();
}
function roomy() { var d = doc.createElement('div'); d.className = 'post-line-roomy'; lines.forEach(function (o) { d.appendChild(o.room); }); card.appendChild(d); return d; }
if (way === 'b') { lines.forEach(function (L) { L.btn.setAttribute('aria-pressed', 'false'); L.btn.removeAttribute('aria-expanded'); }); card.__roomy = roomy(); }
new MutationObserver(function () {
if (doc.getElementById('postOverlay').hidden) return;
say(); setTimeout(say, 60); setTimeout(say, 900);
if (way === 'b') { if (!up || !there(up)) open(lines.filter(there)[0], true); } else open(null, true);
}).observe(doc.getElementById('postOverlay'), { attributes: true, attributeFilter: ['hidden'] });
say();
global.SkriblPostLines = { open: function (k) { open(lines.filter(function (L) { return L.key === k; })[0] || null); } };
})(window);
