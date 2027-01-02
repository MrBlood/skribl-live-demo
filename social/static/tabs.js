/* A profile's tabs (the map's step 4, docs/SOCIAL-SITE.md section 16; the
 * owner's "Yes" to its mock, Nov 14): Posts · Gallery · Likes · Bookmarks ·
 * Drafts on your own page, Posts · Gallery on anybody else's
 * (social/_profile.html). profiles.py says what each holds and for whom.
 *
 * EACH TAB IS A LINK WITH ITS OWN ADDRESS. A tap stays on the page: the
 * flourish (the tongue since Dec 23, the owner's pick; the pen's line before
 * Nov 29) draws itself under the tab,
 * the one it left fading where it was (the mark is the chosen tab's own,
 * drawn inside it: this file moves it into
 * the new tab, and social.css draws it there: .is-drawn, .is-leaving; so it
 * sits under a tab of any width, your own page's five being sized to their
 * words on a phone), the tab takes the first ink, the panel fades out, the
 * tab's first page goes in while it can't be seen (/@<handle>/more), and
 * fades back;
 * then the address is the tab's own (history.pushState), so the back button
 * comes back to the tab before, and a reload or a shared link opens on it.
 * With Ctrl, ⌘ or Shift, or the middle button, a tab opens as a link does;
 * without this file each tab is a page of its own.
 *
 * LOAD MORE brings a tab's next page in place, by its cursor; the players
 * are mounted and the times said, as Home's Load more does.
 *
 * KIND, NEVER JUMPY: the line draws itself (the owner's "Yes to both", Nov
 * 14: "draw itself really fast instead of sliding") and the panel fades;
 * nothing else moves. The page doesn't scroll: the panel keeps its height while the new
 * one fades in, and then keeps whatever room holds the page where it is (a
 * short tab under a page scrolled to its strip), so nothing hops. Under
 * Reduce Motion the line is put there and the panel still only fades. Only
 * the newest answer is shown, so a slow one never puts back a tab the person
 * has left; a tab that cannot be had puts the strip back to what the panel
 * shows and says so, kindly.
 *
 * NEW | MOVING, AND MOVING'S WINDOW (Draw-backs, round two: the owner's
 * "default yes", Nov 30, to the mock's B; _follow.html person_sorts), over
 * a person's posts: a tap glides the pill (social.js, window.SocialPill),
 * fades the posts out (.prof-body.is-out), puts the new ones in while they
 * can't be seen and fades them back, as Home's pill does; the page doesn't
 * scroll. All time | This week fades in beside New | Moving when Moving is
 * picked, where it already stood unseen, so nothing moves. The address
 * says it (?sort=moving&over=week) without a step for the back button, so
 * a reload or a shared link opens on it; the Posts tab tapped again is New.
 * A change that cannot be had puts the pills back and says so.
 *
 * The words are the page's ([data-tab-words]): this file says nothing of
 * its own.
 */
(function () {
  'use strict';
  var doc = document;
  var strip = doc.querySelector('[data-prof-tabs]');
  var swap = doc.querySelector('[data-prof-swap]');
  var url = swap && swap.getAttribute('data-more');
  if (!strip || !swap || !url) return;
  var WORDS = {};
  Array.prototype.forEach.call(doc.querySelectorAll('[data-tab-words] [data-word]'), function (w) {
    WORDS[w.getAttribute('data-word')] = w.textContent;
  });
  var said = doc.querySelector('[data-page-say]');
  var tabs = Array.prototype.slice.call(strip.querySelectorAll('a[data-tab]'));
  var turn = 0;

  function tell(text) {
    if (!said) return;
    if (window.SocialSay) { window.SocialSay(said, text); return; }   // said where it can be seen (social.js)
    said.textContent = text || '';
    said.hidden = !text;
  }
  function keyOf(a) { return a ? a.getAttribute('data-tab') : null; }
  function tabNamed(key) { return tabs.filter(function (a) { return keyOf(a) === key; })[0] || null; }
  /* What the panel shows, and what the strip says (the same, but while a
     tab is on its way). */
  function shown() {
    var p = swap.querySelector('[data-prof-panel]');
    return p ? p.getAttribute('data-tab') : null;
  }
  function chosen() { return keyOf(strip.querySelector('a[aria-current]')); }

  /* The strip says `key`: its ink, and the pen's place, which is inside the
     chosen tab. When it moves, a copy of the flourish fades where it was (in
     the tab it left) and the flourish draws itself in its new tab (social.css:
     .is-leaving, .is-drawn); under Reduce Motion it is simply put there. The
     copy goes without the flourish's clip (its <defs>), whose id is the
     page's once; it is clipped by the one that moves. */
  var pen = strip.querySelector('.prof-pen');
  var still = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  function mark(key) {
    var to = tabNamed(key);
    var from = pen ? pen.parentNode : null;
    var moves = !!to && !!pen && from !== to;
    var drawn = moves && !(still && still.matches);
    if (drawn && from) {
      var left = pen.cloneNode(true);
      var defs = left.querySelector('defs');
      if (defs) defs.parentNode.removeChild(defs);
      left.classList.remove('is-drawn');
      left.classList.add('is-leaving');
      from.appendChild(left);
      var gone = function () { if (left.parentNode) left.parentNode.removeChild(left); };
      left.addEventListener('animationend', gone);
      setTimeout(gone, 400);
    }
    tabs.forEach(function (a) {
      if (a === to) a.setAttribute('aria-current', 'page');
      else a.removeAttribute('aria-current');
    });
    if (moves) to.appendChild(pen);
    if (drawn) {
      pen.classList.remove('is-drawn');
      void pen.getBoundingClientRect();   /* so it starts again, every time */
      pen.classList.add('is-drawn');
    }
  }

  function ask(key, before, sorted) {
    return fetch(url + '?tab=' + encodeURIComponent(key) + (before ? '&before=' + encodeURIComponent(before) : '') + (sorted || ''),
                 { credentials: 'same-origin' })
      .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); });
  }

  /* What comes in later is met as the page's first was: times said in the
     person's own (social.js), drawings mounted as Skribl asks of a feed. */
  function settle(root) {
    if (window.SocialWhen) window.SocialWhen(root);
    if (window.SkriblInline) window.SkriblInline.mount(root);
    /* A tab's pills come in placed, never slid (social.js). */
    if (window.SocialPill) {
      Array.prototype.forEach.call(root.querySelectorAll('.fo-seg'), function (seg) { window.SocialPill.place(seg, true); });
    }
  }

  /* What the address says of the posts' order (?sort=moving&over=week), for
     the Posts tab come back to by the back button: its query for /more. */
  function sortedHere() {
    var q = new URLSearchParams(window.location.search);
    return q.get('sort') === 'moving' ? '&sort=moving' + (q.get('over') ? '&over=' + encodeURIComponent(q.get('over')) : '') : '';
  }

  /* The panel fades out (social.css, .prof-swap.is-out); this waits for it
     to be gone, however the fade ends. */
  function faded() {
    return new Promise(function (done) {
      var t = 0;
      function end() { clearTimeout(t); swap.removeEventListener('transitionend', on); done(); }
      function on(e) { if (e.target === swap && e.propertyName === 'opacity') end(); }
      swap.addEventListener('transitionend', on);
      swap.classList.add('is-out');
      requestAnimationFrame(function () { t = setTimeout(end, 260); });      // (from the fade's own first frame: a slow phone may be late with it)
    });
  }

  /* The height held over the change, let go: down to the new panel's own,
     but never below what keeps the page where it is. */
  function letGo() {
    var p = swap.querySelector('[data-prof-panel]');
    var own = p ? Math.ceil(p.getBoundingClientRect().height) : 0;
    var rest = window.SocialScroll.height() - swap.offsetHeight;
    var need = Math.ceil(window.SocialScroll.y() + window.SocialScroll.view() - rest);
    swap.style.minHeight = need > own ? need + 'px' : '';
  }

  /* `key`'s first page, in place of the panel; `push` when it is a tap (the
     back button's own is already where it goes). */
  function go(key, push) {
    var a = tabNamed(key);
    if (!a) return;
    var n = ++turn;
    var y = window.SocialScroll.y();
    tell('');
    mark(key);
    Promise.all([faded(), ask(key, null, !push && key === 'posts' ? sortedHere() : '')]).then(function (res) {
      if (n !== turn) return;
      var j = res[1];
      /* Changed while it can't be seen, the page held at its height and its
         place, then faded back. */
      swap.style.minHeight = swap.offsetHeight + 'px';
      swap.innerHTML = j.html || '';
      settle(swap);
      /* A tab come back to before its neighbour arrived is where the address
         already is: no second entry for the back button to step through. */
      if (push && window.history && history.pushState) {
        /* What the keeper holds in this page's entry goes with it (social.js,
           SocialKept.held: words typed on a phone that can keep nothing). */
        var st = window.SocialKept && window.SocialKept.held ? window.SocialKept.held({ profTab: key }) : { profTab: key };
        if (a.pathname.toLowerCase() === window.location.pathname.toLowerCase()) history.replaceState(st, '', a.href);
        else history.pushState(st, '', a.href);
      }
      if (window.SocialScroll.y() !== y) window.SocialScroll.to(y);
      requestAnimationFrame(function () {
        if (n !== turn) return;
        swap.classList.remove('is-out');
        setTimeout(function () { if (n === turn) letGo(); }, 260);
      });
    }, function () {
      if (n !== turn) return;
      var was = shown();
      mark(was);
      /* The back button's own move: the address goes back to what is shown. */
      if (!push && window.history && history.replaceState && tabNamed(was)) {
        history.replaceState(window.SocialKept && window.SocialKept.held ? window.SocialKept.held({ profTab: was }) : { profTab: was }, '', tabNamed(was).href);
      }
      swap.classList.remove('is-out');
      tell(WORDS.network);
    });
  }

  strip.addEventListener('click', function (e) {
    var a = e.target.closest('a[data-tab]');
    if (!a || e.defaultPrevented || e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    if (keyOf(a) === chosen() && keyOf(a) === shown()) return;
    go(keyOf(a), true);
  });

  /* THE BACK BUTTON (and forward): the tab the address names. */
  window.addEventListener('popstate', function () {
    var here = window.location.pathname.toLowerCase();
    var a = tabs.filter(function (t) { return t.pathname.toLowerCase() === here; })[0];
    if (!a || (keyOf(a) === chosen() && keyOf(a) === shown())) return;
    go(keyOf(a), false);
  });

  /* LOAD MORE, in whichever tab is shown. */
  swap.addEventListener('click', function (e) {
    var more = e.target.closest('[data-prof-next]');
    if (!more) return;
    var next = more.getAttribute('data-prof-next');
    var list = swap.querySelector('[data-prof-list]');
    if (!next || more.disabled || !list) return;
    var n = turn;
    more.disabled = true;
    ask(shown(), next).then(function (j) {
      if (n !== turn) return;
      var box = doc.createElement('div');
      box.innerHTML = j.html || '';
      Array.prototype.slice.call(box.children).forEach(function (c) { list.appendChild(c); });
      settle(list);
      more.setAttribute('data-prof-next', j.next || '');
      more.hidden = !j.next;
      more.disabled = false;
    }, function () {
      if (n !== turn) return;
      more.disabled = false;
      tell(WORDS.network);
    });
  });

  /* NEW | MOVING, AND MOVING'S WINDOW, over the Posts (see the top). */
  var Pill = window.SocialPill;
  function pressedIn(seg, attr) {
    var b = seg && seg.querySelector('button[aria-pressed="true"]');
    return b ? b.getAttribute(attr) : null;
  }
  /* The posts fade out (social.css, .prof-body.is-out); this waits for them
     to be gone, however the fade ends. */
  function bodyFaded(body) {
    return new Promise(function (done) {
      var t = 0;
      function end() { clearTimeout(t); body.removeEventListener('transitionend', on); done(); }
      function on(e) { if (e.target === body && e.propertyName === 'opacity') end(); }
      body.addEventListener('transitionend', on);
      body.classList.add('is-out');
      requestAnimationFrame(function () { t = setTimeout(end, 260); });      // (from the fade's own first frame: a slow phone may be late with it)
    });
  }
  swap.addEventListener('click', function (e) {
    var b = e.target.closest('[data-prof-sorts] button');
    if (!b || !Pill || b.getAttribute('aria-pressed') === 'true') return;
    var row = b.closest('[data-prof-sorts]');
    var sortSeg = row.querySelector('[data-prof-sort]'), overSeg = row.querySelector('[data-prof-over]');
    var body = swap.querySelector('[data-prof-body]');
    if (!sortSeg || !overSeg || !body) return;
    var wasSort = pressedIn(sortSeg, 'data-sort'), wasOver = pressedIn(overSeg, 'data-over');
    var sort = b.hasAttribute('data-sort') ? b.getAttribute('data-sort') : wasSort;
    var over = b.hasAttribute('data-over') ? b.getAttribute('data-over') : wasOver;
    var n = ++turn;
    var y = window.SocialScroll.y();
    tell('');
    Pill.choose(b.closest('.fo-seg'), b);
    overSeg.classList.toggle('is-off', sort !== 'moving');
    var sorted = '&sort=' + encodeURIComponent(sort) + (sort === 'moving' ? '&over=' + encodeURIComponent(over) : '');
    Promise.all([bodyFaded(body), ask('posts', null, sorted)]).then(function (res) {
      if (n !== turn) return;
      var box = doc.createElement('div');
      box.innerHTML = res[1].html || '';
      var fresh = box.querySelector('[data-prof-body]');
      /* Changed while they can't be seen, the page held at its height and
         its place, then faded back. */
      swap.style.minHeight = swap.offsetHeight + 'px';
      body.innerHTML = fresh ? fresh.innerHTML : '';
      settle(body);
      if (window.history && history.replaceState) {
        var here = window.location.pathname + (sort === 'moving' ? '?sort=moving&over=' + encodeURIComponent(over) : '');
        history.replaceState(history.state, '', here);
      }
      if (window.SocialScroll.y() !== y) window.SocialScroll.to(y);
      requestAnimationFrame(function () {
        if (n !== turn) return;
        body.classList.remove('is-out');
        setTimeout(function () { if (n === turn) letGo(); }, 260);
      });
    }, function () {
      if (n !== turn) return;
      var back = sortSeg.querySelector('button[data-sort="' + wasSort + '"]');
      var backOver = overSeg.querySelector('button[data-over="' + wasOver + '"]');
      if (back) Pill.choose(sortSeg, back);
      if (backOver) Pill.choose(overSeg, backOver);
      overSeg.classList.toggle('is-off', wasSort !== 'moving');
      body.classList.remove('is-out');
      tell(WORDS.network);
    });
  });
})();
