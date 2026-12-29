
(function (global) {
'use strict';
function textOf(el) {
return (el.textContent || '').toLowerCase();
}
var COUSINS = [
['loop', 'repeat', 'again and again', 'forever'],
['music', 'song', 'sound', 'audio', 'track'],
['speed', 'faster', 'slower', 'slow', 'fast', 'time-lapse', 'timelapse'],
['photo', 'picture', 'image', 'background', 'trace'],
['post', 'share', 'link', 'publish', 'send'],
['export', 'download', 'gif', 'video', 'mp4', 'png'],
['save', 'draft', 'keep', 'backup'],
['undo', 'mistake', 'oops', 'take back'],
['colour', 'color', 'paint'],
['size', 'thick', 'thin', 'bigger', 'smaller'],
['erase', 'eraser', 'rub out', 'delete'],
['take', 'record', 'again'],
['page', 'frame', 'animate', 'animation', 'move', 'flipbook'],
['new', 'start', 'blank', 'fresh', 'clear']
];
function cousins(q) {
var out = [q];
if (q.length < 3) return out;
COUSINS.forEach(function (row) {
if (row.some(function (w) { return w === q || w.indexOf(q) === 0; })) {
row.forEach(function (w) { if (out.indexOf(w) < 0) out.push(w); });
}
});
return out;
}
function cacheOriginal(items) {
items.forEach(function (it) {
if (it.dataset.helpOrig === undefined) it.dataset.helpOrig = it.innerHTML;
});
}
function restore(items) {
items.forEach(function (it) {
if (it.dataset.helpOrig !== undefined) it.innerHTML = it.dataset.helpOrig;
});
}
function highlight(item, needle) {
var html = item.dataset.helpOrig;
if (!needle) { item.innerHTML = html; return; }
item.innerHTML = html;
var walker = document.createTreeWalker(item, NodeFilter.SHOW_TEXT, null);
var nodes = [], n;
while ((n = walker.nextNode())) nodes.push(n);
nodes.forEach(function (node) {
var lower = node.nodeValue.toLowerCase();
var i = lower.indexOf(needle);
if (i < 0) return;
var frag = document.createDocumentFragment();
var pos = 0;
while (i >= 0) {
frag.appendChild(document.createTextNode(node.nodeValue.slice(pos, i)));
var mk = document.createElement('mark');
mk.className = 'help-hit';
mk.textContent = node.nodeValue.slice(i, i + needle.length);
frag.appendChild(mk);
pos = i + needle.length;
i = lower.indexOf(needle, pos);
}
frag.appendChild(document.createTextNode(node.nodeValue.slice(pos)));
node.parentNode.replaceChild(frag, node);
});
}
function init(opts) {
opts = opts || {};
var drawer = document.getElementById(opts.drawerId || 'helpDrawer');
if (!drawer) return null;
var input = drawer.querySelector('#helpSearch');
var countEl = drawer.querySelector('#helpSearchCount');
var emptyEl = drawer.querySelector('#helpEmpty');
var headers = [].slice.call(drawer.querySelectorAll('.accordion-header'));
if (!headers.length) return null;
headers.forEach(function (header) {
header.addEventListener('click', function () {
var body = header.nextElementSibling;
var isOpen = header.classList.toggle('open');
header.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
if (body && body.classList.contains('accordion-body')) body.classList.toggle('open', isOpen);
if (isOpen) fitSoon();
});
});
[].slice.call(drawer.querySelectorAll('.help-tip')).forEach(function (tip) {
if (tip.querySelector('.help-more')) return;
var b = document.createElement('button');
b.type = 'button';
b.className = 'help-more';
b.textContent = 'More';
b.setAttribute('aria-expanded', 'false');
tip.appendChild(b);
});
var fitting = false;
function fitSoon() {
if (fitting || drawer.hidden) return;
fitting = true;
requestAnimationFrame(function () { fitting = false; fitMore(); });
}
function fitMore() {
if (drawer.hidden) return;
var seen = [].slice.call(drawer.querySelectorAll('.help-tip')).map(function (tip) {
var b = tip.querySelector('.help-more'), d = tip.querySelector('.help-desc');
if (!b || !d) return null;
var open = tip.classList.contains('is-open');
return { b: b, open: open, fits: !open && d.clientHeight ? d.scrollHeight <= d.clientHeight + 1 : null };
});
seen.forEach(function (s) {
if (!s) return;
var word = s.open ? 'Less' : 'More';
if (s.b.textContent !== word) s.b.textContent = word;
if (s.b.getAttribute('aria-expanded') !== String(s.open)) s.b.setAttribute('aria-expanded', String(s.open));
if (s.fits !== null && s.b.hidden !== s.fits) s.b.hidden = s.fits;
});
}
drawer.addEventListener('click', function (e) {
var b = e.target.closest('.help-more');
if (!b) return;
var tip = b.closest('.help-tip');
tip.classList.toggle('is-open');
fitMore();
});
drawer.addEventListener('helptab', fitSoon);
global.addEventListener('resize', fitSoon);
var sections = headers.map(function (h) {
var body = h.nextElementSibling;
while (body && !body.classList.contains('accordion-body')) body = body.nextElementSibling;
var items = body ? [].slice.call(body.querySelectorAll('.help-tip, .help-step')) : [];
cacheOriginal(items);
return {
header: h,
body: body,
badge: h.querySelector('.accordion-count'),
items: items,
wasOpen: h.classList.contains('open')
};
});
var total = sections.reduce(function (a, s) { return a + s.items.length; }, 0);
function setOpen(sec, open) {
sec.header.classList.toggle('open', open);
sec.header.setAttribute('aria-expanded', String(open));
if (sec.body) sec.body.classList.toggle('open', open);
}
function apply() {
var q = input ? input.value.trim().toLowerCase() : '';
var words = q ? cousins(q) : [];
var shown = 0;
sections.forEach(function (sec) {
var hits = 0;
sec.items.forEach(function (item) {
var text = textOf(item);
var hit = !q ? '' : (words.filter(function (w, k) {
return k === 0 ? text.indexOf(w) >= 0 : new RegExp('\\b' + w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\b').test(text);
})[0] || null);
var match = !q || hit !== null;
item.hidden = !match;
item.classList.toggle('is-searching', !!q && match);
if (match) { hits++; highlight(item, hit || q); }
});
shown += hits;
sec.header.hidden = q ? hits === 0 : false;
if (sec.body) sec.body.hidden = q ? hits === 0 : false;
if (sec.badge) sec.badge.textContent = q ? String(hits) : (hits + (hits === 1 ? ' tip' : ' tips'));
if (q) setOpen(sec, hits > 0);
else setOpen(sec, sec.wasOpen);
});
if (!q) restoreAll();
if (countEl) {
countEl.textContent = q
? (shown + ' of ' + total + (total === 1 ? ' entry' : ' entries'))
: (total + ' entries in ' + sections.length + ' sections');
}
if (emptyEl) emptyEl.hidden = !(q && shown === 0);
fitSoon();
return shown;
}
function restoreAll() {
sections.forEach(function (sec) { restore(sec.items); });
}
if (input) {
input.addEventListener('input', apply);
input.addEventListener('keydown', function (e) {
if (e.key === 'Escape' && input.value) { e.stopPropagation(); input.value = ''; apply(); }
});
}
document.addEventListener('keydown', function (e) {
if (drawer.hidden || !input) return;
var typing = document.activeElement === input;
if ((e.key === '/' && !typing) || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k')) {
e.preventDefault();
input.focus();
input.select();
}
});
apply();
return { apply: apply, reset: function () { if (input) input.value = ''; apply(); }, total: total };
}
global.SkriblHelpSearch = { init: init, cousins: cousins };
})(window);
