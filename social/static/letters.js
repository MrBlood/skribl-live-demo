/* DRAWN LETTERS, WRITTEN IN THE PAD (docs/SOCIAL-SITE.md section 44; the
 * owner's yes, Nov 26, A for all six). _compose.html holds the overlay and the
 * words; letters.py the rules.
 *
 *   SocialLetters.write({ to: handle, first: name, from: what was pressed })
 *   SocialLetters.writeBack({ id: a letter, first, from })
 *
 * OPENED THE WAY DRAW BACK OPENS IT: the Pad over the page (social.js's
 * SocialPadOverlay over lib/composehost.js), its button saying Send and its
 * pill whom it is for ("A letter to Ana · only the two of you see it";
 * composehost say). Writing back, the letter is read from the site
 * (/letters/<id>/write-back: its recipient's alone) and laid faint under the
 * pen (composehost underlay), Draw back's pill saying "Writing back to Ana".
 * The picture and music drawer and the door to Flip step aside, dimmed and
 * saying why: no photos or music at first, and the Pad first.
 *
 * SEND, WITH NO SHEET BETWEEN: what the Pad hands back goes straight to
 * /letters ({to} or {written_on}, and the drawing), and the page goes to the
 * two of you. A letter has no typed words: what it says is drawn.
 *
 * NOTHING IS LOST. A send that does not go says why in the site's toast and
 * keeps the drawing: Write (or Write back) again opens the Pad with it. And a
 * letter is kept as it is drawn (since Dec 21; social.js keep), for whom
 * it is to or the letter it answers: the page gone before it was sent, Write
 * (or Write back) to them again opens on it.
 *
 * Pad and Flip: the Pad only. A Flip letter is next, on the list; Skribl's
 * own part (the button's word, the pill, what steps aside) serves both
 * editors already (editor_compose.js). */
(function () {
  'use strict';
  var doc = document;
  var wrap = doc.getElementById('letterPad');
  if (!wrap || !window.SocialPadOverlay) return;
  var WORDS = {};
  Array.prototype.forEach.call(doc.querySelectorAll('[data-letter-said] [data-word]'), function (w) {
    WORDS[w.getAttribute('data-word')] = w.textContent;
  });
  function say(key) { return WORDS['lt_' + key] || ''; }
  var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
  var token = tokenMeta ? tokenMeta.getAttribute('content') : '';

  /* What the Pad is writing now: { to } or { id }, with `first` for its pill. */
  var now = null, sending = false, asking = false;
  function same(a, b) { return !!a && !!b && a.to === b.to && a.id === b.id; }
  function what(l) { return l.id ? 'letter-back:' + l.id : 'letter:' + l.to; }

  function tell(text) {
    if (!text) return;
    if (window.SocialToast) window.SocialToast.rise(text, { wait: 6000, plain: true });
  }
  function why(j) {
    if (j && j.error === 'letter_unsupported' && say('why_' + j.why)) return say('why_' + j.why);
    if (j && j.error && say(j.error)) return say(j.error);
    if (j && j.status === 413) return say('too_big');
    if (j && j.status === 429) return say('limited');
    if (j && j.status === 403) return say('stale');
    if (j && j.status === 401) return say('signed_out');
    return say('failed');
  }
  function aside() { return { media: say('media'), editor: say('editor') }; }

  var over = window.SocialPadOverlay(wrap, {
    onDone: function (payload) { send(payload); }
  });
  if (!over) return;

  function send(payload) {
    if (sending || !now || !payload) return;
    sending = true;
    var body = { payload: payload };
    if (now.id) body.written_on = now.id;
    else body.to = now.to;
    tell(say('sending'));
    fetch(wrap.getAttribute('data-send'), {
      method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': token },
      body: JSON.stringify(body)
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) {
        if (!j || typeof j !== 'object') j = {};
        j.status = r.status;
        return j;
      });
    }, function () { return { error: 'network' }; }).then(function (j) {
      sending = false;
      if (j.ok && j.go) {
        /* Sent: the drawing is the letter now, never offered again. */
        over.forget(what(now));
        over.pad.clear();
        now = null;
        window.location.assign(j.go);
        return;
      }
      tell(why(j));
    });
  }

  /* write({to, first, from}): fresh paper, to `to`. The same letter opened
     again (after a send that did not go) comes back with its drawing. */
  function write(o) {
    if (sending || asking || !o || !o.to) return;
    var next = { to: String(o.to), first: String(o.first || o.to) };
    if (!same(now, next)) {
      over.pad.clear();
      now = next;
    }
    over.keep(what(now));
    over.pad.say({ button: say('send'), lead: say('letter'), rest: say('to').replace('{first}', now.first), aside: aside() });
    over.open(o.from || null);
  }

  /* writeBack({id, first, from}): their letter faint under the pen. */
  function writeBack(o) {
    if (sending || asking || !o || !o.id) return;
    var next = { id: String(o.id), first: String(o.first || '') };
    if (same(now, next) && over.pad.payload()) {
      /* Back to a letter whose send did not go: as it was left. */
      over.open(o.from || null);
      return;
    }
    asking = true;
    fetch(wrap.getAttribute('data-write-back').replace('__ID__', encodeURIComponent(next.id)), { credentials: 'same-origin' })
      .then(function (r) {
        return r.json().catch(function () { return {}; }).then(function (j) { j.status = r.status; return j; });
      }, function () { return { error: 'network' }; })
      .then(function (j) {
        asking = false;
        if (!j || !j.payload) { tell(why(j)); return; }
        over.pad.clear();
        next.first = j.first || next.first;
        now = next;
        over.keep(what(now));
        over.pad.say({ button: say('send'), lead: say('back'), rest: say('to').replace('{first}', next.first), aside: aside() });
        over.underlay({ payload: j.payload, first: next.first }, o.from || null);
      });
  }

  /* ---- THE DOORS (the pages): Write on a friend's page and on Letters'
     list of people, New letter and Write back on the two of you ---------- */
  doc.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target : null;
    if (!t) return;
    var w = t.closest('[data-lt-write]');
    if (w) { e.preventDefault(); write({ to: w.getAttribute('data-handle'), first: w.getAttribute('data-first'), from: w }); return; }
    var wb = t.closest('[data-lt-write-back]');
    if (wb) { e.preventDefault(); writeBack({ id: wb.getAttribute('data-id'), first: wb.getAttribute('data-first'), from: wb }); }
  });

  /* ---- THE TWO OF YOU ---------------------------------------------------- */
  var page = doc.querySelector('[data-letters-with]');
  /* LETTERS' LIST, on its own page or beside the two of you on a desk 1200px
     wide and up (W9, the owner's "Yes", Dec 18; _letters_side.html). */
  var side = doc.querySelector('[data-lt-side]');
  var sideList = side ? side.querySelector('[data-lt-list]') : null;
  if (sideList && !sideList.hasAttribute('data-lt-lazy')) loadMore(sideList, null);
  if (page) twoOfYou(page);

  /* ---- LOAD MORE (an outside review's deeper pass, BUG-012 and BUG-013):
     Letters' rows and the two of you come a page at a time, the rest a tap
     away; the next page lands under the last, as Home's does (posts.js), its
     times said and its players mounted. `added` is told what came. Each
     list its own: beside the two of you, Letters' list has its own Load
     more, the one at its foot. */
  function loadMore(list, added) {
    var more = list && list.parentNode ? list.parentNode.querySelector(':scope > [data-lt-next]') : null;
    if (!list || !more) return;
    var net = doc.querySelector('[data-post-words] [data-word="network"]');
    more.addEventListener('click', function () {
      var next = more.getAttribute('data-lt-next');
      if (!next || more.disabled) return;
      more.disabled = true;
      fetch(list.getAttribute('data-more') + '?before=' + encodeURIComponent(next), { credentials: 'same-origin' })
        .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
        .then(function (j) {
          var box = doc.createElement(list.tagName === 'UL' ? 'ul' : 'div');
          box.innerHTML = j.html || '';
          var got = Array.prototype.slice.call(box.children);
          got.forEach(function (c) { list.appendChild(c); });
          if (window.SocialWhen) window.SocialWhen(list);
          if (window.SkriblInline) window.SkriblInline.mount(list);
          if (added) added(got);
          if (j.next) more.setAttribute('data-lt-next', j.next);
          else { more.removeAttribute('data-lt-next'); more.hidden = true; }
          more.disabled = false;
        }, function () {
          more.disabled = false;
          tell(net ? net.textContent : say('failed'));
        });
    });
  }

  function post(url) {
    return fetch(url, { method: 'POST', credentials: 'same-origin',
                        headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': token }, body: '{}' })
      .then(function (r) {
        return r.json().catch(function () { return {}; }).then(function (j) { j.status = r.status; return j; });
      }, function () { return { error: 'network' }; });
  }

  function twoOfYou(page) {
    var PAGE = {};
    Array.prototype.forEach.call(doc.querySelectorAll('[data-lt-page-said] [data-word]'), function (w) {
      PAGE[w.getAttribute('data-word')] = w.textContent;
    });
    var reduced = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
    function at(attr, id) { return page.getAttribute(attr).replace('__ID__', encodeURIComponent(id)); }

    /* ITS ROW, BESIDE IT (W9): the list's row of a letter on this page. */
    function rowOf(id) {
      return side && id ? side.querySelector('.lt-row[data-letter-row="' + id.replace(/["\\]/g, '') + '"]') : null;
    }
    /* What happened here before the list's rows came: opened, and drawing itself now. */
    var opened = {}, watching = null;
    /* What a row says under who wrote it: "Watching now" while its letter
       draws itself beside it, nothing once it rests. */
    function peek(row, text) {
      var p = row.querySelector('.lt-peek');
      if (!p && text) {
        p = doc.createElement('span');
        p.className = 'act-peek lt-peek';
        row.querySelector('.act-text').appendChild(p);
      }
      if (!p) return;
      p.textContent = text || '';
      p.hidden = !text;
    }

    /* OPENED AS IT STARTS PLAYING, never by this page's GET: once, the first
       time the player of a letter that came to you plays (its own first draw,
       or a tap under Reduce Motion). Beside the list, its row lights, says
       "Watching now" while it plays, and is no longer new. */
    function watchOpen(sheet) {
      var box = sheet.querySelector('[data-skribl-inline]');
      if (!box) return;
      var said = false, rested = false, id = sheet.getAttribute('data-letter');
      function playing() {
        var on = box.classList.contains('is-playing');
        if (on && !said) {
          said = true;
          sheet.removeAttribute('data-new');
          post(at('data-open', id));
          opened[id] = true;
          watching = id;
          settle();
        } else if (!on && said && !rested) {
          rested = true;
          if (watching === id) watching = null;
          var row = rowOf(id);
          if (row) peek(row, '');
        }
      }
      if (window.MutationObserver) new MutationObserver(playing).observe(box, { attributes: true, attributeFilter: ['class'] });
      playing();
    }
    /* THE ROW LIT, BESIDE IT: the one the address names (#l-<letter>), if it
       is one of theirs, else their newest (the server's); kept in sight in
       the list's own scroll. */
    function light(row) {
      if (!side || !row) return;
      Array.prototype.forEach.call(side.querySelectorAll('.lt-row[aria-current]'), function (r) {
        if (r !== row) r.removeAttribute('aria-current');
      });
      row.setAttribute('aria-current', 'page');
    }
    function named() {
      return /^#l-/.test(window.location.hash || '') ? rowOf(window.location.hash.slice(3)) : null;
    }
    /* Their newest row: the first whose letters are this page's (the list is newest first). */
    function theirs() {
      var rows = side ? side.querySelectorAll('.lt-row') : [];
      for (var i = 0; i < rows.length; i++) {
        try { if (new URL(rows[i].href).pathname === window.location.pathname) return rows[i]; } catch (e) { /* next */ }
      }
      return null;
    }
    /* THE LIST, AS THIS PAGE LEFT IT: the row lit (the address's, else their newest), what was opened here no
       longer new, and the one drawing itself now saying so. Again whenever rows come. */
    function settle() {
      if (!side) return;
      light(named() || theirs());
      Object.keys(opened).forEach(function (id) {
        var row = rowOf(id);
        if (!row) return;
        row.classList.remove('is-new');
        var sr = row.querySelector('.act-text > .sr');
        if (sr) sr.remove();
        if (id !== watching) peek(row, '');
      });
      if (watching && rowOf(watching)) peek(rowOf(watching), PAGE.watching);
    }
    /* BESIDE THE LIST, ITS ROWS ONLY WHERE IT SHOWS (1200px wide and up): Letters' own first page, asked once
       it shows (now, or once the window widens), coming in with a fade (social.css), its own Load more after it. */
    var wide = window.matchMedia ? window.matchMedia('(min-width: 1200px)') : null;
    var asking = false;
    function loadSide() {
      if (!sideList || asking || !sideList.hasAttribute('data-lt-lazy')) return;
      asking = true;
      fetch(sideList.getAttribute('data-more'), { credentials: 'same-origin' })
        .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
        .then(function (j) {
          sideList.innerHTML = j.html || '';
          if (window.SocialWhen) window.SocialWhen(sideList);
          if (j.next) {
            var b = doc.createElement('button');
            b.className = 'btn btn-wide feed-more';
            b.type = 'button';
            b.setAttribute('data-lt-next', j.next);
            b.textContent = PAGE.more;
            sideList.parentNode.insertBefore(b, sideList.nextSibling);
          }
          loadMore(sideList, null);
          settle();
          window.requestAnimationFrame(function () { sideList.removeAttribute('data-lt-lazy'); });
          var lit = side.querySelector('.lt-row[aria-current]');
          if (lit && lit.scrollIntoView) lit.scrollIntoView({ block: 'nearest' });
        }, function () { asking = false; });
    }
    if (side) {
      if (wide && wide.matches) loadSide();
      else if (wide && wide.addEventListener) wide.addEventListener('change', function (e) { if (e.matches) loadSide(); });
      /* Another of theirs, picked in the list: the page goes to it, and its row lights. */
      window.addEventListener('hashchange', function () { if (named()) light(named()); });
    }
    var fresh = Array.prototype.slice.call(page.querySelectorAll('.lt-sheet[data-new]'));
    fresh.forEach(watchOpen);
    /* An older page (Load more) can hold one not opened yet: opened as it
       plays, the same way. */
    loadMore(page.querySelector('[data-lt-list]'), function (got) {
      got.forEach(function (s) { if (s.matches && s.matches('.lt-sheet[data-new]')) watchOpen(s); });
    });
    /* IT DRAWS ITSELF THE FIRST TIME: the newest one waiting, at the
       writer's pace; then it rests (the player's own end), Watch again any
       time. Not under Reduce Motion: a tap plays it. */
    if (window.SkriblInline) {
      window.SkriblInline.mount(page);
      /* Nor for whoever picked "When I tap" (Settings, Watching; N4). */
      if (fresh.length && !(reduced && reduced.matches) && doc.documentElement.getAttribute('data-watch-self') !== 'tap') {
        var box = fresh[0].querySelector('[data-skribl-inline]');
        var p = box ? window.SkriblInline.find(box.getAttribute('data-skribl-id')) : null;
        var after = window.BloobySplash ? window.BloobySplash.after : function (fn) { fn(); };
        /* One wrapped in paper waits to be opened, with a tap (Wrap, step 3). */
        if (p && p.play && !box.classList.contains('is-wrapped')) after(function () { fresh[0].scrollIntoView({ block: 'nearest' }); p.play(); });
      }
    }

    /* ---- A SHEET'S ⋯ -------------------------------------------------------- */
    var sheetWrap = doc.getElementById('letterSheet'), reportWrap = doc.getElementById('letterReportSheet');
    var menu = sheetWrap && window.SocialSheet ? window.SocialSheet(sheetWrap, { doorCloses: false }) : null;
    var report = reportWrap && window.SocialSheet ? window.SocialSheet(reportWrap, { doorCloses: false, ownTouch: '.post-note' }) : null;
    var on = null, opener = null;
    function sayIn(wrap, text) {
      var b = wrap.querySelector('[data-lt-say]');
      if (!b) return;
      b.textContent = text || '';
      b.hidden = !text;
    }
    page.addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('[data-lt-more]') : null;
      if (!b || !menu) return;
      on = b.closest('.lt-sheet');
      opener = b;
      var mine = on.getAttribute('data-to-me') === 'no';
      sheetWrap.querySelector('[data-lt-act="take-back"]').hidden = !on.hasAttribute('data-take-back-ok');
      sheetWrap.querySelector('[data-lt-act="delete"]').hidden = on.hasAttribute('data-take-back-ok');
      sheetWrap.querySelector('[data-lt-act="report"]').hidden = mine || !on.hasAttribute('data-report-ok');
      sayIn(sheetWrap, '');
      menu.open(b);
    });
    function gone(text) {
      var s = on;
      menu.close();
      if (window.SocialToast) window.SocialToast.rise(text, { plain: true });
      if (!s) return;
      /* It folds away where it was, so nothing below it jumps (Reduce Motion:
         it goes at once). */
      if (!s.animate || (reduced && reduced.matches)) { s.remove(); return; }
      s.style.overflow = 'hidden';
      var h = s.getBoundingClientRect().height;
      var a = s.animate([{ opacity: 1, height: h + 'px' }, { opacity: 0, height: '0px', marginTop: '0px', marginBottom: '0px', paddingTop: '0px', paddingBottom: '0px' }],
                        { duration: 260, easing: 'ease' });
      a.onfinish = function () { s.remove(); };
    }
    if (sheetWrap) sheetWrap.addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('[data-lt-act]') : null;
      if (!b || !on) return;
      var act = b.getAttribute('data-lt-act'), id = on.getAttribute('data-letter');
      if (act === 'block') { menu.close(); if (window.SocialSafety) window.SocialSafety.block(page.getAttribute('data-handle'), opener); return; }
      if (act === 'report') { menu.close(); sayIn(reportWrap, ''); report.open(opener); return; }
      sayIn(sheetWrap, act === 'take-back' ? PAGE.taking : PAGE.deleting);   // (it said it was sending)
      post(at(act === 'take-back' ? 'data-take-back' : 'data-delete', id)).then(function (j) {
        if (j.ok) { gone(act === 'take-back' ? PAGE.taken : PAGE.deleted); return; }
        sayIn(sheetWrap, j.error === 'letter_opened' ? PAGE.opened : PAGE.failed);
        if (j.error === 'letter_opened') {
          on.removeAttribute('data-take-back-ok');
          sheetWrap.querySelector('[data-lt-act="take-back"]').hidden = true;
          sheetWrap.querySelector('[data-lt-act="delete"]').hidden = false;
        }
      });
    });
    var form = reportWrap ? reportWrap.querySelector('[data-lt-report-form]') : null;
    if (form) form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!on) return;
      var picked = form.querySelector('input[name="reason"]:checked');
      if (!picked) { sayIn(reportWrap, PAGE.pick); return; }   /* nothing picked for them */
      sayIn(reportWrap, PAGE.sending);
      fetch(page.getAttribute('data-report'), {
        method: 'POST', credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': token },
        body: JSON.stringify({ kind: 'letter', target: on.getAttribute('data-letter'), reason: picked ? picked.value : 'other',
                               note: form.querySelector('textarea').value || null })
      }).then(function (r) { return r.status; }, function () { return 0; }).then(function (st) {
        if (st === 202) { report.close(); if (window.SocialToast) window.SocialToast.rise(PAGE.reported, { plain: true }); return; }
        sayIn(reportWrap, PAGE.failed);
      });
    });
  }

  /* What a page's own doors call (Write on a friend's page, Write back and
     New letter on the two of you), and what a check reads. */
  window.SocialLetters = {
    write: write,
    writeBack: writeBack,
    writing: function () { return now ? { to: now.to || null, id: now.id || null, first: now.first } : null; },
    isOpen: over.isOpen
  };
})();
