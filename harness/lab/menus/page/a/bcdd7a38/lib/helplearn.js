
(function () {
'use strict';
var drawer = document.getElementById('helpDrawer');
var sheet = document.getElementById('helpWatch');
var look = document.getElementById('helpLook');
var tabWatch = document.getElementById('helpTabWatch');
var tabLook = document.getElementById('helpTabLook');
var box = sheet;
var answer = document.getElementById('askAnswer');
if (!drawer || !sheet || !look) return;
var scroller = drawer.querySelector('.help-drawer-inner');
var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
var all = Array.prototype.slice.call(sheet.querySelectorAll('.learn-card'));
var cards = all.filter(function (c) { return c.hasAttribute('data-demo'); });
var clips = all.filter(function (c) { return c.hasAttribute('data-clip-dark'); });
var ready = null;
var visible = new Set();
var sheetOpen = false;
function loadPlayer() {
if (ready) return ready;
ready = new Promise(function (done) {
if (window.SkriblInline) { done(); return; }
var css = document.createElement('link');
css.rel = 'stylesheet';
css.href = box.getAttribute('data-player-css');
document.head.appendChild(css);
var js = document.createElement('script');
js.src = box.getAttribute('data-player-js');
js.onload = js.onerror = function () { done(); };
document.head.appendChild(js);
});
return ready;
}
var viewerOpen = false;
function open() { return !drawer.hidden && sheetOpen && !viewerOpen; }
function sync(card) {
var v = card.querySelector('.learn-video');
if (v) {
if (!v.getAttribute('src')) return;
if (open() && visible.has(card) && !reduce) { var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); }
else v.pause();
return;
}
var p = card._learnPlayer;
if (!p || reduce) return;
if (open() && visible.has(card)) p.play(); else p.pause();
}
var h264 = (function () {
try { return !!document.createElement('video').canPlayType('video/mp4; codecs="avc1.640028"'); }
catch (e) { return true; }
}());
function clipSrc(card) {
var light = document.documentElement.getAttribute('data-theme') === 'light';
return card.getAttribute('data-clip-' + (light ? 'light' : 'dark') + (h264 ? '' : '-webm'));
}
function startClip(card) {
var v = card.querySelector('.learn-video');
var src = clipSrc(card);
if (v.getAttribute('src') === src) return;
var light = document.documentElement.getAttribute('data-theme') === 'light';
v.setAttribute('poster', card.getAttribute(light ? 'data-poster-light' : 'data-poster-dark'));
if (reduce) { card.classList.add('learn-ready'); return; }
if (!v._learnErr) { v._learnErr = true; v.addEventListener('error', function () { failed(card); }); }
v.setAttribute('src', src);
v.preload = 'auto';
if (!card._learnSeen) { card._learnSeen = true; if (io) io.observe(card); else visible.add(card); }
card.classList.add('learn-ready');
sync(card);
}
new MutationObserver(function () {
if (open()) clips.forEach(function (c) { if (c._learnWanted) startClip(c); });
})
.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
var io = window.IntersectionObserver ? new IntersectionObserver(function (entries) {
entries.forEach(function (e) {
if (e.isIntersecting) visible.add(e.target); else visible.delete(e.target);
sync(e.target);
});
}, { threshold: 0.35 }) : null;
cards.forEach(function (c) {
var st = c.querySelector('.learn-stage');
if (st) c._learnPristine = st.innerHTML;
});
function start(card) {
if (card._learnStarted) return card._learnLoad;
card._learnStarted = true;
card._learnLoad = fetch(card.getAttribute('data-demo'))
.then(function (r) { return r.ok ? r.json() : null; })
.then(function (payload) {
card._learnPayload = payload;
if (!payload || !window.SkriblInline) { failed(card); return; }
var p = window.SkriblInline.attach(card.querySelector('.skribl-inline'), payload, { ambient: true });
if (!p) { failed(card); return; }
p.setLoop(true);
card._learnPlayer = p;
card.classList.add('learn-ready');
if (io) io.observe(card); else visible.add(card);
sync(card);
})
.catch(function () { failed(card); });
return card._learnLoad;
}
var failBox = document.getElementById('learnFail');
var failCount = document.getElementById('learnFailCount');
var retryBtn = document.getElementById('learnRetry');
function tellFails() {
if (!failBox) return;
var n = all.filter(function (c) { return c.classList.contains('learn-failed'); }).length;
var was = !failBox.hidden;
failBox.hidden = !n;
failCount.textContent = !n ? '' : (n === 1 ? '1 example couldn\u2019t load.'
: n + ' examples couldn\u2019t load.');
if (was && !n && failBox.contains(document.activeElement)) (tabWatch || document.getElementById('helpSearch')).focus({ preventScroll: true });
}
function failed(card) {
card.classList.add('learn-failed');
tellFails();
}
if (retryBtn) retryBtn.addEventListener('click', function () {
var again = all.filter(function (c) { return c.classList.contains('learn-failed'); });
if (!window.SkriblInline) ready = null;
again.forEach(function (c) {
c.classList.remove('learn-failed');
if (c.hasAttribute('data-clip-dark')) {
c.querySelector('.learn-video').removeAttribute('src');
if (open()) startClip(c);
} else {
c._learnStarted = false;
c._learnLoad = null;
}
});
tellFails();
loadPlayer().then(function () {
again.forEach(function (c) { if (c.hasAttribute('data-demo')) { start(c); sync(c); } });
});
});
function want(card) {
if (card._learnWanted) return;
card._learnWanted = true;
if (near) near.unobserve(card);
if (card.hasAttribute('data-clip-dark')) { startClip(card); sync(card); }
else loadPlayer().then(function () { start(card); sync(card); });
}
var near = window.IntersectionObserver ? new IntersectionObserver(function (entries) {
entries.forEach(function (e) {
if (!e.isIntersecting || !open()) return;
want(e.target);
var next = e.target.nextElementSibling;
if (next && all.indexOf(next) >= 0) want(next);
});
}, { root: scroller, rootMargin: '0px 0px 50% 0px' }) : null;
function startAll() {
if (!near) { all.forEach(want); return; }
all.forEach(function (c) { if (!c._learnWanted) { near.unobserve(c); near.observe(c); } });
}
function syncAll() { cards.forEach(sync); clips.forEach(sync); }
function toTop() {
if (!scroller) return;
if (scroller.scrollTo) scroller.scrollTo({ top: 0, behavior: 'instant' });
else scroller.scrollTop = 0;
}
var view = 'home';
function show(next, focus) {
var was = view;
view = next;
sheetOpen = view === 'home';
sheet.hidden = view !== 'home';
look.hidden = view !== 'look';
if (answer) answer.hidden = view !== 'answer';
if (tabWatch && tabLook) {
tabWatch.setAttribute('aria-selected', String(sheetOpen));
tabLook.setAttribute('aria-selected', String(!sheetOpen));
tabWatch.tabIndex = sheetOpen ? 0 : -1;
tabLook.tabIndex = sheetOpen ? -1 : 0;
if (focus) (sheetOpen ? tabWatch : tabLook).focus({ preventScroll: true });
}
if (view !== was) toTop();
if (sheetOpen) startAll();
syncAll();
look.dispatchEvent(new CustomEvent('helptab', { bubbles: true, detail: { look: view === 'look' } }));
}
function showTab(watch, focus) { show(watch ? 'home' : 'look', focus); }
if (tabWatch && tabLook) {
tabWatch.addEventListener('click', function () { showTab(true); });
tabLook.addEventListener('click', function () { showTab(false); });
[tabWatch, tabLook].forEach(function (t) {
t.addEventListener('keydown', function (e) {
if (e.key === 'ArrowRight' || e.key === 'ArrowLeft' || e.key === 'Home' || e.key === 'End') {
e.preventDefault();
var watch = e.key === 'Home' ? true : e.key === 'End' ? false : t !== tabWatch;
showTab(watch, true);
}
});
});
}
drawer.addEventListener('keydown', function (e) {
if (e.key !== 'Escape') return;
if (viewerOpen) { e.stopPropagation(); e.preventDefault(); closeViewer(); }
});
var viewer = document.getElementById('learnViewer');
var vStage = document.getElementById('learnViewerStage');
var vTitle = document.getElementById('learnViewerTitle');
var vPlayer = null, vVideo = null, vFrom = null;
var SOUND = 'skribl.inline.sound', wasSound;
function sung(card, payload) {
var url = card.getAttribute('data-song'), f0 = payload.frames[0];
if (!url) return payload;
var f = Object.assign({}, f0, { music: Object.assign({}, f0.music, { data: url }) });
return Object.assign({}, payload, { frames: [f].concat(payload.frames.slice(1)) });
}
function loud(on) {
try {
if (on) { wasSound = sessionStorage.getItem(SOUND); window.SkriblInline.setSoundOn(true); }
else if (wasSound !== undefined) { window.SkriblInline.setSoundOn(wasSound === '1'); if (wasSound === null) sessionStorage.removeItem(SOUND); wasSound = undefined; }
} catch (e) {}
}
function closeViewer() {
if (!viewerOpen || !viewer) return;
viewerOpen = false;
if (vPlayer) { try { vPlayer.pause(); } catch (e) {} vPlayer = null; }
loud(false);
if (vVideo) { vVideo.pause(); vVideo = null; }
vStage.innerHTML = '';
viewer.hidden = true;
syncAll();
if (drawer.hidden) return;
if (window.SkriblModal) window.SkriblModal.close(viewer);
else if (vFrom) vFrom.focus({ preventScroll: true });
}
function openViewer(card) {
if (!viewer) return;
var t = card.querySelector('.learn-title');
var n = t && t.querySelector('.learn-n');
vTitle.textContent = t ? t.textContent.slice(n ? n.textContent.length : 0).trim() : '';
vStage.innerHTML = '';
vStage.removeAttribute('data-shape');
vFrom = card.querySelector('.learn-stage');
var vTry = document.getElementById('learnViewerTry'), cTry = card.querySelector('[data-try]');
if (vTry) {
vTry.hidden = !cTry;
if (cTry) { vTry.setAttribute('data-try', cTry.getAttribute('data-try')); vTry.setAttribute('aria-label', cTry.getAttribute('aria-label') || 'Try it'); }
else vTry.removeAttribute('data-try');
}
viewerOpen = true;
syncAll();
viewer.hidden = false;
if (window.SkriblModal) window.SkriblModal.open(viewer, vFrom);
var close = document.getElementById('learnViewerClose');
if (close) close.focus({ preventScroll: true });
if (card.hasAttribute('data-clip-dark')) {
var light = document.documentElement.getAttribute('data-theme') === 'light';
var v = document.createElement('video');
v.className = 'learn-viewer-video';
v.muted = true; v.loop = true; v.playsInline = true;
v.setAttribute('playsinline', '');
v.setAttribute('poster', card.getAttribute(light ? 'data-poster-light' : 'data-poster-dark'));
if (card.getAttribute('data-shape')) vStage.setAttribute('data-shape', card.getAttribute('data-shape'));
vStage.appendChild(v);
vVideo = v;
if (reduce) { v.controls = true; v.preload = 'none'; v.setAttribute('src', clipSrc(card)); }
else { v.setAttribute('src', clipSrc(card)); var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); }
return;
}
vStage.innerHTML = card._learnPristine || '';
var box = vStage.querySelector('.skribl-inline');
loadPlayer().then(function () { return start(card); }).then(function () {
if (!viewerOpen || !box || !card._learnPayload || !window.SkriblInline) return;
if (card.hasAttribute('data-song')) loud(true);
var p = window.SkriblInline.attach(box, sung(card, card._learnPayload), { ambient: true });
if (!p) return;
p.setLoop(true);
vPlayer = p;
if (!reduce) p.play();
});
}
all.forEach(function (card) {
var st = card.querySelector('.learn-stage');
if (!st) return;
st.addEventListener('click', function (e) {
e.preventDefault(); e.stopPropagation();
openViewer(card);
}, true);
st.addEventListener('keydown', function (e) {
if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openViewer(card); }
});
});
if (viewer) viewer.addEventListener('click', function (e) {
var t = e.target.closest('[data-try]');
if (t) { tryTool(t.getAttribute('data-try')); return; }
if (e.target.closest('[data-viewer-close]')) closeViewer();
});
function onOpenChange() {
if (!drawer.hidden) { clips.forEach(function (c) { if (c._learnWanted) startClip(c); }); showTab(true); }
else { closeViewer(); syncAll(); }
}
new MutationObserver(onOpenChange).observe(drawer, { attributes: true, attributeFilter: ['hidden'] });
if (!drawer.hidden) onOpenChange();
function tryTool(tool) {
var close = document.getElementById('helpClose');
if (close) close.click();
setTimeout(function () {
if (typeof window.shelfSetTool === 'function') { window.shelfSetTool(tool); return; }
var btn = document.querySelector('.tool-btn[data-tool="' + tool + '"]');
if (btn && !btn.classList.contains('active')) btn.click();
}, 0);
}
sheet.addEventListener('click', function (e) {
var b = e.target.closest('[data-try]');
if (b) tryTool(b.getAttribute('data-try'));
});
var row = document.getElementById('learnAll');
var steps = row ? [].slice.call(document.querySelectorAll('.learn-arrow[data-learn-step]')) : [];
function stepsSync() {
var at = row.scrollLeft, end = row.scrollWidth - row.clientWidth, had = document.activeElement;
steps.forEach(function (b) {
b.hidden = b.getAttribute('data-learn-step') === '-1' ? at <= 2 : at >= end - 2;
});
if (had && had.hidden && steps.indexOf(had) >= 0) {
var other = steps.filter(function (b) { return b !== had && !b.hidden; })[0];
if (other) other.focus({ preventScroll: true });
}
}
var glide = null;
function landings() {
var rr = row.getBoundingClientRect(), at = row.scrollLeft, max = row.scrollWidth - row.clientWidth, out = [max];
var cards = row.querySelectorAll('.learn-card');
for (var i = 0; i < cards.length; i++) {
if (!cards[i].getClientRects().length) continue;
var m = parseFloat(getComputedStyle(cards[i]).scrollMarginLeft) || 0;
out.push(Math.max(0, Math.min(max, at + cards[i].getBoundingClientRect().left - rr.left - m)));
}
return out.sort(function (a, b) { return a - b; });
}
function settle() {
if (glide) cancelAnimationFrame(glide.raf);
glide = null;
row.style.scrollSnapType = '';
}
function stepRow(dir) {
var base = glide ? glide.to : row.scrollLeft, page = Math.max(0, row.clientWidth - 48), all = landings(), to;
if (dir > 0) {
var on = all.filter(function (x) { return x > base + 1; });
var fit = on.filter(function (x) { return x <= base + page; });
to = fit.length ? fit[fit.length - 1] : on[0];
} else {
var back = all.filter(function (x) { return x < base - 1; });
var reach = back.filter(function (x) { return x >= base - page; });
to = reach.length ? reach[0] : back[back.length - 1];
}
if (to === undefined) return;
var from = row.scrollLeft;
settle();
if ((window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) || Math.abs(to - from) < 1) {
row.scrollLeft = to;
return;
}
row.style.scrollSnapType = 'none';
var t0 = null, dur = 700, g = glide = { to: to, raf: 0 };
function frame(now) {
if (glide !== g) return;
if (t0 === null) t0 = now;
var k = Math.min(1, (now - t0) / dur);
row.scrollLeft = from + (to - from) * (0.5 - Math.cos(Math.PI * k) / 2);
if (k < 1) g.raf = requestAnimationFrame(frame);
else settle();
}
g.raf = requestAnimationFrame(frame);
}
if (row && steps.length) {
steps.forEach(function (b) {
b.addEventListener('click', function () { stepRow(+b.getAttribute('data-learn-step')); });
});
['wheel', 'pointerdown', 'touchstart'].forEach(function (type) {
row.addEventListener(type, function () { if (glide) settle(); }, { passive: true });
});
row.addEventListener('scroll', stepsSync, { passive: true });
window.addEventListener('resize', stepsSync);
if (window.ResizeObserver) new ResizeObserver(stepsSync).observe(row);
stepsSync();
}
window.SkriblHelpLearn = {
show: show,
view: function () { return view; }
};
}());
