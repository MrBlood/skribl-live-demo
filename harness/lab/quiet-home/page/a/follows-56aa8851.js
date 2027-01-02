
(function () {
'use strict';
var doc = document;
var WORDS = {};
Array.prototype.forEach.call(doc.querySelectorAll('[data-follow-words] [data-word]'), function (w) {
WORDS[w.getAttribute('data-word')] = w.textContent;
});
function say(key, vars) {
var s = WORDS[key] || '';
Object.keys(vars || {}).forEach(function (k) { s = s.split('{' + k + '}').join(vars[k]); });
return s;
}
var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
var token = tokenMeta ? tokenMeta.getAttribute('content') : '';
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
if (j && j.error && WORDS['fo_' + j.error]) return say('fo_' + j.error);
if (j && j.status === 429) return say('fo_limited');
if (j && j.status === 401) return say('fo_signed_out');
if (j && j.status === 403) return say('fo_stale');
if (j && j.status === 404) return say('fo_gone');
return say('fo_failed');
}
var choose = window.SocialPill.choose, place = window.SocialPill.place;
function tell(text) {
var said = doc.querySelector('[data-say]');
if (!said) return;
said.textContent = text || '';
said.hidden = !text;
}
var heard = doc.querySelector('[data-follow-said]');
var counts = doc.querySelector('[data-follow-counts]');
var pending = null, fading = false;
function recount(html) {
if (!counts || typeof html !== 'string') return;
var t = doc.createElement('template');
t.innerHTML = html;
var next = t.content.querySelector('[data-follow-counts]');
if (!next) return;
pending = next.innerHTML;
if (fading) return;
if (pending === counts.innerHTML) { pending = null; return; }
fading = true;
var timer = 0, over = false;
var gone = function (e) {
if (e && (e.target !== counts || e.propertyName !== 'opacity')) return;
over = true;
counts.removeEventListener('transitionend', gone);
clearTimeout(timer);
if (pending !== null) counts.innerHTML = pending;
pending = null;
requestAnimationFrame(function () { counts.classList.remove('is-out'); fading = false; });
};
counts.addEventListener('transitionend', gone);
counts.classList.add('is-out');
requestAnimationFrame(function () { if (!over) timer = setTimeout(gone, 260); });
}
var ownPage = !!(counts && counts.querySelector('[data-follows-open]'));
function ownRecount(n) {
if (!counts || !n) return;
var cells = {}, changed = false;
['followers', 'following'].forEach(function (k) {
var b = counts.querySelector('[data-follows-open="' + k + '"] b');
if (b) { cells[k] = b; if (b.textContent !== String(n[k])) changed = true; }
});
if (!changed || fading) return;
fading = true;
var timer = 0, over = false;
var gone = function (e) {
if (e && (e.target !== counts || e.propertyName !== 'opacity')) return;
over = true;
counts.removeEventListener('transitionend', gone);
clearTimeout(timer);
Object.keys(cells).forEach(function (k) { cells[k].textContent = String(n[k]); });
var fol = counts.querySelector('[data-follows-open="following"]'), dot = counts.querySelector('.fo-dot');
if (fol) fol.hidden = !n.following;
if (dot) dot.hidden = !n.following;
requestAnimationFrame(function () { counts.classList.remove('is-out'); fading = false; });
};
counts.addEventListener('transitionend', gone);
counts.classList.add('is-out');
requestAnimationFrame(function () { if (!over) timer = setTimeout(gone, 260); });
}
function about(wrap, b) {
var first = b.getAttribute('data-first') || '';
Array.prototype.forEach.call(wrap.querySelectorAll('[data-fo-first]'), function (s) { s.textContent = first; });
var signin = wrap.querySelector('[data-fo-signin]');
if (signin) signin.href = signin.getAttribute('data-fo-signin') + '?next=' +
encodeURIComponent(window.location.pathname + window.location.search);
}
var unWrap = doc.getElementById('unfollowSheet');
var unFrom = [];
var un = unWrap && window.SocialSheet ? window.SocialSheet(unWrap, {
openers: unFrom, doorCloses: false,
first: function () { return unWrap.querySelector('.post-sheet-acts [data-make-close]'); }
}) : null;
function state(btn) {
if (!btn._fo) {
var on = btn.classList.contains('is-following');
btn._fo = { on: on, sure: on, busy: false };
}
return btn._fo;
}
function show(btn, on, moving) {
var name = btn.getAttribute('data-name') || '';
if (btn.classList.contains('is-following') !== on) {
btn.classList.remove('fo-anim', 'fo-fade');
if (moving) btn.classList.add(on ? 'fo-anim' : 'fo-fade');
btn.classList.toggle('is-following', on);
}
btn.setAttribute('aria-label', say(on ? 'fo_following' : btn.hasAttribute('data-back') ? 'fo_follow_back' : 'fo_follow', { name: name }));
if (on) {
btn.setAttribute('aria-haspopup', 'dialog');
btn.setAttribute('aria-controls', 'unfollowSheet');
if (!btn.hasAttribute('aria-expanded')) btn.setAttribute('aria-expanded', 'false');
} else {
btn.removeAttribute('aria-haspopup');
btn.removeAttribute('aria-controls');
btn.removeAttribute('aria-expanded');
}
}
function twins(btn) {
var to = btn.getAttribute('data-follow');
return Array.prototype.filter.call(doc.querySelectorAll('[data-follow]'), function (b) {
return b !== btn && b.getAttribute('data-follow') === to;
});
}
function echo(btn) {
var st = state(btn);
twins(btn).forEach(function (b) {
var s = state(b);
s.on = st.on; s.sure = st.sure;
show(b, st.on, false);
});
}
function send(btn) {
var st = state(btn);
if (st.busy) return;
st.busy = true;
var want = st.on;
post(btn.getAttribute('data-follow'), { following: want }).then(function (j) {
st.busy = false;
if (j.ok) {
st.sure = !!j.following;
if (st.on !== want) { send(btn); return; }
if (st.on !== st.sure) { st.on = st.sure; show(btn, st.on, true); }
echo(btn);
if (ownPage) ownRecount(j.mine); else recount(j.counts);
if (heard) heard.textContent = st.sure ? say('fo_now_following', { name: btn.getAttribute('data-name') || '' }) : '';
return;
}
st.on = st.sure;
show(btn, st.on, true);
echo(btn);
tell(why(j));
});
}
doc.addEventListener('click', function (e) {
var btn = e.target.closest && e.target.closest('[data-follow]');
if (!btn) return;
e.preventDefault();
var st = state(btn);
if (st.on) {
if (un) {
about(unWrap, btn);
unFrom.length = 0;
unFrom.push(btn);
un.open(btn);
}
return;
}
st.on = true;
tell('');
show(btn, true, true);
echo(btn);
send(btn);
});
var go = unWrap && unWrap.querySelector('[data-unfollow]');
if (go) {
go.addEventListener('click', function () {
var btn = unFrom[0];
if (un) un.close();
if (!btn) return;
var st = state(btn);
if (!st.on) return;
st.on = false;
tell('');
show(btn, false, true);
echo(btn);
if (heard) heard.textContent = '';
send(btn);
});
}
var outWrap = doc.getElementById('followOutSheet');
var outFrom = [];
if (outWrap && window.SocialSheet) {
var out = window.SocialSheet(outWrap, {
openers: outFrom, doorCloses: false,
first: function () { return outWrap.querySelector('.post-sheet-acts [data-make-close]'); }
});
doc.addEventListener('click', function (e) {
var b = e.target.closest && e.target.closest('[data-follow-out]');
if (!b) return;
e.preventDefault();
about(outWrap, b);
outFrom.length = 0;
outFrom.push(b);
out.open(b);
});
}
var lists = doc.getElementById('followsSheet');
if (lists && window.SocialSheet) {
var openers = Array.prototype.slice.call(doc.querySelectorAll('[data-follows-open]'));
var openerFor = function (key) {
return openers.filter(function (o) { return o.getAttribute('data-follows-open') === key; })[0] || openers[0] || null;
};
var seg = lists.querySelector('.fo-seg');
if (window.SocialWhen) window.SocialWhen(lists);
var tab = function (key) {
var b = seg.querySelector('button[data-tab="' + key + '"]');
if (!b) return;
choose(seg, b);
Array.prototype.forEach.call(lists.querySelectorAll('[data-list]'), function (l) {
l.classList.toggle('is-on', l.getAttribute('data-list') === key);
});
};
var sheet = window.SocialSheet(lists, {
openers: openers, doorCloses: false, ownTouch: '.lk-list',
first: function () { return seg.querySelector('button[aria-pressed="true"]'); },
onOpen: function () { place(seg, true); }
});
openers.forEach(function (opener) {
opener.addEventListener('click', function (e) {
e.preventDefault();
tab(opener.getAttribute('data-follows-open'));
sheet.open(opener);
});
});
seg.addEventListener('click', function (e) {
var b = e.target.closest('button[data-tab]');
if (b && b.getAttribute('aria-pressed') !== 'true') tab(b.getAttribute('data-tab'));
});
var landed = function () {
var hash = (window.location.hash || '').slice(1);
if (hash !== 'followers' && hash !== 'following') return;
tab(hash);
if (!sheet.isOpen()) sheet.open(openerFor(hash));
};
landed();
window.addEventListener('hashchange', landed);
lists.addEventListener('click', function (e) {
var b = e.target.closest && e.target.closest('[data-fo-next]');
if (!b || b.disabled) return;
var list = b.closest('[data-list]'), row = b.parentNode;
b.disabled = true;
fetch(list.getAttribute('data-more') + '&before=' + encodeURIComponent(b.getAttribute('data-fo-next')),
{ credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
.then(function (j) {
var box = doc.createElement('ul');
box.innerHTML = j.html || '';
var got = Array.prototype.slice.call(box.children);
got.forEach(function (c) { list.insertBefore(c, row); });
if (window.SocialWhen) window.SocialWhen(list);
if (j.next) { b.setAttribute('data-fo-next', j.next); b.disabled = false; return; }
var had = doc.activeElement === b;
row.parentNode.removeChild(row);
var to = had && got[0] && got[0].querySelector('a');
if (to) to.focus();
}, function () {
b.disabled = false;
tell(say('fo_network'));
});
});
}
var home = doc.querySelector('[data-home-pill]');
var swap = doc.querySelector('[data-feed-swap]');
if (home && swap) {
var feed = swap.querySelector('[data-feed]');
var more = swap.querySelector('[data-feed-next]');
var none = swap.querySelector('[data-feed-none]');
var pageSay = doc.querySelector('[data-feed-say]');
var turn = 0;
var showing = (home.querySelector('button[aria-pressed="true"]') || { getAttribute: function () { return null; } })
.getAttribute('data-show');
var faded = function () {
return new Promise(function (done) {
var t = 0;
function end() { clearTimeout(t); swap.removeEventListener('transitionend', on); done(); }
function on(e) { if (e.target === swap && e.propertyName === 'opacity') end(); }
swap.addEventListener('transitionend', on);
swap.classList.add('is-out');
requestAnimationFrame(function () { t = setTimeout(end, 260); });
});
};
home.addEventListener('click', function (e) {
var b = e.target.closest('button[data-show]');
if (!b || b.getAttribute('aria-pressed') === 'true') return;
var show = b.getAttribute('data-show');
var n = ++turn;
choose(home, b);
post(home.getAttribute('data-pick'), { show: show });
var y = window.SocialScroll.y();
var got = fetch(home.getAttribute('data-first') + '?show=' + encodeURIComponent(show), { credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); });
Promise.all([faded(), got]).then(function (res) {
if (n !== turn) return;
var j = res[1];
swap.style.minHeight = swap.offsetHeight + 'px';
feed.innerHTML = j.html || '';
showing = show;
feed.setAttribute('data-feed-top', j.top || '');
newSwapped();
if (window.SocialWhen) window.SocialWhen(feed);
if (window.SkriblInline) window.SkriblInline.mount(feed);
if (more) {
more.setAttribute('data-feed-next', j.next || '');
more.hidden = !j.next;
}
if (none) {
none.textContent = none.getAttribute(show === 'moving' ? 'data-none-moving' : 'data-none-feed') || none.textContent;
none.hidden = !!feed.children.length;
}
var mvNote = swap.querySelector('[data-moving-note]');
if (mvNote) mvNote.hidden = show !== 'moving' || !feed.children.length;
if (window.SocialScroll.y() !== y) window.SocialScroll.to(y);
requestAnimationFrame(function () {
if (n !== turn) return;
swap.classList.remove('is-out');
setTimeout(function () { if (n === turn) swap.style.minHeight = ''; }, 260);
});
}, function () {
if (n !== turn) return;
var back = home.querySelector('button[data-show="' + showing + '"]');
if (back) choose(home, back);
swap.classList.remove('is-out');
if (pageSay && window.SocialSay) window.SocialSay(pageSay, say('fo_network'));
else if (pageSay) {
pageSay.textContent = say('fo_network');
pageSay.hidden = false;
}
});
});
var pill = doc.querySelector('[data-home-new]');
var newUrl = feed.getAttribute('data-new');
var EVERY = 60000, AGAIN = 15000;
var waiting = null, asking = false, lastAsk = 0, waiters = [];
var hnFaces = pill ? pill.querySelector('[data-hn-faces]') : null;
var hnWords = pill ? pill.querySelector('[data-hn-words]') : null;
var stillNow = function () {
try { return window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (err) { return false; }
};
function pillWords(j) {
var one = j.n === 1;
var k = j.words === 'posts' ? (one ? 'data-one-post' : 'data-posts') : (one ? 'data-one-drawing' : 'data-drawings');
return pill.getAttribute(k).replace('{n}', String(j.n));
}
var hideT = 0;
function showPill(j) {
clearTimeout(hideT);
hnFaces.innerHTML = (j.faces || []).join('');
hnWords.textContent = pillWords(j);
if (pill.hidden) {
pill.hidden = false;
void pill.offsetWidth;
}
pill.classList.add('is-up');
}
function hidePill() {
if (!pill || pill.hidden) return;
pill.classList.remove('is-up');
clearTimeout(hideT);
hideT = setTimeout(function () { if (!pill.classList.contains('is-up')) pill.hidden = true; }, 320);
}
function settle(j) {
var w = waiters;
waiters = [];
w.forEach(function (fn) { fn(j); });
}
function ask(done, force) {
if (!pill || !newUrl) { if (done) done(false); return; }
if (done) waiters.push(done);
if (asking || (!force && doc.visibilityState !== 'visible')) { if (!asking) settle(null); return; }
var since = feed.getAttribute('data-feed-top') || '';
var show = showing;
asking = true;
lastAsk = Date.now();
fetch(newUrl + '?show=' + encodeURIComponent(show || '') + '&since=' + encodeURIComponent(since), { credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
.then(function (j) {
asking = false;
if (show !== showing || (feed.getAttribute('data-feed-top') || '') !== since) { settle(null); return; }
waiting = j.n > 0 ? j : null;
if (waiting) showPill(j); else hidePill();
settle(j);
}, function () { asking = false; settle(false); });
}
function newSwapped() {
waiting = null;
hidePill();
}
function bringIn(j) {
if (!j) return;
waiting = null;
hidePill();
if (j.more) { window.location.reload(); return; }
var since = feed.getAttribute('data-feed-top') || '';
var show = showing;
var got = fetch(newUrl + '?show=' + encodeURIComponent(show || '') + '&since=' + encodeURIComponent(since) + '&cards=1',
{ credentials: 'same-origin' })
.then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); });
if (window.SocialScroll.y() > 2) window.SocialScroll.to(0, stillNow() ? 'auto' : 'smooth');
var t0 = Date.now();
got.then(function (c) {
if (show !== showing || (feed.getAttribute('data-feed-top') || '') !== since) return;
if (c.more) { window.location.reload(); return; }
if (!c.n || !c.html) return;
(function atTop() {
if (window.SocialScroll.y() <= 2 || Date.now() - t0 > 1200) { openIn(c); return; }
requestAnimationFrame(atTop);
})();
}, function () {
var T = window.SocialToast;
if (T) T.rise(pill.getAttribute('data-network'), { plain: true });
});
}
function openIn(j) {
var box = doc.createElement('div');
box.className = 'hn-in';
box.innerHTML = j.html || '';
var mine = {};
Array.prototype.forEach.call(box.querySelectorAll('.post-card[data-post]'), function (c) { mine[c.getAttribute('data-post')] = true; });
Array.prototype.forEach.call(feed.querySelectorAll('.post-card[data-post]'), function (c) {
if (mine[c.getAttribute('data-post')]) c.remove();
});
feed.insertBefore(box, feed.firstChild);
if (window.SocialWhen) window.SocialWhen(box);
if (window.SkriblInline) window.SkriblInline.mount(box);
if (none) none.hidden = true;
if (j.top) feed.setAttribute('data-feed-top', j.top);
var rm = stillNow(), h = box.scrollHeight;
if (!rm) box.style.height = '0px';
box.style.opacity = '0';
void box.offsetHeight;
box.style.transition = rm ? 'opacity 0.24s ease' : 'height 0.42s cubic-bezier(0.4, 0, 0.2, 1), opacity 0.3s ease 0.12s';
if (!rm) box.style.height = h + 'px';
box.style.opacity = '1';
var over = false;
function end() {
if (over) return;
over = true;
while (box.firstChild) feed.insertBefore(box.firstChild, box);
box.remove();
}
box.addEventListener('transitionend', function (e) { if (e.target === box && e.propertyName === 'opacity') end(); });
setTimeout(end, 800);
}
if (pill && newUrl) {
setInterval(function () { ask(); }, EVERY);
doc.addEventListener('visibilitychange', function () {
if (doc.visibilityState === 'visible' && Date.now() - lastAsk > AGAIN) ask();
});
pill.addEventListener('click', function () { bringIn(waiting); });
window.SocialHomeNew = {
look: function () {
var T = window.SocialToast;
if (waiting) { bringIn(waiting); return; }
if (T) T.rise(pill.getAttribute('data-looking'), { plain: true });
ask(function (j) {
if (j && j.n > 0) { if (T) T.fall(); bringIn(j); return; }
if (j === false) { if (T) T.rise(pill.getAttribute('data-network'), { plain: true }); return; }
if (j && T) T.rise(pill.getAttribute('data-none'), { plain: true });
else if (T) T.fall();
}, true);
}
};
}
}
})();
