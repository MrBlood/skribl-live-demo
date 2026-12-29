
(function () {
'use strict';
function attach(cfg) {
var $ = function (id) { return document.getElementById(id); };
var overlay = $('postOverlay');
if (!overlay) return null;
var sheet = $('postSheet');
var titleInput = $('postTitleInput');
var captionInput = $('postCaptionInput');
var charCount = $('postCharCount');
var previewImg = $('postPreviewImg');
var previewFrame = $('postPreview');
var submitBtn = $('postSubmitBtn');
var publicInput = $('postPublicInput');
var submitLabel = $('postSubmitLabel');
var postIcon = $('postSubmitIcon');
var backupIcon = $('postBackupIcon');
var backingUp = false;
var soundMark = $('postSound');
var soundDot = $('postSoundDot');
var soundText = $('postSoundText');
var watchBtn = $('postWatchBtn');
var shareBtn = $('postShareBtn');
var copyBtn = $('postCopyBtn');
var resultRow = $('postResult');
var keyRow = $('postKeyRow');
var keyBtn = $('postKeyBtn');
var publicSub = $('postPublicSub');
var lastKey = null;
var status = $('postStatus');
var statusLabel = $('postStatusLabel');
var progressFill = $('postProgressFill');
var body = $('postBody');
var foot = $('postFoot');
var capAdd = $('postCaptionAdd');
var capField = $('postCaptionField');
var toast = cfg.toast || function () {};
var lastPostUrl = null, lastPostTitle = '';
var done = $('postDone');
var next = $('postNext');
var jumpImg = $('postJump');
var cardMedia = $('postCardMedia');
var cardPic = $('postCardPic');
var cardTpl = $('postCardTpl'), cardBox = null;
var cardTitle = $('postCardTitle');
var cardCaption = $('postCardCaption');
var cardMore = $('postCardMore');
var cardMeta = $('postCardMeta');
var homeBtn = $('postHomeBtn');
var homeLabel = $('postHomeLabel');
var anotherBtn = $('postAnotherBtn');
var closeBtn = $('postCloseBtn');
var previewBg = null, previewRatio = 1.6;
var closeTimer = null;
var posting = false;
var SLOW_MS = cfg.slowMs || 20000;
var slowTimer = null, slow = false;
function clearSlow() { clearTimeout(slowTimer); slowTimer = null; slow = false; }
function revealStatus() {
if (!sheet || status.hidden || overlay.hidden) return;
if (pinned()) return;
var last = status;
if (status.classList.contains('error') && submitBtn.getClientRects().length
&& submitBtn.getBoundingClientRect().bottom > status.getBoundingClientRect().bottom) last = submitBtn;
var room = Math.min(sheet.getBoundingClientRect().bottom, window.innerHeight) - 12;
var over = last.getBoundingClientRect().bottom - room;
if (over > 0) sheet.scrollTop += Math.ceil(over);
if (last.getBoundingClientRect().bottom > window.innerHeight) last.scrollIntoView({ block: 'nearest' });
}
function pinned() { return !!(foot && foot.getClientRects().length && getComputedStyle(foot).position === 'sticky'); }
function footEdge() {
if (!foot || !sheet || overlay.hidden) return;
var pin = pinned();
foot.classList.toggle('is-under', pin && sheet.scrollHeight - sheet.scrollTop - sheet.clientHeight > 1);
sheet.style.scrollPaddingBottom = pin ? foot.offsetHeight + 'px' : '';
}
if (foot && sheet) {
sheet.addEventListener('scroll', footEdge, { passive: true });
if (typeof ResizeObserver === 'function') {
var footSize = new ResizeObserver(footEdge);
footSize.observe(sheet);
footSize.observe(body);
footSize.observe(foot);
} else {
addEventListener('resize', footEdge);
}
}
if (status && typeof MutationObserver === 'function') {
var revealFrame = 0;
new MutationObserver(function () {
cancelAnimationFrame(revealFrame);
revealFrame = requestAnimationFrame(revealStatus);
}).observe(status, { attributes: true, attributeFilter: ['hidden', 'class'],
childList: true, characterData: true, subtree: true });
}
function updateCharCount() {
charCount.textContent = captionInput.value.length + ' / ' + captionInput.maxLength;
}
var IDLE_LABEL = (submitLabel.textContent || '').trim() || 'Post to ' + ((window.SKRIBL_WORDS || {}).app || 'Skribl');
var BUSY_LABEL = cfg.compose ? 'Adding…' : 'Posting…';
function setState(state) {
clearSlow();
if (state === 'idle') {
posting = false;
unpost();
status.hidden = true;
status.classList.remove('error', 'is-stopped');
progressFill.style.width = '0%';
if (resultRow) resultRow.hidden = true;
if (watchBtn) watchBtn.hidden = true;
if (shareBtn) shareBtn.hidden = true;
if (copyBtn) copyBtn.hidden = true;
if (keyRow) keyRow.hidden = true;
lastKey = null;
body.style.opacity = '';
titleInput.disabled = false;
captionInput.disabled = false;
if (capAdd) capAdd.disabled = false;
if (publicInput) publicInput.disabled = false;
submitBtn.disabled = false;
submitBtn.hidden = false;
submitLabel.textContent = submitLabel.getAttribute('data-idle') || IDLE_LABEL;
showBackup(false);
} else if (state === 'sending') {
posting = true;
status.hidden = false;
status.classList.remove('error', 'is-stopped');
statusLabel.textContent = asArt ? artOffer.busy : editing ? 'Saving…' : BUSY_LABEL;
progressFill.style.width = '35%';
if (cfg.cancel && !asArt) slowTimer = setTimeout(function () {
if (!posting) return;
slow = true;
statusLabel.textContent = 'Still posting \u2014 a slow connection can take a minute.';
submitLabel.textContent = 'Cancel';
submitBtn.disabled = false;
}, SLOW_MS);
body.style.opacity = '0.5';
titleInput.disabled = true;
captionInput.disabled = true;
if (capAdd) capAdd.disabled = true;
if (publicInput) publicInput.disabled = true;
submitBtn.disabled = true;
if (done && !still()) loadPlayer().catch(function () {});
} else if (state === 'success') {
posting = false;
sent = { title: titleInput.value, caption: captionInput.value };
progressFill.style.width = '100%';
statusLabel.textContent = 'Posted!';
submitBtn.hidden = true;
body.style.opacity = '';
} else if (state === 'error') {
posting = false;
status.classList.add('error');
status.classList.toggle('is-stopped', stopped);
stopped = false;
statusLabel.textContent = 'Couldn’t post — try again';
progressFill.style.width = '100%';
body.style.opacity = '';
titleInput.disabled = false;
captionInput.disabled = false;
if (capAdd) capAdd.disabled = false;
if (publicInput) publicInput.disabled = false;
submitBtn.disabled = false;
submitBtn.hidden = false;
submitLabel.textContent = 'Try again';
}
}
function refuse(message) {
status.hidden = false;
status.classList.add('error');
status.classList.remove('is-stopped');
statusLabel.textContent = message;
progressFill.style.width = '100%';
}
function offerBackup(message) {
refuse(message);
if (cfg.backup) showBackup(true);
}
function showBackup(on) {
backingUp = on;
if (on) submitLabel.textContent = 'Save as a file';
if (postIcon) postIcon.toggleAttribute('hidden', on);
if (backupIcon) backupIcon.toggleAttribute('hidden', !on);
}
function result(url, title, opts) {
opts = opts || {};
if (said) { said.hidden = true; said.textContent = ''; }
lastPostUrl = url || null;
lastPostTitle = title || '';
if (resultRow && lastPostUrl) resultRow.hidden = false;
if (watchBtn && lastPostUrl) watchBtn.hidden = false;
if (copyBtn && lastPostUrl && !opts.localOnly && lastPostUrl.charAt(0) !== '#') copyBtn.hidden = false;
if (shareBtn && lastPostUrl && !opts.localOnly && lastPostUrl.charAt(0) !== '#' && navigator.share) shareBtn.hidden = false;
lastKey = (!opts.localOnly && opts.key) || null;
if (keyRow) keyRow.hidden = !lastKey;
if (lastPostUrl && !opts.localOnly && lastPostUrl.charAt(0) !== '#') {
status.hidden = true;
posted(opts.payload || null);
}
}
function posted(payload) {
if (!done || !sheet) return;
var title = (lastPostTitle || '').trim() || titleInput.placeholder || (window.SKRIBL_WORDS || {}).untitled || 'Untitled Skribl';
var caption = (captionInput.value || '').trim();
cardTitle.textContent = title;
cardCaption.textContent = caption;
cardCaption.hidden = !caption;
if (cardMore && window.SkriblCapMore) {
window.SkriblCapMore.attach(cardCaption, cardMore);
if (cardCaption._open) window.SkriblCapMore.toggle(cardCaption);
}
cardMeta.textContent = publicInput && publicInput.checked ? 'In the public gallery' : 'Shared by its link only';
if (cardMedia) {
cardMedia.style.background = previewBg || '';
cardMedia.style.setProperty('--shape', previewRatio.toFixed(4));
}
if (cardPic) { if (previewImg.src) cardPic.src = previewImg.src; else cardPic.removeAttribute('src'); }
var home = window.SKRIBL_HOME || null;
if (homeBtn) {
homeBtn.hidden = !(home && home.url);
if (home && home.url) homeLabel.textContent = 'Back to ' + home.label;
}
var had = document.activeElement, rise = !still();
glide(function () {
sheet.classList.add('is-posted');
done.hidden = false;
if (next) next.hidden = false;
fitCard();
if (rise) sheet.classList.add('is-rising');
});
if (rise) {
void sheet.offsetHeight;
requestAnimationFrame(function () { sheet.classList.remove('is-rising'); });
}
if (!had || had === document.body || !had.getClientRects().length || had.closest('.post-body, #postSubmitBtn')) {
if (watchBtn && !watchBtn.hidden) watchBtn.focus({ preventScroll: true });
}
jump();
var plays = !!(payload && cardTpl && !still());
if (cardMedia) cardMedia.classList.toggle('is-waiting', plays);
if (plays) {
cardTimer = setTimeout(function () { playCard(payload); }, 400);
picTimer = setTimeout(showPic, 1500);
}
}
function showPic() { if (cardMedia) cardMedia.classList.remove('is-waiting'); }
var ROOM_MIN = 160;
function fitCard() {
if (!cardMedia || !sheet || !sheet.classList.contains('is-posted')) return;
if (cardMore && window.SkriblCapMore) window.SkriblCapMore.sync(cardCaption);
cardMedia.style.setProperty('--room', Math.round(innerHeight / 2) + 'px');
var open = cardCaption._open && cardCaption._shut ? cardCaption.getBoundingClientRect().height - cardCaption._shut : 0;
var over = sheet.scrollHeight - sheet.clientHeight - Math.max(0, open);
if (over > 0) {
var h = cardMedia.getBoundingClientRect().height;
cardMedia.style.setProperty('--room', Math.max(ROOM_MIN, Math.floor(h - over)) + 'px');
}
}
addEventListener('resize', function () { if (sheet && !sheet.classList.contains('is-gliding')) fitCard(); });
function unpost() {
clearTimeout(jumpTimer);
clearTimeout(cardTimer);
clearTimeout(picTimer);
if (cardPlayer) { cardPlayer.settle(); cardPlayer = null; }
if (cardBox) cardBox.classList.remove('is-on');
if (!sheet) return;
sheet.classList.remove('is-posted', 'is-rising', 'is-gliding');
sheet.style.height = '';
sheet.style.alignSelf = '';
sheet.style.marginTop = '';
if (done) done.hidden = true;
if (next) next.hidden = true;
}
function still() {
try { return window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; }
}
var DESK = window.matchMedia ? window.matchMedia('(min-width: 641px)') : null;
function holdTop() {
letGo();
if (!sheet || !DESK || !DESK.matches || overlay.hidden) return;
sheet.style.setProperty('--post-top', sheet.offsetTop + 'px');
sheet.classList.add('is-held');
}
function letGo() {
if (!sheet) return;
sheet.classList.remove('is-held');
sheet.style.removeProperty('--post-top');
}
addEventListener('resize', function () {
if (sheet && sheet.classList.contains('is-held') && !sheet.classList.contains('is-gliding')) holdTop();
});
var glideTimer = 0;
function glide(change) {
var from = sheet.getBoundingClientRect().height;
var top = sheet.classList.contains('is-held') ? sheet.offsetTop : null;
if (top != null) { sheet.style.alignSelf = 'flex-start'; sheet.style.marginTop = top + 'px'; letGo(); }
change();
var centre = null, unpin = function () { sheet.style.alignSelf = ''; sheet.style.marginTop = ''; };
if (still() || overlay.hidden || !from) { if (top != null) unpin(); return; }
var to = sheet.getBoundingClientRect().height;
if (top != null) centre = Math.max(0, (overlay.clientHeight - to) / 2);
if (Math.abs(to - from) < 1 && (centre == null || Math.abs(centre - top) < 1)) { if (top != null) unpin(); return; }
sheet.style.height = from + 'px';
void sheet.offsetHeight;
sheet.classList.add('is-gliding');
sheet.style.height = to + 'px';
if (top != null) sheet.style.marginTop = centre + 'px';
clearTimeout(glideTimer);
glideTimer = setTimeout(function () {
sheet.classList.remove('is-gliding');
sheet.style.height = '';
sheet.style.alignSelf = '';
sheet.style.marginTop = '';
}, 420);
}
var JUMP_MS = [200, 80, 100, 240, 80, 130];
var jumpTimer = 0;
function pose(k) { if (jumpImg) jumpImg.style.transform = 'translateX(' + (-k * 100 / 7) + '%)'; }
function jump() {
clearTimeout(jumpTimer);
if (still()) { pose(6); return; }
var k = 0;
pose(0);
(function step() {
jumpTimer = setTimeout(function () { pose(++k); if (k < 6) step(); }, JUMP_MS[k]);
})();
}
var playerComing = null;
function loadPlayer() {
if (window.SkriblInline) return Promise.resolve();
if (playerComing) return playerComing;
function get(el, ready) {
return new Promise(function (ok, fail) {
el.onload = function () { if (ready()) ok(); else fail(); };
el.onerror = fail;
document.head.appendChild(el);
});
}
var css = document.createElement('link');
css.rel = 'stylesheet';
css.href = done.getAttribute('data-player-css');
var js = document.createElement('script');
js.src = done.getAttribute('data-player-js');
playerComing = Promise.all([get(css, function () { return true; }),
get(js, function () { return !!window.SkriblInline; })]);
playerComing.catch(function () { playerComing = null; });
return playerComing;
}
var cardPlayer = null, cardTimer = 0, picTimer = 0;
function playCard(payload) {
loadPlayer().then(function () {
if (!sheet.classList.contains('is-posted')) return;
if (!cardBox) {
cardMedia.appendChild(cardTpl.content.cloneNode(true));
cardBox = $('postCardPlayer');
}
cardBox.classList.add('is-immersive', 'is-bare');
var p = window.SkriblInline.attach(cardBox, payload, { ambient: true });
if (!p) { showPic(); return; }
cardPlayer = p;
var tries = 0;
(function start() {
if (cardPlayer !== p) return;
var st = p.state();
if (!st.loaded) { if (++tries < 200) cardTimer = setTimeout(start, 50); else showPic(); return; }
if (st.kind === 'flip') {
p.setLoop(true);
var was = 0;
(function turn() {
if (cardPlayer !== p) return;
var s = p.state();
if (s.state === 'playing' && s.elapsedMs + 1 < was) { p.setLoop(false); rest(); return; }
was = s.elapsedMs;
cardTimer = setTimeout(turn, 30);
})();
} else {
p.setLoop(false);
p.setRate(Math.max(1, st.totalMs / 3000));
}
p.seek(0);
p.play();
cardBox.classList.add('is-on');
clearTimeout(picTimer);
})();
function rest() {
if (cardPlayer !== p) return;
if (p.state().state === 'playing') { cardTimer = setTimeout(rest, 200); return; }
p.seek(0);
}
}, showPic);
}
function syncSoundMark() {
if (!soundMark) return;
var dot = $('musicTabDot');
var has = !!(dot && !dot.hidden);
soundMark.hidden = !has;
if (!has) return;
var pending = dot.classList.contains('pending');
if (soundDot) soundDot.classList.toggle('pending', pending);
var msg = pending
? 'Your music file is missing — this will post without sound.'
: 'This ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl') + ' has sound.';
soundMark.setAttribute('title', msg);
if (soundText) soundText.textContent = msg;
}
var filled = null, typedUnder = null, typedIn = false;
function fillTitle() {
var N = window.SkriblName;
if (!N) return;
var named = N.get(), v = titleInput.value;
if (typedUnder === named || (v.trim() && v !== filled)) return;
var t = N.isAuto(named) ? '' : named;
titleInput.value = filled = titleInput.maxLength > 0 ? t.slice(0, titleInput.maxLength) : t;
}
titleInput.addEventListener('input', function () {
filled = null;
typedUnder = window.SkriblName ? window.SkriblName.get() : null;
});
var sent = { title: '', caption: '' };
function changed() { if (cfg.changed) cfg.changed(); }
titleInput.addEventListener('input', changed);
captionInput.addEventListener('input', changed);
var capGrip = $('postCaptionGrip'), capHand = false;
var capStill = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
function capFloor() {
var h = captionInput.style.height, tr = captionInput.style.transition;
captionInput.style.transition = 'none';
captionInput.style.height = '';
var f = captionInput.offsetHeight;
captionInput.style.height = h;
void captionInput.offsetHeight;
captionInput.style.transition = tr;
return f;
}
function fitCaption(now) {
if (capHand || !captionInput.offsetParent) return;
var floor = capFloor(), was = captionInput.offsetHeight;
captionInput.style.transition = 'none';
captionInput.style.height = '0px';
var b = captionInput.offsetHeight - captionInput.clientHeight;
var want = Math.max(floor, captionInput.scrollHeight + b);
captionInput.style.height = was + 'px';
void captionInput.offsetHeight;
if (now === true || capStill.matches) {
captionInput.style.height = want + 'px';
void captionInput.offsetHeight;
captionInput.style.transition = '';
if (want > was) capWriting();
return;
}
captionInput.style.transition = '';
captionInput.style.height = want + 'px';
if (want > was) capWriting();
}
var capFollow = 0;
function capOver() { return captionInput.getBoundingClientRect().bottom - foot.getBoundingClientRect().top; }
function capWriting() {
if (!sheet || !pinned() || document.activeElement !== captionInput
|| captionInput.selectionEnd !== captionInput.value.length) return;
cancelAnimationFrame(capFollow);
var until = performance.now() + 400;
(function step() {
var over = capOver();
if (over >= 1) sheet.scrollTop += Math.ceil(over);
if (performance.now() < until) capFollow = requestAnimationFrame(step);
})();
}
function capLetGo() {
if (!sheet || !pinned()) return;
var over = Math.ceil(capOver()), from = sheet.scrollTop, t0 = performance.now();
if (over < 1) return;
cancelAnimationFrame(capFollow);
if (capStill.matches) { sheet.scrollTop = from + over; return; }
(function step(now) {
var k = Math.max(0, Math.min(1, ((now || t0) - t0) / 260));
sheet.scrollTop = from + over * (1 - Math.pow(1 - k, 3));
if (k < 1) capFollow = requestAnimationFrame(step);
})();
}
captionInput.addEventListener('input', fitCaption);
window.addEventListener('resize', function () { if (!overlay.hidden) fitCaption(true); });
if (capGrip) capGrip.addEventListener('pointerdown', function (e) {
if (e.button > 0) return;
e.preventDefault();
var id = e.pointerId, y0 = e.clientY, h0 = captionInput.offsetHeight, floor = capFloor();
var most = Math.max(floor, Math.round((window.visualViewport ? window.visualViewport.height : window.innerHeight) * 0.6));
try { capGrip.setPointerCapture(id); } catch (err) {}
captionInput.style.transition = 'none';
function move(ev) {
if (ev.pointerId !== id) return;
capHand = true;
captionInput.style.height = Math.max(floor, Math.min(most, h0 + ev.clientY - y0)) + 'px';
}
function up(ev) {
if (ev.pointerId !== id) return;
capGrip.removeEventListener('pointermove', move);
capGrip.removeEventListener('pointerup', up);
capGrip.removeEventListener('pointercancel', up);
captionInput.style.transition = '';
capLetGo();
}
capGrip.addEventListener('pointermove', move);
capGrip.addEventListener('pointerup', up);
capGrip.addEventListener('pointercancel', up);
});
if (capGrip) capGrip.addEventListener('click', function (e) { e.preventDefault(); });
var playsRow = $('postPlays'), playsSeg = $('postPlaysSeg'), playsHint = $('postPlaysHint');
function syncPlays() {
if (!playsRow || !cfg.plays) return;
var forever = !!(cfg.plays.forever && cfg.plays.forever()), on = !!cfg.plays.get();
playsSeg.hidden = forever;
playsSeg.querySelectorAll('button').forEach(function (b) {
b.classList.toggle('on', (b.dataset.plays === 'loop') === on);
});
playsHint.textContent = playsHint.getAttribute(forever ? 'data-forever' : on ? 'data-loop' : 'data-once');
}
if (playsSeg) playsSeg.addEventListener('click', function (e) {
var b = e.target.closest('button');
if (!b || !cfg.plays || b.classList.contains('on')) return;
settle([playsHint], function () { cfg.plays.set(b.dataset.plays === 'loop'); syncPlays(); });
changed();
});
var staysLine = $('postBloob'), forRow = $('postItsBloob'), forSeg = $('postItsBloobSeg'), forHint = $('postItsBloobHint');
function keeper() { return cfg.bloob ? cfg.bloob() : null; }
function forSay(who) {
forSeg.querySelectorAll('button').forEach(function (b) { b.classList.toggle('on', b.getAttribute('data-who') === who); });
forHint.textContent = forHint.getAttribute('data-' + who);
}
function syncBloob() {
var B = keeper(), any = !!(B && B.kept());
if (staysLine) staysLine.hidden = !any;
if (forRow) {
forRow.hidden = !any;
if (any) forSay(B.who());
if (any && window.SkriblSegSlider) window.SkriblSegSlider.track(forSeg);
}
sidesShow(any);
if (any && B.goes) setTimeout(function () { B.ready(); }, 600);
}
if (forSeg) forSeg.addEventListener('click', function (e) {
var b = e.target.closest('button[data-who]'), B = keeper();
if (!b || !B || posting || b.classList.contains('on')) return;
settle([forHint], function () { B.choose(b.getAttribute('data-who')); forSay(B.who()); });
});
var tabsTpl = $('postTabsTpl'), two = null;
var nameTpl = $('postNameTpl'), named = null, naming = null;
function nameShow(on) {
if (named) return named.show(on);
if (!on || naming) return;
naming = nameTpl.getAttribute('data-files').split(' ').reduce(function (then, src) {
return then.then(function () { return new Promise(function (ok) { var s = document.createElement('script'); s.src = src; s.onload = s.onerror = ok; document.head.appendChild(s); }); });
}, Promise.resolve()).then(function () {
naming = null;
if (!window.SkriblPostName || !window.SkriblSignedName) return;
named = SkriblPostName.on({ frame: previewFrame, img: previewImg, name: nameTpl.content.firstElementChild.cloneNode(true), keep: keeper, page: cfg.under, field: $('postComes') });
if (!overlay.hidden) syncBloob();
});
}
function sidesShow(on) {
if (nameTpl) return nameShow(on && previewFrame.style.display !== 'none');
var T = window.SkriblPaperTabs;
if (!on || !tabsTpl || !T || previewFrame.style.display === 'none') {
if (two) { sideNow(); two.tabs.hidden = true; }
return;
}
if (!two) {
previewFrame.parentNode.insertBefore(tabsTpl.content.cloneNode(true), previewFrame);
two = { tabs: $('postTabs'), box: document.createElement('div'), up: 0, want: 0, going: false, on: null };
two.box.className = 'post-words';
two.box.hidden = true;
previewFrame.appendChild(two.box);
two.tabs.addEventListener('click', function (e) {
var b = e.target.closest('.mode-side');
if (b) sideTo(b.getAttribute('data-side') === 'bloob' ? 1 : 0);
});
}
sideNow();
two.tabs.hidden = false;
T.cut(two.tabs);
previewFrame.style.setProperty('--post-wide', two.tabs.offsetWidth + 24 + 'px');
var bg = /(\d+)\D+(\d+)\D+(\d+)/.exec(getComputedStyle(previewFrame).backgroundColor) || [0, 246, 242, 234];
bg = [+bg[1], +bg[2], +bg[3]];
two.ink = T.ink(bg);
two.tabs.style.setProperty('--tab-fill', 'rgb(' + bg.join(', ') + ')');
two.tabs.style.setProperty('--tab-ink', two.ink);
}
function sideNow() {
two.want = 0;
if (two.up) sideUp(0);
}
function sideUp(k) {
two.up = k;
window.SkriblPaperTabs.set(two.tabs, k);
previewImg.style.visibility = k ? 'hidden' : '';
two.box.hidden = !k;
if (!k && two.on) { two.on.off(); two.on = null; }
}
function sideWords() {
var B = keeper(), W = window.SkriblBloobWatch, d = B && B.kept();
two.box.hidden = false;
if (W && d) two.on = W.on(two.box, { text: d.text, as: B.written() }, { ink: two.ink });
else { two.box.textContent = d ? d.text : ''; two.box.style.color = two.ink; }
}
function sideTo(k) {
two.want = k;
if (two.going || two.up === k) return;
two.going = true;
var tab = two.tabs.querySelector('[data-side="bloob"]'), slow = setTimeout(function () { tab.setAttribute('aria-busy', 'true'); }, 200);
(k ? keeper().ready() : Promise.resolve()).then(function () {
clearTimeout(slow);
tab.removeAttribute('aria-busy');
if (two.want !== k || overlay.hidden) { two.going = false; if (two.want !== two.up && !overlay.hidden) sideTo(two.want); return; }
if (k) sideWords();
previewImg.style.visibility = '';
window.SkriblPaperTabs.glide({ tabs: two.tabs, frame: previewFrame, sides: [previewImg, two.box], still: still() }, two.up, k, function () {
two.going = false;
sideUp(k);
if (two.want !== k) sideTo(two.want);
});
});
}
function open() {
setState('idle');
if (cfg.onOpen) cfg.onOpen();
syncSoundMark();
syncPublicSub();
syncPlays();
unfoldGalleryCaption(false);
if (window.SkriblRecoveryKey) window.SkriblRecoveryKey.warnIfVolatile(sheet);
fillTitle();
updateCharCount();
foldCaption();
syncWrap();
var preview = cfg.preview ? cfg.preview() : null;
previewBg = preview ? preview.bg || null : null;
previewRatio = (preview && preview.ratio) || 1.6;
if (jumpImg && !jumpImg.getAttribute('src')) jumpImg.src = jumpImg.getAttribute('data-src');
if (preview && preview.src) {
previewImg.src = preview.src;
if (previewFrame) {
previewFrame.style.aspectRatio = (preview.ratio || 1.6).toFixed(4);
previewFrame.style.setProperty('--post-ratio', (preview.ratio || 1.6).toFixed(4));
previewFrame.style.background = preview.bg || '#0d0f14';
previewFrame.style.display = '';
}
} else if (previewFrame) {
previewFrame.style.display = 'none';
}
clearTimeout(closeTimer);
overlay.hidden = false;
sheet.scrollTop = 0;
syncBloob();
keepBar();
capHand = false; captionInput.style.height = ''; fitCaption(true);
footEdge();
holdTop();
requestAnimationFrame(function () {
overlay.classList.add('open');
applyKeyboardInset();
footEdge();
if (window.SkriblModal) window.SkriblModal.open(sheet || overlay, cfg.opener || null);
});
}
function keepBar() {
var cs = getComputedStyle(sheet), side = parseFloat(cs.paddingLeft) || 0;
var bar = sheet.offsetWidth - sheet.clientWidth - (parseFloat(cs.borderLeftWidth) || 0) - (parseFloat(cs.borderRightWidth) || 0);
sheet.style.setProperty('--post-bar', Math.max(0, Math.min(side, bar)) + 'px');
}
function close() {
if (rewrapping && cfg.rewrapClosed) { rewrapping = false; cfg.rewrapClosed(); }
if (window.SkriblModal) window.SkriblModal.close(sheet || overlay);
overlay.classList.remove('open');
clearTimeout(jumpTimer);
clearTimeout(cardTimer);
clearTimeout(picTimer);
if (cardPlayer) cardPlayer.pause();
if (sheet) sheet.style.maxHeight = '';
overlay.style.top = ''; overlay.style.bottom = ''; overlay.style.height = '';
closeTimer = setTimeout(function () { overlay.hidden = true; letGo(); }, 350);
}
function applyKeyboardInset() {
var S = window.SkriblSheetSwipe;
if (S && S.overKeys) S.overKeys(overlay, sheet);
}
captionInput.addEventListener('input', updateCharCount);
if (cfg.submit) submitBtn.addEventListener('click', function () {
if (posting) { if (slow && cfg.cancel) { submitBtn.disabled = true; cfg.cancel(); } return; }
if (backingUp) { close(); cfg.backup(); return; }
cfg.submit();
});
if (shareBtn) shareBtn.addEventListener('click', async function () {
if (!lastPostUrl || !navigator.share) return;
var abs = new URL(lastPostUrl, location.href).href;
var title = lastPostTitle || 'My ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl');
try { await navigator.share({ title: title, url: abs }); tell(''); }
catch (e) { if (!e || e.name !== 'AbortError') tell('Sharing didn’t work. Here’s the link: ' + abs); }
});
var said = $('postSaid'), copiedT = 0, copiedBtn = null;
function tell(words) {
if (said && (said.textContent || words)) settle([said], function () { said.textContent = words; said.hidden = !words; });
}
function copied(btn) {
function back() { if (copiedBtn) { copiedBtn.w.textContent = copiedBtn.name; copiedBtn.b.style.minWidth = ''; } copiedBtn = null; }
clearTimeout(copiedT);
back();
var w = btn.querySelector('span') || btn;
copiedBtn = { b: btn, w: w, name: w.textContent };
btn.style.minWidth = btn.offsetWidth + 'px';
w.textContent = 'Copied';
copiedT = setTimeout(back, 2000);
tell('');
}
if (keyBtn) keyBtn.addEventListener('click', function () {
if (!lastKey) return;
var R = window.SkriblRecoveryKey;
var done = R && R.copy ? R.copy(lastKey)
: navigator.clipboard.writeText(lastKey).then(function () { return true; }, function () { return false; });
done.then(function (ok) { if (ok) copied(keyBtn); else tell('Couldn’t copy. The Library has it under Copy key.'); });
});
function syncPublicSub() {
if (publicInput && publicSub) publicSub.textContent = publicInput.checked ? publicSub.dataset.on : publicSub.dataset.off;
}
if (publicInput) publicInput.addEventListener('change', syncPublicSub);
var galleryCaption = cfg.compose && publicInput ? $('postCaptionField') : null;
var EASE = 'cubic-bezier(0.4, 0, 0.2, 1)';
function unfoldGalleryCaption(glide) {
var f = galleryCaption;
if (!f) return;
var want = publicInput.checked;
var cs = f.hidden ? null : getComputedStyle(f);
var fromH = cs ? f.getBoundingClientRect().height : 0, fromO = cs ? +cs.opacity : 0;
if (f.__fold) { f.__fold.cancel(); f.__fold = null; }
var still = !glide || !f.animate || capStill.matches;
if (want) {
f.hidden = false;
fitCaption(true);
if (still) return;
var h = f.offsetHeight;
if (Math.abs(h - fromH) < 1) return;
f.style.overflow = 'hidden';
var a = f.animate([{ height: fromH + 'px', opacity: fromO, marginTop: (fromH ? 0 : -10) + 'px' },
{ height: h + 'px', opacity: 1, marginTop: '0px' }],
{ duration: 260, easing: EASE });
f.__fold = a;
a.onfinish = a.oncancel = function () { f.style.overflow = ''; if (f.__fold === a) f.__fold = null; };
} else {
if (f.hidden) return;
if (still) { f.hidden = true; return; }
f.style.overflow = 'hidden';
var b = f.animate([{ height: fromH + 'px', opacity: fromO, marginTop: '0px' },
{ height: '0px', opacity: 0, marginTop: '-10px' }],
{ duration: 200, easing: EASE, fill: 'forwards' });
f.__fold = b;
b.oncancel = function () { f.style.overflow = ''; if (f.__fold === b) f.__fold = null; };
b.onfinish = function () { f.hidden = true; b.cancel(); };
}
}
if (galleryCaption) publicInput.addEventListener('change', function () { unfoldGalleryCaption(true); });
function foldCaption() {
if (!capAdd || !capField) return;
var open = !!(captionInput.value || '').trim();
if (capField.__fold) { capField.__fold.cancel(); capField.__fold = null; }
capAdd.hidden = open;
capField.hidden = !open;
}
function unfoldCaption() {
var f = capField, still = !f.animate || capStill.matches;
var fromH = capAdd.getBoundingClientRect().height;
capAdd.hidden = true;
f.hidden = false;
fitCaption(true);
captionInput.focus({ preventScroll: true });
function show() { f.scrollIntoView({ block: 'nearest', behavior: still ? 'auto' : 'smooth' }); }
if (still) { show(); return; }
var h = f.offsetHeight;
f.style.overflow = 'hidden';
var a = f.animate([{ height: fromH + 'px', opacity: 0 }, { height: h + 'px', opacity: 1 }],
{ duration: 260, easing: EASE });
f.__fold = a;
a.onfinish = function () { f.style.overflow = ''; if (f.__fold === a) f.__fold = null; show(); };
a.oncancel = function () { f.style.overflow = ''; if (f.__fold === a) f.__fold = null; };
}
if (capAdd && capField) capAdd.addEventListener('click', unfoldCaption);
if (copyBtn) copyBtn.addEventListener('click', async function () {
if (!lastPostUrl) return;
var abs = new URL(lastPostUrl, location.href).href;
try { await navigator.clipboard.writeText(abs); copied(copyBtn); }
catch (e) { tell('Here’s the link to copy: ' + abs); }
});
if (watchBtn) watchBtn.addEventListener('click', function () {
if (!lastPostUrl) return;
if (lastPostUrl.charAt(0) === '#') {
location.hash = lastPostUrl;
location.reload();
} else if ((window.SKRIBL_PLAYER_TARGET || '_blank') === '_self'
|| document.documentElement.hasAttribute('data-skribl-app')) {
location.href = lastPostUrl;
} else {
window.open(lastPostUrl, '_blank', 'noopener');
}
});
if (closeBtn) closeBtn.addEventListener('click', close);
if (anotherBtn) anotherBtn.addEventListener('click', function () {
close();
if (cfg.another) cfg.another();
});
if (homeBtn) homeBtn.addEventListener('click', function () {
var home = window.SKRIBL_HOME;
if (home && home.url) location.href = home.url;
});
if (window.visualViewport) {
window.visualViewport.addEventListener('resize', applyKeyboardInset);
window.visualViewport.addEventListener('scroll', applyKeyboardInset);
}
titleInput.addEventListener('focus', function () { setTimeout(applyKeyboardInset, 100); });
captionInput.addEventListener('focus', function () { setTimeout(applyKeyboardInset, 100); });
overlay.addEventListener('click', function (e) {
if (posting) return;
var path = e.composedPath();
for (var i = 0; i < path.length; i++) if (path[i].classList && path[i].classList.contains('menu-sheet')) return;
close();
});
document.addEventListener('keydown', function (e) {
if (e.key === 'Escape' && !overlay.hidden && !posting) close();
});
var wrapRow = $('postWrap'), wrapScrub = $('postWrapScrub'), wrapRange = $('postWrapRange'),
wrapBack = $('postWrapBack'), wrapOn = $('postWrapOn'), wrapPages = $('postWrapPages'),
wrapHint = $('postWrapHint'), wrapFrame = 0,
wrapMode = $('postWrapMode'), wrapPaper = $('postWrapPaper'), wrapSee = $('postWrapSee'),
wrapSeeN = $('postWrapSeeN'), wrapOff = $('postWrapOff'), wrapBefore = $('postWrapBefore'),
WP = window.SkriblWrapPaper,
wrapPlus = $('postWrapPlus'), wrapFresh = $('postWrapFresh'), wrapNewGroup = $('postWrapNewGroup'),
wrapMineGroup = $('postWrapMineGroup'), wrapMine = $('postWrapMine'), wrapActs = $('postWrapActs'),
wrapDraw = $('postWrapDraw'), wrapSave = $('postWrapSave'), wrapDel = $('postWrapDel'),
wrapTune = $('postWrapTune'), tuneAdd = $('postTuneAdd'), tuneCard = $('postTuneCard'),
tuneName = $('postTuneName'), tuneMeta = $('postTuneMeta'), tuneChange = $('postTuneChange'),
tuneX = $('postTuneX'),
fadeRow = $('postWrapFadeRow'), fadeIn = $('postWrapFade'), fadeN = $('postWrapFadeN'),
DP = window.SkriblDrawPaper;
function fill(r) {
if (!r) return;
var lo = +r.min || 0, hi = +r.max || 100;
r.style.setProperty('--slider-fill', (hi > lo ? (+r.value - lo) / (hi - lo) * 100 : 0) + '%');
}
function wrapRepaint() {
if (wrapFrame) return;
wrapFrame = requestAnimationFrame(function () {
wrapFrame = 0;
var p = cfg.preview ? cfg.preview() : null;
if (p && p.src) previewImg.src = p.src;
});
}
function wrapChoose(i, quiet) {
var W = cfg.wrap, k = W.kind(), n = W.steps();
i = Math.max(k === 'page' ? 0 : 1, Math.min(k === 'page' ? n - 1 : n, i | 0));
W.set(i);
if (k === 'moment') {
wrapRange.value = String(i);
fill(wrapRange);
wrapBack.disabled = i <= 1;
wrapOn.disabled = i >= n;
} else {
Array.prototype.forEach.call(wrapPages.children, function (b, j) { b.setAttribute('aria-pressed', j === i ? 'true' : 'false'); });
}
if (!paperOn()) say(W.say(i));
if (!quiet) wrapRepaint();
}
function paperOn() { return !!(WP && wrapPaper && !wrapPaper.hidden); }
function wrapMany() { return cfg.wrap.steps() > 1; }
function paperSay() {
var st = WP.state();
if (!st.name) return 'Pick a paper.';
return st.label + '. ' + (st.see ? 'Your drawing shows through at ' + st.see + '%.' : 'Solid: nothing shows until Play.')
+ (st.before === 'draws' ? ' It draws itself in about 4 seconds as it comes into view.' : '')
+ (st.draws === false ? (st.photo ? ' A photo alone has no lines to draw, so it stays still.'
: ' Only a picture of this paper was kept, so it can\u2019t draw itself.') : '')
+ (st.name === 'new' ? ' Save it to wrap other drawings with it.' : '');
}
function wrapParts() {
return Array.prototype.filter.call(wrapRow.children, function (c) {
return c !== wrapMode && !c.classList.contains('post-field-label');
});
}
function paperShow() { settle(wrapParts(), paperShowNow); }
function say(words) { settle([wrapHint], function () { wrapHint.textContent = words; }); }
function paperShowNow() {
var st = WP ? WP.state() : { name: null, see: 0 };
var paper = !!st.name;
if (wrapMode) Array.prototype.forEach.call(wrapMode.querySelectorAll('button'), function (b) {
b.classList.toggle('on', (b.dataset.mode === 'paper') === paper);
});
wrapPaper.hidden = !paper;
var k = cfg.wrap && cfg.wrap.kind ? cfg.wrap.kind() : null, many = k && wrapMany();
wrapScrub.hidden = paper || k !== 'moment' || !many;
wrapPages.hidden = paper || k !== 'page' || !many;
shelfShow();
Array.prototype.forEach.call(wrapPaper.querySelectorAll('.post-wrap-tile[data-paper]'), function (b) {
b.setAttribute('aria-pressed', b.dataset.paper === st.name ? 'true' : 'false');
});
if (wrapActs) {
wrapActs.hidden = !paper;
wrapDraw.hidden = !canDraw();
wrapSave.hidden = st.name !== 'new';
if (wrapDel) wrapDel.hidden = !mineChosen(st);
}
wrapSee.value = String(st.see);
fill(wrapSee);
wrapSeeN.textContent = st.see + '%';
if (wrapOff) Array.prototype.forEach.call(wrapOff.querySelectorAll('button'), function (b) {
b.classList.toggle('on', b.dataset.off === (st.off || 'peel'));
});
if (wrapBefore) Array.prototype.forEach.call(wrapBefore.querySelectorAll('button'), function (b) {
b.classList.toggle('on', b.dataset.before === (st.before || 'still'));
if (b.dataset.before === 'draws') b.disabled = st.draws === false;
});
tuneShow(st);
fadeShow(st);
if (paper) wrapHint.textContent = paperSay();
else if (k) wrapHint.textContent = cfg.wrap.say(cfg.wrap.at());
}
function paperPick(name) {
(WP.pick || WP.choose)(name).then(function () { paperShow(); wrapRepaint(); });
paperShow();
}
function canDraw() { return !!(DP && DP.can() && cfg.under); }
function shelfShow() {
if (!wrapMine || !WP.list) return;
var l = WP.list();
wrapNewGroup.hidden = !canDraw() && !l.fresh;
wrapPlus.hidden = !canDraw();
wrapFresh.hidden = !l.fresh;
if (l.fresh && wrapFresh.firstChild.getAttribute('src') !== l.fresh) wrapFresh.firstChild.src = l.fresh;
var have = Array.prototype.map.call(wrapMine.children, function (b) { return b.dataset.paper; }).join(',');
var want = l.mine.map(function (m) { return 'mine:' + m.id; }).join(',');
if (have !== want) {
wrapMine.textContent = '';
l.mine.forEach(function (m, i) {
var b = document.createElement('button'), im = document.createElement('img');
b.type = 'button'; b.className = 'post-wrap-tile';
b.dataset.paper = 'mine:' + m.id;
b.setAttribute('aria-pressed', 'false');
b.setAttribute('aria-label', 'Your paper ' + (i + 1));
im.alt = ''; im.decoding = 'async'; im.src = m.thumb;
b.appendChild(im);
wrapMine.appendChild(b);
});
}
wrapMineGroup.hidden = !l.mine.length;
}
function mineChosen(st) { return !!(st.name && st.name.indexOf('mine:') === 0); }
var delArmed = false, delT = 0;
function delOutside(e) { if (!wrapDel.contains(e.target)) delDisarm(); }
function delDisarm() {
if (!delArmed) return;
delArmed = false;
clearTimeout(delT);
document.removeEventListener('pointerdown', delOutside, true);
wrapDel.classList.remove('armed');
wrapDel.setAttribute('aria-label', 'Delete this paper');
if (paperOn()) say(paperSay());
}
function delPaper() {
var st = WP.state();
if (!mineChosen(st)) return;
if (!delArmed) {
delArmed = true;
wrapDel.classList.add('armed');
wrapDel.setAttribute('aria-label', 'Tap again to delete this paper');
say('Tap Delete again to delete this paper.');
delT = setTimeout(delDisarm, 20000);
document.addEventListener('pointerdown', delOutside, true);
return;
}
delDisarm();
var had = document.activeElement === wrapDel;
wrapDel.disabled = true;
WP.remove(st.name.slice(5)).then(function (why) {
wrapDel.disabled = false;
if (why) {
say(why);
if (had) wrapDel.focus();
return;
}
var back = (WP.pick || WP.choose)('confetti');
paperShow();
say('Deleted. Anything you posted in it keeps its paper.');
back.then(function (ok) { if (!ok) paperShow(); wrapRepaint(); changed(); });
var tile = wrapPaper.querySelector('.post-wrap-tile[data-paper="confetti"]');
if (had && tile) tile.focus();
});
}
function drawPaper(from) {
if (!canDraw()) return;
DP.open({ under: cfg.under(), from: from, done: function (r) {
WP.fresh(r).then(function () { paperShow(); wrapRepaint(); changed(); });
} });
}
function mss(s) { s = Math.max(0, Math.round(s)); return Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2); }
function tuneShow(st) {
if (!wrapTune) return;
var t = st.tune, can = !!(DP && DP.canTune && DP.canTune());
wrapTune.hidden = !st.name || !(t || can);
tuneAdd.hidden = !!t || !can;
tuneCard.hidden = !t;
if (!t) return;
tuneName.textContent = t.name || 'Your tune';
tuneMeta.textContent = t.of - t.seconds >= 0.5 ? mss(t.seconds) + ' of ' + mss(t.of) : mss(t.seconds);
tuneChange.hidden = !can;
}
function fadeSay(ms) { return (ms / 1000).toFixed(1); }
function fadeShow(st) {
if (!fadeRow) return;
fadeRow.hidden = !st.tune;
var v = fadeSay(typeof st.fade === 'number' ? st.fade : 1800);
fadeIn.value = v;
fill(fadeIn);
fadeN.textContent = v + 's';
fadeIn.setAttribute('aria-valuetext', v + ' seconds');
}
function tunePick(from) {
if (!DP || !DP.tune) return;
DP.tune({ from: from, done: function (t) {
if (!WP.setTune(t)) return null;
paperShow();
changed();
return tuneChange;
} });
}
function syncWrap() {
if (!wrapRow) return;
var W = cfg.wrap, k = W && W.kind ? W.kind() : null;
wrapRow.hidden = !k;
if (!k) return;
var n = W.steps(), at = W.at();
wrapScrub.hidden = k !== 'moment' || n < 2;
wrapPages.hidden = k !== 'page' || n < 2;
if (k === 'moment') {
wrapRange.max = String(n);
wrapRange.value = String(at);
} else {
wrapPages.textContent = '';
for (var i = 0; i < n; i++) {
var b = document.createElement('button'), c = document.createElement('canvas');
b.type = 'button'; b.className = 'post-wrap-page';
b.setAttribute('aria-label', 'Page ' + (i + 1));
b.dataset.page = String(i);
b.appendChild(c);
W.tile(i, c);
wrapPages.appendChild(b);
}
}
wrapChoose(at, true);
if (wrapMode) { wrapMode.hidden = !WP; paperShow(); }
if (WP && WP.shelf) WP.shelf().then(function () { paperShow(); });
if (k === 'page' && wrapPages.children[at]) {
var chosen = wrapPages.children[at];
requestAnimationFrame(function () {
wrapPages.scrollLeft = Math.max(0, chosen.offsetLeft - (wrapPages.clientWidth - chosen.offsetWidth) / 2);
});
}
}
if (wrapRow) {
wrapRow.addEventListener('input', changed);
wrapRow.addEventListener('click', changed);
wrapRange.addEventListener('input', function () { wrapChoose(+wrapRange.value); });
wrapBack.addEventListener('click', function () { wrapChoose(cfg.wrap.at() - 1); });
wrapOn.addEventListener('click', function () { wrapChoose(cfg.wrap.at() + 1); });
wrapPages.addEventListener('click', function (e) {
var b = e.target.closest ? e.target.closest('.post-wrap-page') : null;
if (b) wrapChoose(+b.dataset.page);
});
if (wrapMode && WP) {
wrapMode.addEventListener('click', function (e) {
var b = e.target.closest ? e.target.closest('button') : null;
if (!b) return;
if (b.dataset.mode === 'paper') { if (!WP.state().name) paperPick('confetti'); }
else { WP.none(); paperShow(); wrapRepaint(); }
});
wrapPaper.addEventListener('click', function (e) {
var b = e.target.closest ? e.target.closest('.post-wrap-tile[data-paper]') : null;
if (b) paperPick(b.dataset.paper);
});
if (wrapPlus) wrapPlus.addEventListener('click', function () { drawPaper(null); });
if (wrapDraw) wrapDraw.addEventListener('click', function () { drawPaper(WP.drawing()); });
if (wrapDel && WP.remove) {
wrapDel.addEventListener('click', delPaper);
wrapDel.addEventListener('focusout', delDisarm);
}
if (wrapSave) wrapSave.addEventListener('click', function () {
wrapSave.disabled = true;
WP.save().then(function (why) {
wrapSave.disabled = false;
paperShow();
say(why || paperSay());
changed();
});
});
wrapSee.addEventListener('input', function () {
WP.see(wrapSee.value);
fill(wrapSee);
wrapSeeN.textContent = WP.state().see + '%';
say(paperSay());
wrapRepaint();
});
if (fadeIn && WP.fade) fadeIn.addEventListener('input', function () {
WP.fade(Math.round(+fadeIn.value * 10) * 100);
fadeShow(WP.state());
});
if (wrapOff && WP.off) wrapOff.addEventListener('click', function (e) {
var b = e.target.closest ? e.target.closest('button[data-off]') : null;
if (b) { WP.off(b.dataset.off); paperShow(); }
});
if (wrapBefore && WP.before) wrapBefore.addEventListener('click', function (e) {
var b = e.target.closest ? e.target.closest('button[data-before]') : null;
if (b && !b.disabled) { WP.before(b.dataset.before); paperShow(); }
});
if (tuneAdd && WP.setTune) {
tuneAdd.addEventListener('click', function () { tunePick(null); });
tuneChange.addEventListener('click', function () { tunePick(WP.tune()); });
tuneX.addEventListener('click', function () {
WP.setTune(null);
paperShow();
if (!tuneAdd.hidden) tuneAdd.focus();
});
if (WP.onTune) WP.onTune(function () { paperShow(); });
}
}
}
var rewrapping = false;
function rewrap(title) {
rewrapping = true;
if (sheet) sheet.classList.add('is-rewrap');
var headWords = sheet ? sheet.querySelector('.export-head .post-head-words') : null;
if (headWords) headWords.textContent = 'Wrap it again';
var sub = $('postSub');
if (sub) sub.textContent = (title ? title + ' \u00b7 ' : '') + 'Only the wrap changes.';
submitLabel.setAttribute('data-idle', 'Save the wrap');
submitLabel.textContent = 'Save the wrap';
open();
if (postIcon) postIcon.setAttribute('hidden', '');
}
var editing = false;
function edit(o) {
editing = true;
o = o || {};
if (sheet) sheet.classList.add('is-edit');
if (headEl) headEl.textContent = 'Save your changes';
var sub = $('postSub');
if (sub) sub.textContent = 'Its link stays the same.';
if (typeof o.title === 'string') titleInput.value = o.title;
if (typeof o.caption === 'string' && captionInput) captionInput.value = o.caption;
var tick = $('postPublicInput'), tickRow = tick && tick.closest ? tick.closest('.post-check') : null;
if (tickRow) tickRow.hidden = true;
submitLabel.setAttribute('data-idle', 'Save changes');
if (!posting) submitLabel.textContent = 'Save changes';
if (postIcon) postIcon.innerHTML = CHECK;
var pb = document.getElementById('postBtn'), pl = pb && pb.querySelector('.btn-label'), pi = pb && pb.querySelector('svg');
if (pl) pl.textContent = 'Save';
if (pb) pb.title = 'Save your changes';
if (pi) pi.outerHTML = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6"'
+ ' stroke-linecap="round" stroke-linejoin="round">' + CHECK + '</svg>';
}
function rewrapSaving(on, why) {
submitBtn.disabled = !!on;
submitLabel.textContent = on ? 'Saving the wrap\u2026' : 'Save the wrap';
if (why) refuse(why);
else { status.hidden = true; status.classList.remove('error', 'is-stopped'); }
}
var asPill = $('postAs');
var asArt = false, artOffer = null;
var subLine = $('postSub');
var titleField = titleInput && titleInput.closest ? titleInput.closest('.post-field') : null;
var fieldsBox = sheet ? sheet.querySelector('.post-fields') : null;
var asWas = null;
var PALETTE = '<path d="M12 3.2a8.8 8.8 0 1 0 0 17.6c1.5 0 2.1-.9 2.1-1.9 0-1.2-1.1-1.6-1.1-2.7 0-1 .8-1.6 1.9-1.6h2.4'
+ 'a3.9 3.9 0 0 0 3.9-3.9C21.2 6.6 17.2 3.2 12 3.2z"/><circle cx="7.6" cy="11.1" r="1.2"/>'
+ '<circle cx="9.9" cy="7.4" r="1.2"/><circle cx="14.2" cy="7.2" r="1.2"/>';
var PLANE = postIcon ? postIcon.innerHTML : '';
var CHECK = '<path d="M5 12.5l4.5 4.5L19 7.5"/>';
var headEl = sheet ? sheet.querySelector('.export-head .post-head-words') : null, headWas = null;
function tall(el) {
if (!el.getClientRects().length) return 0;
var k = sheet.offsetWidth ? sheet.getBoundingClientRect().width / sheet.offsetWidth : 1;
return el.getBoundingClientRect().height / (k || 1);
}
function settle(parts, change) {
parts = parts.filter(Boolean);
var held = sheet.classList.contains('is-held');
var s0 = held ? tall(sheet) : 0;
if (sheet._settle) { var sa0 = sheet._settle; sheet._settle = null; sa0.cancel(); }
var was = parts.map(function (el) {
var a = el._settle, w = { h: tall(el), o: el.getClientRects().length ? +getComputedStyle(el).opacity : 0 };
w.comes = !w.h || !!(a && a._fold);
if (a) { el._settle = null; a.cancel(); }
return w;
});
change();
if (still() || overlay.hidden || !sheet.getClientRects().length) return;
var s1 = held ? tall(sheet) : 0;
parts.forEach(function (el, i) {
var going = el.hidden, h0 = was[i].h, fold = was[i].comes || going;
if (going) { if (!h0) return; el.hidden = false; }
var full = tall(el), h1 = going ? 0 : full;
if (!full || (Math.abs(h1 - h0) < 0.5 && !fold)) { el.hidden = going; return; }
var k0 = { height: h0 + 'px' }, k1 = { height: h1 + 'px' };
if (fold) {
var p = el.parentElement, cs = p ? getComputedStyle(p) : null;
var gap = cs && /flex|grid/.test(cs.display) ? parseFloat(cs.rowGap) || 0 : 0;
var next = el.nextElementSibling, prev = el.previousElementSibling;
while (next && !next.getClientRects().length) next = next.nextElementSibling;
while (prev && !prev.getClientRects().length) prev = prev.previousElementSibling;
var side = next ? 'marginBottom' : 'marginTop';
if (!next && !prev) gap = 0;
var own = getComputedStyle(el), px = function (k) { return parseFloat(own[k]) || 0; };
var mt = px('marginTop'), mb = px('marginBottom'), lines = px('borderTopWidth') + px('borderBottomWidth');
var pads = ['paddingTop', 'paddingBottom'].map(function (k) { return [k, px(k)]; });
var ref = Math.max(full, h0);
[[k0, h0], [k1, h1]].forEach(function (kh) {
var f = kh[1] / ref;
kh[0].marginTop = mt * f + 'px';
kh[0].marginBottom = mb * f + 'px';
kh[0][side] = (side === 'marginTop' ? mt : mb) * f - (gap + lines) * (1 - f) + 'px';
pads.forEach(function (e) { kh[0][e[0]] = e[1] * f + 'px'; });
});
k0.opacity = was[i].o;
k1.opacity = going ? 0 : 1;
}
el.style.overflow = 'hidden';
el.style.boxSizing = 'border-box';
var a = el.animate([k0, k1], { duration: 380, easing: 'cubic-bezier(0.2, 0.7, 0.2, 1)', fill: 'forwards' });
a._fold = fold;
el._settle = a;
a.onfinish = function () {
if (el._settle !== a) return;
el._settle = null;
el.hidden = going;
a.cancel();
};
a.oncancel = function () { if (!el._settle) { el.style.overflow = ''; el.style.boxSizing = ''; } };
});
if (!held || Math.abs(s1 - s0) < 0.5) return;
sheet.classList.add('is-settling');
var sa = sheet.animate([{ height: s0 + 'px' }, { height: s1 + 'px' }],
{ duration: 380, easing: 'cubic-bezier(0.2, 0.7, 0.2, 1)', fill: 'forwards' });
sheet._settle = sa;
sa.onfinish = function () { if (sheet._settle !== sa) return; sheet._settle = null; sa.cancel(); };
sa.oncancel = function () { if (!sheet._settle) sheet.classList.remove('is-settling'); };
}
function asChoose(art) {
asArt = !!(art && artOffer);
Array.prototype.forEach.call(asPill.querySelectorAll('button'), function (b) {
b.classList.toggle('on', (b.getAttribute('data-as') === 'art') === asArt);
});
var boxTo = asArt ? false : asWas.fields;
settle([subLine, fieldsBox && fieldsBox.hidden !== boxTo ? fieldsBox : titleField], function () {
if (subLine) subLine.textContent = asArt ? artOffer.line : (artOffer && artOffer.postLine) || asWas.line;
if (titleField) titleField.hidden = !asArt;
if (fieldsBox) fieldsBox.hidden = boxTo;
});
titleInput.placeholder = asArt ? artOffer.untitled : asWas.hint;
var word = asArt ? artOffer.button : asWas.idle;
submitLabel.setAttribute('data-idle', word);
if (!posting) submitLabel.textContent = word;
if (postIcon) postIcon.innerHTML = asArt ? (artOffer.only ? CHECK : PALETTE) : PLANE;
}
function offerArt(o) {
if (!asPill) return false;
if (!o || (o.start !== 'art' && o.start !== 'post')) {
if (artOffer) asChoose(false);
artOffer = null;
asPill.hidden = true;
sheet.classList.remove('has-as');
if (headEl && headWas !== null) { headEl.textContent = headWas; headWas = null; }
return false;
}
if (!asWas) {
asWas = { line: subLine ? subLine.textContent : '', hint: titleInput.placeholder,
fields: fieldsBox ? fieldsBox.hidden : false,
idle: submitLabel.getAttribute('data-idle') || IDLE_LABEL };
if (fieldsBox && titleField && fieldsBox.firstElementChild !== titleField) fieldsBox.insertBefore(titleField, fieldsBox.firstElementChild);
}
var fresh = !artOffer;
artOffer = { button: o.button || 'Post as art', line: o.line || '', busy: o.busy || 'Posting…',
untitled: o.untitled || 'Untitled', postLine: o.post_line || '', only: o.only === true };
if (artOffer.only) {
asPill.hidden = true;
sheet.classList.remove('has-as');
if (headEl) {
if (headWas === null) headWas = headEl.textContent;
headEl.textContent = o.head || headWas;
}
if (fresh && typeof o.title === 'string' && !typedIn) titleInput.value = o.title;
if (fresh || !posting) asChoose(true);
return true;
}
if (headEl && headWas !== null) { headEl.textContent = headWas; headWas = null; }
var bs = asPill.querySelectorAll('button');
if (o.art) { bs[0].textContent = o.art; bs[0].setAttribute('data-bold', o.art); }
if (o.post) { bs[1].textContent = o.post; bs[1].setAttribute('data-bold', o.post); }
asPill.hidden = false;
sheet.classList.add('has-as');
if (fresh || !posting) asChoose(o.start === 'art');
if (window.SkriblSegSlider) window.SkriblSegSlider.track(asPill);
return true;
}
if (asPill) asPill.addEventListener('click', function (e) {
var b = e.target.closest ? e.target.closest('button[data-as]') : null;
if (!b || posting || !artOffer) return;
asChoose(b.getAttribute('data-as') === 'art');
});
if (sheet && window.SkriblSheetSwipe) {
window.SkriblSheetSwipe.attach(sheet, { handle: sheet.querySelector('.menu-handle'),
close: close, canClose: function () { return !posting; } });
}
function straight() {
return !!(cfg.compose && cfg.submit && window.SkriblCompose && window.SkriblCompose.straight
&& window.SkriblCompose.straight() && !window.SKRIBL_PAPER && !window.SKRIBL_TUNE && !artOffer);
}
function press() {
if (straight()) { cfg.submit(); return; }
open();
}
function paperSaid(st) {
if (!st || !st.name) return '';
if (st.photo) return 'a photo';
if (st.name === 'new') return 'the one you drew';
if (st.name === 'yours' || st.name.indexOf('mine:') === 0) return 'one of yours';
return st.label || 'a paper';
}
function lines() {
var W = cfg.wrap, k = wrapRow && W && W.kind ? W.kind() : null;
var st = WP && WP.state ? WP.state() : null;
return {
start: cfg.start ? cfg.start() || null : null,
before: !k ? null : st && st.name ? 'wrapping paper' : W.line ? W.line(W.at()) || null : null,
paper: !k || !WP ? null : paperSaid(st)
};
}
function onPaper() {
var b = wrapMode && wrapMode.querySelector('[data-mode="paper"]');
if (b && !b.classList.contains('on') && !b.disabled && !(wrapRow && wrapRow.hidden)) b.click();
}
function onWords() {
requestAnimationFrame(function () { requestAnimationFrame(function () {
if (overlay.hidden || !forRow || forRow.hidden) return;
forRow.scrollIntoView({ block: 'nearest' });
var b = forSeg.querySelector('button.on');
if (b) b.focus({ preventScroll: true });
}); });
}
var handle = {
open: open,
press: press,
straight: straight,
lines: lines,
onPaper: onPaper,
onWords: onWords,
close: close,
setState: setState,
refuse: refuse,
offerBackup: offerBackup,
result: result,
offerArt: offerArt,
art: function () { return asArt ? { title: (titleInput.value || '').trim() } : null; },
isOpen: function () { return !overlay.hidden; },
words: function () {
var t = filled === null ? titleInput.value : '', c = captionInput.value, o = {};
if (t.trim() && t !== sent.title) o.title = t;
if (c.trim() && c !== sent.caption) o.caption = c;
return o.title || o.caption ? o : null;
},
typed: function (o) {
if (!o || typeof o !== 'object') return;
if (typeof o.title === 'string') {
titleInput.value = o.title;
filled = null;
typedIn = true;
typedUnder = window.SkriblName ? window.SkriblName.get() : null;
}
if (typeof o.caption === 'string') { captionInput.value = o.caption; updateCharCount(); }
},
forget: function () {
var o = {};
if (filled === null && titleInput.value) o.title = titleInput.value;
if (captionInput.value) o.caption = captionInput.value;
titleInput.value = captionInput.value = '';
filled = typedUnder = null;
typedIn = false;
updateCharCount();
return o.title || o.caption ? o : null;
},
rewrap: rewrap,
rewrapSaving: rewrapSaving,
edit: edit,
rewrapDone: function () { rewrapping = false; },
isPosting: function () { return posting; },
repaint: wrapRepaint,
settle: settle,
el: { overlay: overlay, sheet: sheet, titleInput: titleInput, captionInput: captionInput,
publicInput: publicInput, submitBtn: submitBtn, submitLabel: submitLabel,
status: status, statusLabel: statusLabel }
};
api.current = handle;
return handle;
}
var stopped = false;
function failure(what, extra, noun) {
stopped = what === 'cancelled';
var it = 'Your ' + (noun || 'drawing') + ' is still here', first = 'Couldn\u2019t post. ' + it;
if (what === 'cancelled') return 'Not posted. ' + it + '; Try again sends it.';
if (what === 'offline') return first + (extra ? ', saved on this device' : '') + '. Try again when you\u2019re back online.';
if (what === 'server') return first + (extra ? ', saved on this device' : '') + '. The server had a problem; try again in a moment.';
if (what === 'odd') return first + '. The connection gave a strange answer (a Wi-Fi sign-in page?); try again.';
if (what === 'pages') return first + '. ' + extra;
if (what === 'song') return first + '. This browser can\u2019t make a song this long small enough to send. A shorter piece of it will go, or the song as an MP3 or M4A.';
if (what === 'long') return first + '. It\u2019s longer than a post can hold, so save it as a file to keep a copy.' + (extra ? ' ' + extra : '');
return first + '. ' + (extra || 'The server turned it down.');
}
var api = { attach: attach, failure: failure };
if (typeof window !== 'undefined') window.SkriblPostSheet = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
