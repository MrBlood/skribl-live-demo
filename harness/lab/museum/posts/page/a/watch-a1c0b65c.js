
(function () {
'use strict';
var doc = document;
var box = doc.querySelector('[data-watch]');
if (!box) return;
var hint = doc.querySelector('[data-wt-hint]');
var touch = window.matchMedia ? window.matchMedia('(hover: none) and (pointer: coarse)') : null;
var reduced = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
function still() { return !!(reduced && reduced.matches); }
function waits() { return still() || doc.documentElement.getAttribute('data-watch-self') === 'tap'; }
var QUIET_MS = 2000, FIT_OVER = 60000, FIT_MS = 30000, NEAR = 3;
var on = null, quietT = 0, viewerRate = 0, asking = false;
function slides() { return Array.prototype.slice.call(box.querySelectorAll('.wt-slide:not([hidden])')); }
function playerOf(s) {
var el = s && s.querySelector('.post-art [data-skribl-inline]');
if (!el) return null;
if (!el._skriblInline && window.SkriblInline) window.SkriblInline.mount(s);
var pl = el._skriblInline || null;
return pl && pl.up ? pl.up() : pl;
}
function lineOf(pl) {
try { return JSON.parse(pl.el.getAttribute('data-skribl-line') || 'null') || {}; } catch (e) { return {}; }
}
function loud() { clearTimeout(quietT); doc.body.classList.remove('wt-quiet'); }
function quietSoon() {
clearTimeout(quietT);
if (still()) return;
quietT = setTimeout(function () {
var pl = playerOf(on);
if (pl && pl.state().state === 'playing' && !showsOpen()) doc.body.classList.add('wt-quiet');
}, QUIET_MS);
}
function ended(show) {
var more = on && on.nextElementSibling && !on.nextElementSibling.hasAttribute('data-wt-last');
if (!hint) return;
hint.textContent = hint.getAttribute(touch && touch.matches ? 'data-touch' : 'data-keys');
hint.hidden = !(show && more);
}
function remember(s) {
var card = s && s.querySelector('.post-card'), id = card && card.getAttribute('data-post');
if (!id || !window.history || !window.history.replaceState) return;
try {
var u = new URL(window.location.href);
if (u.searchParams.get('start') === id) return;
u.searchParams.set('start', id);
window.history.replaceState(window.history.state, '', u.pathname + u.search + u.hash);
} catch (e) {   }
}
function paced(s, pl) { s._wtPlays = pl; s._wtRate = pl.rate(); }
function chose() {
var pl = on && on._wtPlays, r = pl && pl.rate();
if (r && Math.abs(r - on._wtRate) > 1e-6) viewerRate = r;
}
function start(s) {
if (on === s) return;
var pl0 = playerOf(on);
chose();
if (pl0) pl0.pause();
on = s;
slides().forEach(function (x) { x.classList.toggle('is-on', x === s); });
remember(s);
ended(false);
loud();
if (slides().indexOf(s) >= slides().length - NEAR) more();
var pl = playerOf(s);
if (!pl) return;
if (viewerRate) pl.setRate(viewerRate);
else if (!doc.documentElement.hasAttribute('data-watch-start')) {
var ln = lineOf(pl);
var plays = ln.play || ln.drawn || 0;
if (ln.speed == null && plays > FIT_OVER && pl.rate() === 1) pl.setRate(Math.max(1, plays / FIT_MS));
}
paced(s, pl);
pl.seek(0);
if (!pl.el.classList.contains('is-wrapped') && !waits()) pl.play();
quietSoon();
}
var io = new IntersectionObserver(function (es) {
es.forEach(function (e) { if (e.isIntersecting && e.intersectionRatio >= 0.6) start(e.target); });
}, { root: box, threshold: [0.6] });
function watchAll() { slides().forEach(function (s) { if (!s._wtSeen) { s._wtSeen = true; io.observe(s); } }); }
watchAll();
if (!slides().length) more();
function step(d) {
var list = slides(), i = list.indexOf(on), t = list[Math.max(0, Math.min(list.length - 1, i + d))];
if (d > 0 && (!t || t === on)) more();
if (t && t !== on) t.scrollIntoView({ behavior: still() ? 'auto' : 'smooth', block: 'start' });
}
Array.prototype.forEach.call(doc.querySelectorAll('[data-wt-step]'), function (b) {
b.addEventListener('click', function () { step(+b.getAttribute('data-wt-step')); });
});
doc.addEventListener('keydown', function (e) {
if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey) return;
var t = e.target, typing = t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName));
if (typing || doc.querySelector('.make.is-open')) return;
if (e.key === 'ArrowDown' || e.key === 'PageDown') { e.preventDefault(); step(1); }
else if (e.key === 'ArrowUp' || e.key === 'PageUp') { e.preventDefault(); step(-1); }
else if (e.key === ' ' && !(t && /^(BUTTON|A)$/.test(t.tagName))) { e.preventDefault(); toggle(); }
});
var chip = doc.querySelector('[data-wt-chip]'), shows = doc.querySelector('[data-wt-shows]');
function showsOpen() { return !!(chip && chip.getAttribute('aria-expanded') === 'true'); }
function closeShows(toChip) {
if (!showsOpen()) return;
chip.setAttribute('aria-expanded', 'false');
shows.classList.remove('is-open');
setTimeout(function () { if (!showsOpen()) shows.hidden = true; }, 220);
if (toChip) chip.focus();
quietSoon();
}
function openShows(toItem) {
if (!chip || !shows || showsOpen()) return;
loud();
shows.hidden = false;
chip.setAttribute('aria-expanded', 'true');
requestAnimationFrame(function () { requestAnimationFrame(function () { if (showsOpen()) shows.classList.add('is-open'); }); });
if (toItem) {
var cur = shows.querySelector('[aria-current]') || shows.querySelector('a');
if (cur) cur.focus();
}
}
if (chip && shows) {
chip.addEventListener('click', function () { if (showsOpen()) closeShows(false); else openShows(false); });
chip.addEventListener('keydown', function (e) {
if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); openShows(true); }
else if (e.key === 'Escape' && showsOpen()) { e.preventDefault(); closeShows(true); }
});
shows.addEventListener('keydown', function (e) {
var items = Array.prototype.slice.call(shows.querySelectorAll('a')), i = items.indexOf(doc.activeElement);
if (e.key === 'Escape') { e.preventDefault(); closeShows(true); }
else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
e.preventDefault();
var n = items[(i + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length];
if (n) n.focus();
}
});
doc.addEventListener('focusin', function (e) {
if (showsOpen() && !chip.parentNode.contains(e.target)) closeShows(false);
});
window.addEventListener('click', function (e) {
if (!showsOpen() || (e.target && chip.parentNode.contains(e.target))) return;
e.preventDefault();
e.stopImmediatePropagation();
closeShows(false);
}, true);
}
function toggle() {
var pl = playerOf(on);
if (!pl) return;
if (pl.state().state === 'playing') { pl.pause(); loud(); return; }
ended(false);
pl.play();
loud();
quietSoon();
}
window.addEventListener('click', function (e) {
var t = e.target;
if (!t || !t.closest || !box.contains(t)) return;
if (t.closest('a, button, input, textarea, select, label, .post-row, .skribl-inline-line, [data-wt-last]')) return;
if (t.closest('.skribl-inline')) {
e.preventDefault();
e.stopPropagation();
toggle();
return;
}
if (doc.body.classList.contains('wt-quiet')) {
e.preventDefault();
e.stopPropagation();
loud();
quietSoon();
return;
}
if (t.closest('.post-card')) return;
var slide = t.closest('.wt-slide'), card = slide && slide.querySelector('.post-card');
e.preventDefault();
e.stopPropagation();
if (!card) return;
card.dispatchEvent(new MouseEvent('click', {
bubbles: true, cancelable: true, view: window, detail: e.detail, button: e.button,
clientX: e.clientX, clientY: e.clientY, screenX: e.screenX, screenY: e.screenY,
ctrlKey: e.ctrlKey, metaKey: e.metaKey, shiftKey: e.shiftKey, altKey: e.altKey
}));
}, true);
doc.addEventListener('pointermove', function (e) {
if (e.pointerType !== 'mouse' || !doc.body.classList.contains('wt-quiet')) return;
loud();
quietSoon();
});
box.addEventListener('skribl:ended', function (e) {
if (!on || !on.contains(e.target)) return;
loud();
ended(true);
}, true);
box.addEventListener('skribl:turned', function () {
chose();
var pl = playerOf(on);
if (pl) { if (viewerRate) pl.setRate(viewerRate); paced(on, pl); }
ended(false);
loud();
quietSoon();
});
box.addEventListener('click', function (e) {
if (!e.target.closest || !e.target.closest('.post-art button')) return;
setTimeout(function () {
var pl = playerOf(on);
if (pl && pl.state().state === 'playing') { ended(false); quietSoon(); }
}, 60);
});
function more() {
var next = box.getAttribute('data-next');
if (!next || asking) return;
asking = true;
var url = box.getAttribute('data-more') + '?show=' + encodeURIComponent(box.getAttribute('data-show') || '')
+ '&before=' + encodeURIComponent(next);
fetch(url, { credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
.then(function (j) {
var tmp = doc.createElement('div'), last = box.querySelector('[data-wt-last]');
tmp.innerHTML = j.html || '';
var have = {}, added = 0, hadNone = !box.querySelector('.wt-slide .post-card[data-post]');
Array.prototype.forEach.call(box.querySelectorAll('.wt-slide .post-card[data-post]'), function (c) {
have[c.getAttribute('data-post')] = true;
});
Array.prototype.slice.call(tmp.children).forEach(function (s) {
var card = s.querySelector && s.querySelector('.post-card[data-post]'), id = card && card.getAttribute('data-post');
if (id && have[id]) return;
if (id) have[id] = true;
added++;
box.insertBefore(s, last);
if (window.SocialWhen) window.SocialWhen(s);
});
if (window.SkriblInline) window.SkriblInline.mount(box);
box.setAttribute('data-next', j.next || '');
var none = last && last.querySelector('.wt-none');
if (added && none && none.getAttribute('data-end')) none.textContent = none.getAttribute('data-end');
if (!j.next && last) last.hidden = false;
if (hadNone && added) {
var firstOne = box.querySelector('.wt-slide:not([data-wt-last])');
if (firstOne) box.scrollTop = firstOne.offsetTop;
}
watchAll();
asking = false;
if (!added && j.next && j.next !== next) more();
}, function () { asking = false; });
}
})();
