/* Posts (piece 4): Home's feed (feed.html), a post's own page (post.html),
 * and the ⋯ sheet both share (social/_post.html). The composer that was
 * Home's is compose.js's since Nov 14, on every page (one Make).
 *
 * THE FEED: Load more brings the next page in place and mounts its players
 * (SkriblInline.mount, as Skribl asks of a feed that adds posts later). A tap
 * anywhere on a card's own ground opens its post; what has a job of its own
 * keeps it (below, "ANYWHERE ON A CARD").
 *
 * A POST'S OWN PAGE plays its drawing by itself once it is here (the
 * player's own play(), docs/INTEGRATION.md "A post's own page can start
 * it"), sound off until the viewer turns it on, and never under Reduce
 * Motion; the feed's players wait for a tap. Opened at a comment from
 * Activity (#c-<id>), comments.js says whether it plays: a drawing answer
 * there draws itself instead.
 *
 * THE ⋯ SHEET (social.js's SocialSheet, as Make's): Bookmark first (Remove
 * bookmark once it is yours: the card says which; none on what is taken
 * down), Copy link, Share…,
 * signed in Mute @them (Unmute @them once muted: the card says which), Report
 * this post and, signed in, Block @them; or on your own Delete post. Report
 * and Delete each rise as a sheet of their own: Report into the site's own
 * queue (/report, the page's token, the Gallery's reasons and "A child's
 * safety"; piece 5), Delete asked once (then, on your own page, the post
 * folds away there and the site's toast says it is gone; anywhere else Home
 * says it went). Block is safety.js's sheet
 * (window.SocialSafety), and afterwards Home says so. Mute asks nothing:
 * mutes.js (window.SocialMute) folds their cards away and offers Undo.
 *
 * BOOKMARK asks nothing either (the bookmarks mock's A, the owner's "All
 * yes", Nov 14): a tap keeps the post for you (or takes it away), the sheet
 * goes down, every place on the page that shows it says so at once (its
 * data-marked: the next ⋯ says Remove bookmark), the site is told
 * (/p/<id>/bookmark, /b/<id>/bookmark, the page's token), and the site's
 * toast says "Bookmarked. It’s on your page, under Bookmarks." (or "Removed
 * from your bookmarks.") beside the ribbon, with Undo, clear of every ⋯ on
 * the page, the next press (mutes.js, window.SocialToast). Undo puts it back
 * as it was and says so, with no Undo of its own, the focus back on the ⋯.
 * One request at a time a post; taps made meanwhile are where it ends up. A
 * refusal puts it back and the toast says why, kindly. Signed out, the row
 * raises a small sheet that says how ("Bookmark this post?", the heart's
 * own), and nothing is kept. Nobody is told, and nothing counts them.
 *
 * REPOSTS (the reposts mock, the owner's "All yes", Nov 14): the row's
 * repost raises its own small sheet (#repostSheet, the ⋯'s shape): Repost,
 * or Undo repost once it is yours, and Quote; a drawing shown outside a post
 * has Quote alone, and to its maker Post it first (the owner's A, Nov 24),
 * which opens the composer with it attached (compose.js post). Repost asks
 * nothing more: the sheet goes down, every
 * place on the page that shows the post lights its repost (the small violet
 * ink) and its count moves at once, as the heart's does, the count fading
 * and the button growing round the arrows, which keep their place; the site
 * is told (/p/<id>/repost, the page's token) and its count is what stays.
 * No toast: Undo is the sheet's own row. One request at a time a post, taps
 * made meanwhile where it ends up; one that did not take goes back and the
 * site's toast says why, kindly. QUOTE asks the site for the post, small
 * (/p/<id>/quoted), and opens the composer with it under the words
 * (compose.js, window.SocialComposer.quote). Signed out, the repost raises
 * a small sheet that says how ("Repost this post?"), and nothing is done.
 *
 * TIMES are said in the person's own time: "35m" in the feed, "Nov 10 at
 * 8:20 PM" on a post's page (social.js's SocialWhen, with this page's
 * words); without the scripts, the day in UTC.
 *
 * The words are the page's ([data-word]): this file says nothing of its own.
 */
(function () {
  'use strict';
  var doc = document;
  var WORDS = {};
  /* Every word on the page (the ⋯ reads Block's and Mute's), then the
     posts' own over them ([data-post-words]): a profile holds your face's
     words too, some by the same names ("failed", "stale"), and each file
     says its own. */
  ['[data-word]', '[data-post-words] [data-word]'].forEach(function (sel) {
    Array.prototype.forEach.call(doc.querySelectorAll(sel), function (w) {
      WORDS[w.getAttribute('data-word')] = w.textContent;
    });
  });
  function say(key, vars) {
    var s = WORDS[key] || '';
    Object.keys(vars || {}).forEach(function (k) { s = s.split('{' + k + '}').join(vars[k]); });
    return s;
  }
  function tell(box, text) {
    if (!box) return;
    /* The page's own line is said where it can be seen (social.js SocialSay). */
    if (box === pageSay && window.SocialSay) { window.SocialSay(box, text); return; }
    box.textContent = text || '';
    box.hidden = !text;
  }
  var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
  var token = tokenMeta ? tokenMeta.getAttribute('content') : '';
  var reduced = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  var pageSay = doc.querySelector('[data-feed-say], [data-page-say]');

  function post(url, body, headers) {
    var h = { 'Content-Type': 'application/json' };
    Object.keys(headers || {}).forEach(function (k) { h[k] = headers[k]; });
    return fetch(url, { method: 'POST', credentials: 'same-origin', headers: h, body: JSON.stringify(body || {}) })
      .then(function (r) {
        return r.json().catch(function () { return {}; }).then(function (j) {
          if (!j || typeof j !== 'object') j = {};
          j.status = r.status;
          return j;
        });
      }, function () { return { error: 'network' }; });
  }
  function why(j) {
    if (!j) return say('failed');
    if (j.error === 'rejected' && j.message) return j.message;
    if (WORDS[j.error]) return say(j.error);
    if (j.status === 413) return say('too_big');
    if (j.status === 429) return say('limited');
    if (j.status === 403) return say('stale');
    if (j.status === 401) return say('signed_out');
    return say('failed');
  }

  /* ---- times, in the person's own -------------------------------------- */
  /* One way to say a time, social.js's (window.SocialWhen), for this page and
     for what arrives later: a comment (comments.js), a page of the feed. */
  var when = window.SocialWhen || function () {};
  when();

  /* ---- a post's link: copied, or the device's own share sheet ------------- */
  function absolute(url) { return new URL(url, window.location.href).href; }
  /* COPIED, AND THE ROW SAYS SO (the owner, Dec 25, of their own post's menu;
     social.js SocialCopied). It was said at the sheet's own foot, under
     Delete, out of sight on a phone. Where the browser won't copy, the sheet
     says the link itself, at its foot, which is always in view (.post-say). */
  function copy(url, box, row, said, spoken) {
    function byHand() { tell(box, say('copy_by_hand', { url: url })); }
    tell(box, '');
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(function () { window.SocialCopied(row, say(said || 'copied_row'), say(spoken || 'copied')); }, byHand);
    } else byHand();
  }
  function share(url, box, row) {
    if (navigator.share) {
      navigator.share({ url: url }).catch(function () { /* closed: nothing to say */ });
    } else copy(url, box, row, 'copied_share');
  }

  /* ---- the post a control belongs to ------------------------------------- */
  function postOf(el) {
    /* A COMMENT OR A REPLY IN ITS THREAD (the comment thread, step 3): its
       Repost and its Bookmark (comments.js has its ⋯), as a post's own. A
       comment's card out in the world is a card (data-kind c), below. */
    var cm = el.closest('.cm[data-comment], .cm-page[data-comment]');
    if (cm && !el.closest('.post-card')) {
      return { el: cm, id: cm.getAttribute('data-comment'), url: absolute(cm.getAttribute('data-url') || ''),
               skribl: '', mine: cm.hasAttribute('data-mine'), del: '', kind: 'c',
               handle: cm.getAttribute('data-handle') || '', first: cm.getAttribute('data-first') || '',
               muted: false, markable: cm.hasAttribute('data-markable'), marked: cm.hasAttribute('data-marked'),
               repost: cm.getAttribute('data-repost') || '', quoted: cm.getAttribute('data-quoted') || '' };
    }
    var p = el.closest('[data-post]') || doc.querySelector('.post-page[data-post]');
    if (!p) return null;
    return { el: p, id: p.getAttribute('data-post'), url: absolute(p.getAttribute('data-url')),
             skribl: p.getAttribute('data-skribl'), mine: p.hasAttribute('data-mine'),
             del: p.getAttribute('data-del'), kind: p.getAttribute('data-kind') || 'p',
             handle: p.getAttribute('data-handle') || '', first: p.getAttribute('data-first') || '',
             muted: p.hasAttribute('data-muted'), markable: p.hasAttribute('data-markable'),
             marked: p.hasAttribute('data-marked'), repost: p.getAttribute('data-repost') || '',
             quoted: p.getAttribute('data-quoted') || '',
             pinnable: p.hasAttribute('data-pinnable'), pinned: p.hasAttribute('data-pinned'),
             quiet: p.hasAttribute('data-quiet'), detachable: p.getAttribute('data-detachable'),
             edit: p.getAttribute('data-edit') || '', again: p.getAttribute('data-again') || '',
             studio: p.getAttribute('data-studio') || '', studioName: p.getAttribute('data-studio-name') || '',
             tell: p.getAttribute('data-tell') || '', front: p.getAttribute('data-front') || '' };
  }
  /* What a thing is, wherever the page shows it: a comment by its address,
     a post or a drawing by its card's (a drawing's is b-<its id>). */
  function keyOf(p) { return (p.kind === 'c' ? 'c:' : 'p:') + p.id; }
  /* WHAT THE SHEETS CALL IT ([data-kind-word]): "This post", or for a
     comment (the comment thread, step 3) "This comment", and the rows and
     sheets that name it the same way. */
  function kindWords(p) {
    var k = p && p.kind === 'c' ? 'c' : 'p';
    Array.prototype.forEach.call(doc.querySelectorAll('[data-kind-word]'), function (el) {
      var w = say('kw_' + el.getAttribute('data-kind-word') + '_' + k);
      if (w) el.textContent = w;
    });
  }

  /* ---- the ⋯ sheet, and Report and Delete -------------------------------- */
  var current = null;
  var menuWrap = doc.getElementById('postSheet');
  var reportWrap = doc.getElementById('reportSheet');
  var deleteWrap = doc.getElementById('deleteSheet');
  var menu = menuWrap && window.SocialSheet ? window.SocialSheet(menuWrap, { doorCloses: false }) : null;
  var report = reportWrap && window.SocialSheet
    ? window.SocialSheet(reportWrap, { doorCloses: false, ownTouch: '.post-note',
                                       first: function () { return reportWrap.querySelector('input[name=reason]'); } })
    : null;
  var del = deleteWrap && window.SocialSheet
    ? window.SocialSheet(deleteWrap, { doorCloses: false, first: function () { return deleteWrap.querySelector('[data-make-close]:not(.make-scrim):not(.make-grip)'); } })
    : null;
  /* BACK TO YOUR STUDIO (the owner's "Yes" to the mock's A, Dec 20): asked
     once, as Delete is, focus first on Keep it here. */
  var studioWrap = doc.getElementById('studioSheet');
  var studio = studioWrap && window.SocialSheet
    ? window.SocialSheet(studioWrap, { doorCloses: false, first: function () { return studioWrap.querySelector('[data-make-close]:not(.make-scrim):not(.make-grip)'); } })
    : null;
  var opener = null;

  /* HER SAY, WHO CAN DRAW BACK (the owner's "All yes to everything", Nov 20;
     _who.html): the card with Settings' pill, in the ⋯ of your own post that
     can be drawn back on (its card says what it is set to: data-who). */
  var whoCard = menuWrap ? menuWrap.querySelector('[data-who-card]') : null;
  var whoSw = whoCard ? whoCard.querySelector('[data-who-switch]') : null;
  var whoSay = whoCard ? whoCard.querySelector('[data-who-say]') : null;
  var SW = window.SocialSwitch;
  if (whoSw && SW) SW.watch(whoSw);
  function whoOf(p) { return p && p.mine && p.kind === 'p' ? p.el.getAttribute('data-who') : null; }
  /* WHO CAN QUOTE (Talking, mocked): the same pill, for a quote of it, on
     any post of her own (its card says: data-quote-by). */
  var qCard = menuWrap ? menuWrap.querySelector('[data-quote-by-card]') : null;
  var qSw = qCard ? qCard.querySelector('[data-quote-switch]') : null;
  var qSay = qCard ? qCard.querySelector('[data-quote-say]') : null;
  if (qSw && SW) SW.watch(qSw);
  function quoteOf(p) { return p && p.mine && p.kind === 'p' ? p.el.getAttribute('data-quote-by') : null; }
  var qBusy = false;
  function quoteSet(p, want) {
    var was = quoteOf(p);
    if (!was || want === was || qBusy) return;
    qBusy = true;
    SW.press(qSw, want, false);
    SW.says(qSay, want);
    tell(menuWrap.querySelector('[data-post-say]'), '');
    post(qCard.getAttribute('data-quote-url').replace('__ID__', encodeURIComponent(p.id)), { by: want }, { 'X-Social-CSRF': token })
      .then(function (j) {
        qBusy = false;
        if (!j.ok) {
          if (current === p) { SW.press(qSw, was, false); SW.says(qSay, was); tell(menuWrap.querySelector('[data-post-say]'), markWhy(j)); }
          return;
        }
        Array.prototype.forEach.call(doc.querySelectorAll('.post-card[data-post], .post-page[data-post]'), function (el) {
          if (el.getAttribute('data-post') === p.id && el.hasAttribute('data-quote-by')) el.setAttribute('data-quote-by', want);
        });
      });
  }
  /* WHO CAN COMMENT (B06: the owner's "Yes to all", Dec 18, to its mock):
     the same pill, for a comment or a reply, on her own post that takes
     words (its card says: data-comment-by). Every card of that post takes
     the choice, and her page's quiet line follows (social:commentby). */
  var cCard = menuWrap ? menuWrap.querySelector('[data-comment-by-card]') : null;
  var cSw = cCard ? cCard.querySelector('[data-comment-switch]') : null;
  var cSay = cCard ? cCard.querySelector('[data-comment-say]') : null;
  if (cSw && SW) SW.watch(cSw);
  function commentOf(p) { return p && p.mine && p.kind === 'p' ? p.el.getAttribute('data-comment-by') : null; }
  var cBusy = false;
  function commentSet(p, want) {
    var was = commentOf(p);
    if (!was || want === was || cBusy) return;
    cBusy = true;
    SW.press(cSw, want, false);
    SW.says(cSay, want);
    tell(menuWrap.querySelector('[data-post-say]'), '');
    post(cCard.getAttribute('data-comment-url').replace('__ID__', encodeURIComponent(p.id)), { by: want }, { 'X-Social-CSRF': token })
      .then(function (j) {
        cBusy = false;
        if (!j.ok) {
          if (current === p) { SW.press(cSw, was, false); SW.says(cSay, was); tell(menuWrap.querySelector('[data-post-say]'), markWhy(j)); }
          return;
        }
        Array.prototype.forEach.call(doc.querySelectorAll('.post-card[data-post], .post-page[data-post]'), function (el) {
          if (el.getAttribute('data-post') !== p.id || !el.hasAttribute('data-comment-by')) return;
          el.setAttribute('data-comment-by', want);
          el.dispatchEvent(new CustomEvent('social:commentby', { bubbles: true, detail: { by: want } }));
        });
      });
  }
  /* TAKE MY DRAWING OUT (Talking, mocked): on a quote of a post of yours
     (its card: data-detachable "in" or "out"). The quote's small card
     becomes a note, or comes back; the toast says it, with Undo. */
  function detachAct(p, out, opener, undoing) {
    var row = menuWrap.querySelector('[data-act="detach"]');
    post(row.getAttribute('data-detach').replace('__ID__', encodeURIComponent(p.id)), { out: out }, { 'X-Social-CSRF': token })
      .then(function (j) {
        if (!j.ok) { markSay(markWhy(j), null, MARK_WAIT); return; }
        Array.prototype.forEach.call(doc.querySelectorAll('.post-card[data-post], .post-page[data-post]'), function (el) {
          if (el.getAttribute('data-post') !== p.id) return;
          el.setAttribute('data-detachable', out ? 'out' : 'in');
          var q = el.querySelector('[data-quote-card]');
          if (!q) return;
          if (out) {
            if (!q._dtWas) q._dtWas = q.outerHTML;
            var n = doc.createElement('p');
            n.className = 'qt-card is-gone';
            n.setAttribute('data-quote-card', '');
            n._dtWas = q._dtWas;
            n.textContent = say('dt_note');
            q.replaceWith(n);
          } else if (q._dtWas) {
            var box = doc.createElement('div');
            box.innerHTML = q._dtWas;
            q.replaceWith(box.firstChild);
          } else if (el.getAttribute('data-url')) {
            /* Taken out before this page came: its card is asked of the
               quote's own page, as the site draws it now. */
            fetch(el.getAttribute('data-url'), { credentials: 'same-origin' })
              .then(function (r) { return r.ok ? r.text() : ''; })
              .then(function (html) {
                var got = new DOMParser().parseFromString(html, 'text/html')
                  .querySelector('[data-post="' + p.id + '"] [data-quote-card]');
                if (got && q.isConnected && !got.classList.contains('is-gone')) q.replaceWith(doc.importNode(got, true));
              });
          }
        });
        markSay(say(out ? 'dt_done' : 'dt_undone'), undoing ? null : function () {
          if (opener && opener.isConnected) opener.focus({ preventScroll: true });
          detachAct(p, !out, opener, true);
        }, MARK_WAIT, true);
      });
  }
  function whoShow(by, first) {
    if (!whoSw || !SW) return;
    SW.press(whoSw, by, first);
    SW.says(whoSay, by);
  }

  doc.addEventListener('click', function (e) {
    /* The ⋯, or on your own post's page the quiet line's Change (who can
       draw back): the same sheet, and focus back on what was pressed. */
    var m = e.target.closest('[data-post-menu], [data-who-change]');
    if (m && menu) {
      e.preventDefault();
      current = postOf(m);
      if (!current) return;
      opener = m;
      kindWords(current);
      Array.prototype.forEach.call(menuWrap.querySelectorAll('[data-mine-only]'), function (b) { b.hidden = !current.mine; });
      Array.prototype.forEach.call(menuWrap.querySelectorAll('[data-theirs]'), function (b) { b.hidden = current.mine; });
      var who = menuWrap.querySelector('[data-block-who]');
      if (who) who.textContent = say('block_who', { handle: current.handle });
      /* BOOKMARK (bookmarks): Bookmark, or Remove bookmark with its ribbon
         filled, as the card says; none on what is taken down. */
      var bm = menuWrap.querySelector('[data-act="bookmark"]');
      if (bm) {
        bm.hidden = !current.markable;
        bm.classList.toggle('is-marked', current.marked);
        bm.querySelector('[data-bm-words]').textContent = say(current.marked ? 'bm_remove' : 'bm_add');
      }
      /* PIN THIS POST (pins.py): on your own post alone, Pin to your page,
         or Unpin from your page once it is the one. */
      var pn = menuWrap.querySelector('[data-act="pin"]');
      if (pn) {
        pn.hidden = !(current.pinnable && current.kind === 'p');
        pn.querySelector('[data-pin-words]').textContent = say(current.pinned ? 'pin_remove' : 'pin_add');
      }
      /* QUIET THIS POST (quiet.py): on any post, or Hear about this post
         again once it is quiet, as the card says. */
      var qt = menuWrap.querySelector('[data-act="quiet"]');
      if (qt) {
        qt.hidden = !(current.kind === 'p' && menuWrap.hasAttribute('data-quiet'));
        qt.querySelector('[data-quiet-name]').textContent = say(current.quiet ? 'qt_remove' : 'qt_add');
        qt.querySelector('[data-quiet-say]').textContent = say(current.quiet ? 'qt_remove_say' : 'qt_add_say');
      }
      /* COPY DRAWING LINK: on a post or a drawing with a drawing (its card's
         data-skribl), never a comment's row here. */
      var ca = menuWrap.querySelector('[data-act="copy-art"]');
      if (ca) ca.hidden = !(current.skribl && current.kind !== 'c' && menuWrap.hasAttribute('data-art-link'));
      /* WHAT IT IS CALLED: a drawing, or its words where they are in front, or all there is of it (its card's data-front). */
      Array.prototype.forEach.call(menuWrap.querySelectorAll('[data-of-drawing]'), function (e) {
        e.textContent = e.getAttribute(current.front === 'alone' && e.hasAttribute('data-of-alone') ? 'data-of-alone' : current.front && e.hasAttribute('data-of-words') ? 'data-of-words' : 'data-of-drawing');
      });
      /* EDIT POST: on your own post, not taken down (its card's data-edit). */
      var ed = menuWrap.querySelector('[data-act="edit"]');
      if (ed) ed.hidden = !(current.mine && current.edit && current.kind === 'p');
      /* DESCRIBE IT: on your own drawing, not taken down (its card's data-tell). */
      var tl = menuWrap.querySelector('[data-act="describe"]');
      if (tl) tl.hidden = !(current.mine && current.tell && tellSheet);
      /* BACK TO YOUR STUDIO: where Post again is, your own drawing in a post
         (its card's data-studio). */
      var bs = menuWrap.querySelector('[data-act="studio"]');
      if (bs) bs.hidden = !(current.studio && current.mine && current.kind === 'p' && studio);
      var dt = menuWrap.querySelector('[data-act="detach"]');
      if (dt) {
        dt.hidden = !current.detachable;
        dt.querySelector('[data-detach-words]').textContent = say(current.detachable === 'out' ? 'dt_back' : 'dt_out');
      }
      /* MUTE (mutes): Mute @them, or Unmute @them, as the card says. */
      var mu = menuWrap.querySelector('[data-act="mute"]');
      if (mu) {
        mu.setAttribute('data-muted', current.muted ? 'true' : 'false');
        mu.querySelector('[data-mute-name]').textContent = say(current.muted ? 'mu_unmute' : 'mu_mute', { handle: current.handle });
        mu.querySelector('[data-mute-say]').textContent = say(current.muted ? 'mu_say_un' : 'mu_say');
      }
      tell(menuWrap.querySelector('[data-post-say]'), '');
      window.SocialCopied.back();
      var by = whoOf(current), qby = quoteOf(current), cby = commentOf(current);
      if (whoCard) whoCard.hidden = !by || !SW;
      if (cCard) cCard.hidden = !cby || !SW;
      if (qCard) qCard.hidden = !qby || !SW;
      menu.open(m);
      /* Placed once the sheet is laid out (it is, from here on: it rises by
         a transform, which moves no box inside it). */
      if (by) whoShow(by, true);
      if (cby && cSw) { SW.press(cSw, cby, true); SW.says(cSay, cby); }
      if (qby && qSw) { SW.press(qSw, qby, true); SW.says(qSay, qby); }
      return;
    }
  });

  /* A TAP ON THE PILL IS THE CHANGE, as in Settings: nothing to confirm. The
     tint slides and the line under it says what the choice means at once;
     the site is told (/p/<id>/drawback-by), and if that fails the pill goes
     back to where it was and the sheet says why (a bookmark's own words for
     a failure, which say nothing of bookmarks). Every card of that post on
     the page takes the choice, and its page's quiet line follows
     (social:who, below). One request at a time: what is asked meanwhile is
     where it ends up. */
  var whoBusy = false, whoNext = null;
  function whoSet(p, want) {
    var was = whoOf(p);
    if (!was || want === was) return;
    if (whoBusy) { whoNext = want; whoShow(want, false); return; }
    whoBusy = true;
    whoShow(want, false);
    tell(menuWrap.querySelector('[data-post-say]'), '');
    post(whoCard.getAttribute('data-who-url').replace('__ID__', encodeURIComponent(p.id)), { by: want }, { 'X-Social-CSRF': token })
      .then(function (j) {
        whoBusy = false;
        var next = whoNext;
        whoNext = null;
        if (!j.ok) {
          if (current === p) { whoShow(was, false); tell(menuWrap.querySelector('[data-post-say]'), markWhy(j)); }
          return;
        }
        Array.prototype.forEach.call(doc.querySelectorAll('.post-card[data-post], .post-page[data-post]'), function (el) {
          if (el.getAttribute('data-post') !== p.id || !el.hasAttribute('data-who')) return;
          el.setAttribute('data-who', want);
          el.dispatchEvent(new CustomEvent('social:who', { bubbles: true, detail: { by: want } }));
        });
        if (next && next !== want) whoSet(p, next);
      });
  }
  /* ON HER OWN POST'S PAGE, the quiet line follows the pill: what it is set
     to while that is not Everyone, and nothing at Everyone. */
  doc.addEventListener('social:who', function (e) {
    var page = e.target && e.target.closest ? e.target.closest('.post-page') : null;
    var note = page ? page.querySelector('[data-db-who]') : null;
    if (!note) return;
    var by = e.detail && e.detail.by, w = note.querySelector('[data-db-who-words]');
    var text = w ? w.getAttribute('data-says-' + by) : '';
    if (w && text) w.textContent = text;
    note.hidden = !text;
  });
  /* ...and so does the comments' (B06; _who.html comment_note). */
  doc.addEventListener('social:commentby', function (e) {
    var page = e.target && e.target.closest ? e.target.closest('.post-page') : null;
    var note = page ? page.querySelector('[data-cm-who]') : null;
    if (!note) return;
    var by = e.detail && e.detail.by, w = note.querySelector('[data-cm-who-words]');
    var text = w ? w.getAttribute('data-says-' + by) : '';
    if (w && text) w.textContent = text;
    note.hidden = !text;
  });

  /* EDIT POST (DECISIONS.md, "Edit post, built"; the owner's "all yes, build
     it", Dec 9): the sheet goes down, what the edit opens with is asked of
     the site (posts.post_edit_info), and the composer opens it where the
     post was made (compose.js EDITING): Make for a post with words, the Pad
     or Flip for art. Asked and not answered, the sheet's own line says so. */
  var editing = false;
  function editAct(p, row) {
    if (editing || !window.SocialComposer || !window.SocialComposer.edit) return;
    editing = true;
    var box = menuWrap.querySelector('[data-post-say]');
    fetch(p.edit, { credentials: 'same-origin', headers: { 'Accept': 'application/json' } })
      .then(function (r) { return r.json().catch(function () { return {}; }); }, function () { return {}; })
      .then(function (j) {
        editing = false;
        if (!j || !j.ok) { tell(box, say('edit_failed')); return; }
        menu.close(true);
        window.SocialComposer.edit(j, opener || row);
      });
  }

  /* DESCRIBE IT (the owner's Yes to "Describe a drawing", Dec 30; Skribl's telling.py): what a drawing of yours that is posted shows, in a few
     words, for somebody who can't see it. The same small place as on the editors' Post sheet (Skribl's lib/describe.js), by the site's own sheet:
     the picture its card shows, a box, and Done.
     THERE IS NO CANCEL AND NOTHING TO LOSE. Closed in any way, what was written goes (/p/<id>/told, /b/<id>/told), and the toast says it did; the
     players of it on the page say the new words at once. As it is typed it is kept on this device, under the address it goes to (the drawing's own
     id is another once its post is edited), until the site has it: so words that did not go, and half of a sentence from an app that was put away,
     are in the box the next time, and its line says so. BUT THOSE ARE ONLY SHOWN: closed again without a key pressed, nothing goes, for what the
     site has may be whole, and newer; a key, or Done, says they are what was meant. One goes at a time, in the order they were written. */
  var tellWrap = doc.getElementById('tellSheet'), tellBox = tellWrap && tellWrap.querySelector('textarea');
  var tellSays = doc.getElementById('tellSays'), telling = null, UNSENT = 'blooby.told.', going = {}, sent = Promise.resolve();
  var tellSheet = tellWrap && window.SocialSheet ? window.SocialSheet(tellWrap, { doorCloses: false, ownTouch: '.post-note', first: function () { return tellBox; }, onSettled: tellSend }) : null;
  if (tellSheet && window.SocialKeyboard) window.SocialKeyboard(tellWrap, 'ask-kb', function () { return tellSheet.isOpen(); });
  /* What this device has that the site has not, for a fortnight: { t, at }. */
  function unsent(to, words) {
    try {
      var L = window.localStorage, k = UNSENT + to, old = Date.now() - 14 * 864e5, read = function (x) { try { return JSON.parse(L.getItem(x)) || {}; } catch (e) { return {}; } };
      if (words === null) L.removeItem(k);
      else if (words !== undefined) L.setItem(k, JSON.stringify({ t: words, at: Date.now() }));
      else {
        Object.keys(L).forEach(function (x) { if (x.indexOf(UNSENT) === 0 && !(read(x).at > old)) L.removeItem(x); });
        words = read(k).t;
        return typeof words === 'string' ? words : null;
      }
    } catch (e) { /* no room, or not allowed: they are in the box */ }
    return null;
  }
  function tidy(words) { return words.replace(/\s+/g, ' ').trim(); }
  function tellLeft() {
    var n = tellBox.maxLength - tellBox.value.length;
    tellSays.textContent = tellSays.getAttribute('data-says') + (n > 60 ? '' : ' ' + (n > 0 ? tellSays.getAttribute('data-left').split('{n}').join(n) : tellSays.getAttribute('data-most')));
  }
  /* A PHONE'S KEYBOARD TALLER THAN THE ONE IT IS LAID OUT FOR: the drawing gives that much back, once, and has that size from then on (as Skribl's
     lib/describe.js does), so the box and Done are over the keys whatever they are. */
  var TELL_FIT = 'blooby.tell';
  function tellFit() {
    var s = tellSheet.sheet, b = tellWrap.querySelector('[data-tell-pic] > *'), more = tellSheet.isOpen() && tellWrap.style.getPropertyValue('--ask-kb') ? s.scrollHeight - s.clientHeight : 0;
    if (more <= 1 || !b) return;
    var h = Math.max(48, b.offsetHeight - more);
    s.style.setProperty('--tell-high', h + 'px');
    try { window.localStorage.setItem(TELL_FIT, JSON.stringify({ w: window.innerWidth, h: h })); } catch (e) { /* asked again the next time */ }
  }
  function tellOpen(p, opener) {
    var box = p.el.querySelector('.skribl-inline'), img = box && !box.hasAttribute('data-skribl-wrap') && box.querySelector('img.skribl-inline-poster');
    var pic = tellWrap.querySelector('[data-tell-pic]'), was = unsent(p.tell);
    /* `had`: what the site has, or will once what was sent is there; `meant`: somebody wrote, or pressed Done. */
    telling = { p: p, had: p.tell in going ? going[p.tell] : p.el.getAttribute('data-told') || '', meant: false };
    /* (Its picture as its card shows it, laid out by the player's own box; none for a wrapped one, whose paper is not what is in it.) */
    pic.textContent = '';
    pic.hidden = !img;
    if (img) {
      var b = doc.createElement('span'), i = img.cloneNode(false);
      b.className = 'skribl-inline is-shaped';
      b.style.cssText = box.style.cssText;
      i.loading = 'eager';
      b.appendChild(i);
      pic.appendChild(b);
    }
    tellBox.value = was !== null ? was : telling.had;
    tellLeft();
    if (tidy(tellBox.value) !== telling.had) tellSays.textContent = tellSays.getAttribute('data-off');
    var fit = null;
    try { fit = JSON.parse(window.localStorage.getItem(TELL_FIT)); } catch (e) { /* the size it has by itself */ }
    if (fit && fit.w === window.innerWidth) tellSheet.sheet.style.setProperty('--tell-high', fit.h + 'px'); else tellSheet.sheet.style.removeProperty('--tell-high');
    tellSheet.open(opener);
    [500, 1200].forEach(function (ms) { setTimeout(tellFit, ms); });
    tellBox.setSelectionRange(tellBox.value.length, tellBox.value.length);
  }
  if (tellBox) {
    tellBox.addEventListener('input', function () { tellLeft(); if (telling) { telling.meant = true; unsent(telling.p.tell, tellBox.value); } });
    tellWrap.querySelector('button').addEventListener('click', function () { if (telling) telling.meant = true; });
  }
  function tellSend() {
    var t = telling, words = tidy(tellBox.value), to = t && t.p.tell;
    telling = null;
    if (!t || !t.meant) return;
    if (words === t.had) { unsent(to, null); return; }
    going[to] = words;
    sent = sent.then(function () { return post(to, { told: words }, { 'X-Social-CSRF': token }); }).then(function (j) {
      if (going[to] === words) delete going[to];
      if (!j.ok) {
        if (telling && telling.p.tell === to) telling.had = t.p.el.getAttribute('data-told') || '';      // (open again: it is not there after all)
        markSay(markWhy(j) + ' ' + say('tell_kept'), null, 0, true);
        return;
      }
      if (tidy(unsent(to) || '') === words) unsent(to, null);      // (and not what has been written since)
      Array.prototype.forEach.call(doc.querySelectorAll('[data-told][data-skribl]'), function (el) {
        if (el.getAttribute('data-skribl') === j.skribl || el === t.p.el) el.setAttribute('data-told', j.told);
      });
      Array.prototype.forEach.call(doc.querySelectorAll('.skribl-inline[data-skribl-id]'), function (el) {
        if (el.getAttribute('data-skribl-id') === j.skribl) el.dispatchEvent(new CustomEvent('skribl:told', { detail: j.heard }));
      });
      markSay(say(j.told ? 'tell_done' : 'tell_off'), null, 0, true);
    });
  }

  /* A WHO CAN... PILL SAYS WHAT IT DOES IN THE LINE UNDER IT, and a pill at the screen's foot had that line under the edge (on her own drawing the menu is
     a row longer since Describe it): its card is brought up whole as it is pressed. */
  function whole(pill) {
    var s = menu.sheet, more = pill.closest('.post-acts').getBoundingClientRect().bottom + parseFloat(getComputedStyle(s).paddingBottom) - s.getBoundingClientRect().bottom;
    if (more > 0) s.scrollBy({ top: more, behavior: reduced && reduced.matches ? 'auto' : 'smooth' });
  }

  if (menuWrap) {
    menuWrap.addEventListener('click', function (e) {
      var c = e.target.closest('[data-who-card] [data-choice]');
      if (c && current) { whoSet(current, c.getAttribute('data-choice')); whole(c); return; }
      var qc = e.target.closest('[data-quote-by-card] [data-choice]');
      if (qc && current) { quoteSet(current, qc.getAttribute('data-choice')); whole(qc); return; }
      var cc = e.target.closest('[data-comment-by-card] [data-choice]');
      if (cc && current) { commentSet(current, cc.getAttribute('data-choice')); whole(cc); return; }
      var a = e.target.closest('[data-act]');
      if (!a || !current) return;
      var act = a.getAttribute('data-act'), box = menuWrap.querySelector('[data-post-say]');
      if (act === 'copy') copy(current.url, box, a);
      /* The drawing's own link (Skribl's page for it, at this address). */
      else if (act === 'copy-art' && current.skribl) {
        copy(absolute(menuWrap.getAttribute('data-art-link').replace('__ID__', encodeURIComponent(current.skribl))), box, a, null, current.front ? 'copied_bloob' : 'copied_art');
      }
      else if (act === 'share') share(current.url, box, a);
      else if (act === 'bookmark') {
        if (markOut) {
          /* Signed out: the small sheet that says how. */
          menu.close(true);
          markOut.open(opener);
        } else if (menuWrap.hasAttribute('data-bookmark-p')) {
          /* Nothing asked first: the sheet goes down, focus back on the ⋯. */
          menu.close();
          markAct(current, !current.marked, opener, false);
        }
      }
      else if (act === 'edit' && current.mine && current.edit) editAct(current, a);
      else if (act === 'describe' && current.tell && tellSheet) {
        menu.close(true);
        tellOpen(current, opener);
      }
      else if (act === 'detach' && current.detachable) {
        menu.close();
        detachAct(current, current.detachable !== 'out', opener, false);
      }
      else if (act === 'quiet' && menuWrap.hasAttribute('data-quiet')) {
        /* Nothing asked first: the sheet goes down, focus back on the ⋯. */
        menu.close();
        quietAct(current, !current.quiet, opener, false);
      }
      else if (act === 'pin' && menuWrap.hasAttribute('data-pin')) {
        /* Nothing asked first: the sheet goes down, focus back on the ⋯. */
        menu.close();
        pinAct(current, !current.pinned, opener, false);
      }
      else if (act === 'report' && report) {
        menu.close(true);
        resetReport();
        report.open(opener);
      } else if (act === 'block' && window.SocialSafety) {
        menu.close(true);
        window.SocialSafety.block(current.handle, opener);
      } else if (act === 'mute' && window.SocialMute) {
        /* Nothing asked first: the sheet goes down, focus back on the ⋯. */
        menu.close();
        window.SocialMute.act({ handle: current.handle, first: current.first, muted: current.muted, opener: opener });
      } else if (act === 'delete' && current.kind === 'c') {
        /* A COMMENT'S CARD (the comment thread, step 3): gone at once, as in
           its thread (comments.js), and the card folds away where it was. */
        var was = current;
        a.disabled = true;
        tell(box, say('deleting'));
        post(was.del, {}, { 'X-Social-CSRF': token }).then(function (j) {
          a.disabled = false;
          if (!j.ok) { tell(box, why(j)); return; }
          tell(box, '');
          menu.close(true);
          foldAway(was.el, say('deleted_c'));
        });
      } else if (act === 'studio' && studio && current.studio) {
        menu.close(true);
        tell(studioWrap.querySelector('[data-studio-say]'), '');
        /* Its name where it has one (an art post's title), as text. */
        var lede = studioWrap.querySelector('[data-studio-lede]');
        lede.textContent = current.studioName
          ? lede.getAttribute('data-named').split('{name}').join(current.studioName)
          : lede.getAttribute('data-it');
        studio.open(opener);
      } else if (act === 'delete' && del) {
        menu.close(true);
        tell(deleteWrap.querySelector('[data-delete-say]'), '');
        /* A drawing shown outside a post has no words to lose. */
        deleteWrap.querySelector('[data-lede-p]').hidden = current.kind === 's';
        deleteWrap.querySelector('[data-lede-s]').hidden = current.kind !== 's';
        del.open(opener);
      }
    });
  }

  /* ---- BOOKMARKS ----------------------------------------------------------- */
  var markOutWrap = doc.getElementById('bookmarkOutSheet');
  var markOut = markOutWrap && window.SocialSheet ? window.SocialSheet(markOutWrap, {
    doorCloses: false, first: function () { return markOutWrap.querySelector('.post-sheet-acts [data-make-close]'); }
  }) : null;
  /* The toast waits for the sheet to go (0.3s from the tap, as Mute's), and
     keeps clear of every ⋯ on the page: the next press. */
  var MARK_WAIT = 300, MENUS = '[data-post-menu], [data-cm-menu]';
  function markUrl(p) {
    var tpl = menuWrap.getAttribute(p.kind === 's' ? 'data-bookmark-s' : p.kind === 'c' ? 'data-bookmark-c' : 'data-bookmark-p') || '';
    return tpl.replace('__ID__', encodeURIComponent(p.kind === 's' ? p.skribl : p.id));
  }
  /* Every place on the page that shows it (its card, its own page; a
     comment in its thread too) says whether it is yours, so the next ⋯ says
     it. */
  function markShow(p, on) {
    var k = keyOf(p);
    Array.prototype.forEach.call(doc.querySelectorAll('.post-card[data-post], .post-page[data-post], .cm[data-comment], .cm-page[data-comment]'), function (el) {
      var o = postOf(el);
      if (!o || keyOf(o) !== k) return;
      if (on) el.setAttribute('data-marked', ''); else el.removeAttribute('data-marked');
    });
  }
  function markWhy(j) {
    if (j && j.error && WORDS['bm_' + j.error]) return say('bm_' + j.error);
    if (j && j.status === 429) return say('bm_limited');
    if (j && j.status === 401) return say('bm_signed_out');
    if (j && j.status === 403) return say('bm_stale');
    if (j && j.status === 404) return say('bm_gone');
    return say('bm_failed');
  }
  function markSay(text, undo, wait, plain) {
    if (window.SocialToast) window.SocialToast.rise(text, plain ? { undo: undo || null, wait: wait, clear: MENUS, plain: true }
                                                              : { undo: undo || null, wait: wait, clear: MENUS, icon: 'mark' });
    else tell(pageSay, text);
  }
  /* `want`: kept (true) or taken away. One request at a time a post: what is
     asked meanwhile is where it ends up. `undoing`: an Undo, which says what
     happened with no Undo of its own and gives the ⋯ its focus back. */
  var marks = {};
  function markAct(p, want, opener, undoing) {
    var key = p.kind + ':' + p.id, st = marks[key] || (marks[key] = { busy: false });
    st.want = want;
    st.p = p;
    st.opener = opener;
    st.undoing = !!undoing;
    markShow(p, want);
    if (!st.busy) markSend(st, Date.now());
  }
  function markSend(st, t0) {
    var want = st.want, p = st.p;
    st.busy = true;
    post(markUrl(p), { bookmarked: want }, { 'X-Social-CSRF': token }).then(function (j) {
      st.busy = false;
      if (j.ok && st.want !== want) { markSend(st, t0); return; }
      var wait = Math.max(0, MARK_WAIT - (Date.now() - t0));
      if (j.ok) {
        markSay(say(want ? 'bm_added' : 'bm_removed'), st.undoing ? null : function () {
          if (st.opener && st.opener.isConnected) st.opener.focus({ preventScroll: true });
          markAct(p, !want, st.opener, true);
        }, wait);
        return;
      }
      st.want = !want;
      markShow(p, !want);
      markSay(markWhy(j), null, wait);
    });
  }

  /* PIN THIS POST (pins.py; the Pin mock's A, the owner's "all yes", Nov
     25): one of your own posts first on your page. A tap pins it (or takes
     it away), the sheet goes down, every place on the page that shows it
     says so at once (data-pinned: the next ⋯ says Unpin), and the post that
     was pinned before (`was`) is told it is not; the site's toast says what
     happened, with Undo, which puts back what was. One request at a time:
     a tap made while one is out is let go. A refusal puts it back, and the
     toast says why in a bookmark's words, which name no bookmark. */
  function pinShow(id, on) {
    Array.prototype.forEach.call(doc.querySelectorAll('.post-card[data-post], .post-page[data-post]'), function (el) {
      var o = postOf(el);
      if (!o || o.kind !== 'p' || o.id !== id) return;
      if (on) el.setAttribute('data-pinned', ''); else el.removeAttribute('data-pinned');
    });
  }
  /* QUIET THIS POST (quiet.py): every place on the page that shows it. */
  function quietShow(id, on) {
    Array.prototype.forEach.call(doc.querySelectorAll('.post-card[data-post], .post-page[data-post]'), function (el) {
      var o = postOf(el);
      if (!o || o.kind !== 'p' || o.id !== id) return;
      if (on) el.setAttribute('data-quiet', ''); else el.removeAttribute('data-quiet');
    });
  }
  var quietBusy = false;
  function quietAct(p, want, opener, undoing) {
    if (quietBusy) return;
    quietBusy = true;
    var t0 = Date.now();
    quietShow(p.id, want);
    post(menuWrap.getAttribute('data-quiet').replace('__ID__', encodeURIComponent(p.id)), { quiet: want }, { 'X-Social-CSRF': token })
      .then(function (j) {
        quietBusy = false;
        var wait = Math.max(0, MARK_WAIT - (Date.now() - t0));
        if (!j.ok) {
          quietShow(p.id, !want);
          markSay(markWhy(j), null, wait);
          return;
        }
        markSay(say(want ? 'qt_done' : 'qt_undone'), undoing ? null : function () {
          if (opener && opener.isConnected) opener.focus({ preventScroll: true });
          quietAct(p, !want, opener, true);
        }, wait, true);
      });
  }
  var pinBusy = false;
  function pinAct(p, want, opener, undoing) {
    if (pinBusy) return;
    pinBusy = true;
    var t0 = Date.now();
    pinShow(p.id, want);
    post(menuWrap.getAttribute('data-pin').replace('__ID__', encodeURIComponent(p.id)), { pinned: want }, { 'X-Social-CSRF': token })
      .then(function (j) {
        pinBusy = false;
        var wait = Math.max(0, MARK_WAIT - (Date.now() - t0));
        if (!j.ok) {
          pinShow(p.id, !want);
          markSay(markWhy(j), null, wait);
          return;
        }
        var was = want && j.was ? j.was : null;
        if (was) pinShow(was, false);
        var text = say(want ? (was ? 'pin_moved' : 'pin_added') : 'pin_removed');
        markSay(text, undoing ? null : function () {
          if (opener && opener.isConnected) opener.focus({ preventScroll: true });
          /* Undo puts back what was: the other pin, or none, or this one. */
          if (was) pinAct({ kind: 'p', id: was }, true, opener, true);
          else pinAct(p, !want, opener, true);
        }, wait, true);
      });
  }

  /* A COMMENT'S ⋯ IN ITS THREAD (comments.js; the comment thread, step 3):
     its Bookmark is this one, the toast and Undo the post's. Signed out, the
     small sheet that says how. */
  window.SocialMark = {
    out: !!markOut,
    act: function (el, from) {
      var p = postOf(el);
      if (!p) return;
      kindWords(p);
      if (markOut) { markOut.open(from); return; }
      if (menuWrap && menuWrap.hasAttribute('data-bookmark-c')) markAct(p, !p.marked, from, false);
    }
  };

  /* ---- REPOSTS ------------------------------------------------------------- */
  var rpWrap = doc.getElementById('repostSheet');
  var rpSheet = rpWrap && window.SocialSheet ? window.SocialSheet(rpWrap, { doorCloses: false }) : null;
  var rpOutWrap = doc.getElementById('repostOutSheet');
  var rpOut = rpOutWrap && window.SocialSheet ? window.SocialSheet(rpOutWrap, {
    doorCloses: false, first: function () { return rpOutWrap.querySelector('.post-sheet-acts [data-make-close]'); }
  }) : null;
  var rpNow = null, rpFrom = null;
  var GLIDE = { duration: 220, easing: 'cubic-bezier(0.2, 0.8, 0.2, 1)' };
  function still() { return !!(reduced && reduced.matches); }
  /* Every repost on the page for it (its cards, its own page's row; a
     comment's row in its thread, and on its own page). */
  function rpButtons(p) {
    var k = keyOf(p);
    return Array.prototype.filter.call(doc.querySelectorAll('.post-card[data-post] .post-row .rp-btn, .post-page[data-post] > .post-row .rp-btn, .cm-acts .rp-btn, .cm-page > .cm-row .rp-btn'),
      function (b) { var o = postOf(b); return !!o && keyOf(o) === k; });
  }
  /* WHAT MOVES, GLIDES (the heart's own, likes.js): a count that comes or
     goes fades, and the button grows or shrinks round the arrows, which keep
     their place, what follows it in the row moving along a frame at a time;
     under Reduce Motion it fades where it sits. */
  function rpGrow(b, change) {
    var w0 = b.getBoundingClientRect().width;
    if (b._grow) b._grow.cancel();
    change();
    var w1 = b.getBoundingClientRect().width;
    if (still() || !b.animate || Math.abs(w1 - w0) < 0.5) return;
    b.style.overflow = 'hidden';
    var a = b._grow = b.animate([{ width: w0 + 'px' }, { width: w1 + 'px' }], GLIDE);
    a.onfinish = a.oncancel = function () { if (b._grow === a) { b._grow = null; b.style.overflow = ''; } };
  }
  /* As likes.js's fade: its end hands `done` the fade itself, so one that
     puts away its own effect never puts away a fade begun since. */
  function rpFade(el, from, to, done) {
    if (!el.animate) { if (done) done(); return null; }
    var a = el.animate([{ opacity: from }, { opacity: to }], { duration: to ? 200 : 150, easing: 'ease', fill: 'forwards' });
    a.onfinish = function () { if (done) done(a); };
    return a;
  }
  function rpCount(b, n) {
    var span = b.querySelector('.rp-n');
    if (n > 0) {
      if (span) {
        span.textContent = String(n);
        if (span._going) {
          var was = parseFloat(getComputedStyle(span).opacity);
          span._going.cancel();
          span._going = null;
          rpFade(span, isFinite(was) ? was : 0, 1, function (a) { if (a) a.cancel(); });
        }
        return;
      }
      span = doc.createElement('span');
      span.className = 'rp-n';
      span.textContent = String(n);
      rpGrow(b, function () { b.appendChild(span); b.classList.remove('is-zero'); });
      rpFade(span, 0, 1, function (a) { if (a) a.cancel(); });
    } else if (span && !span._going) {
      span._going = rpFade(span, 1, 0, function () {
        if (!span._going) return;
        span._going = null;
        rpGrow(b, function () { span.remove(); b.classList.add('is-zero'); });
      });
      if (!span._going) { span.remove(); b.classList.add('is-zero'); }
    }
  }
  function rpShow(p, on, n) {
    rpButtons(p).forEach(function (b) {
      b.classList.toggle('is-on', on);
      rpCount(b, n);
      b.setAttribute('aria-label', say(on ? 'rp_reposted' : 'rp_repost')
        + (n > 0 ? ', ' + say(n === 1 ? 'rp_one' : 'rp_many', { n: n }) : ''));
    });
  }
  var rps = {};
  function rpState(p, b) {
    var st = rps[keyOf(p)];
    if (!st) {
      var span = b && b.querySelector('.rp-n'), on = !!b && b.classList.contains('is-on');
      var n = span ? parseInt(span.textContent, 10) || 0 : 0;
      st = rps[keyOf(p)] = { on: on, n: n, sure: on, sureN: n, busy: false, p: p };
    }
    return st;
  }
  function rpWhy(j) {
    if (j && j.error && WORDS['rp_' + j.error]) return say('rp_' + j.error);
    if (j && j.status === 429) return say('rp_limited');
    if (j && j.status === 401) return say('rp_signed_out');
    if (j && j.status === 403) return say('rp_stale');
    if (j && j.status === 404) return say('rp_gone');
    return say('rp_failed');
  }
  function rpSay(text) {
    if (window.SocialToast) window.SocialToast.rise(text, { plain: true, wait: 300, clear: '[data-repost-menu], ' + MENUS });
    else tell(pageSay, text);
  }
  function rpAct(p, want) {
    var st = rpState(p, rpButtons(p)[0]);
    if (st.on !== want) {
      st.on = want;
      st.n = Math.max(0, st.n + (want ? 1 : -1));
    }
    rpShow(p, st.on, st.n);
    rpSend(st);
  }
  function rpSend(st) {
    if (st.busy) return;           /* its answer sends again if a tap changed what they want */
    st.busy = true;
    var want = st.on;
    post(st.p.repost, { reposted: want }, { 'X-Social-CSRF': token }).then(function (j) {
      st.busy = false;
      if (j.ok) {
        st.sure = !!j.reposted;
        st.sureN = +j.n || 0;
        if (st.on !== want) { rpSend(st); return; }
        st.on = st.sure;
        st.n = st.sureN;
        rpShow(st.p, st.on, st.n);
        return;
      }
      st.on = st.sure;
      st.n = st.sureN;
      rpShow(st.p, st.on, st.n);
      rpSay(rpWhy(j));
    });
  }
  /* QUOTE: the post, small, from the site, then the composer with it under
     the words; the sheet goes down as it is asked for. */
  var quoting = false;
  function quote(p, from) {
    if (quoting || !p.quoted || !window.SocialComposer || !window.SocialComposer.quote) return;
    quoting = true;
    rpSheet.close(true);
    fetch(p.quoted, { credentials: 'same-origin' })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { j.status = r.status; return j; }); },
            function () { return { error: 'network' }; })
      .then(function (j) {
        quoting = false;
        if (j && typeof j.html === 'string' && j.status === 200) {
          window.SocialComposer.quote({ kind: p.kind, id: p.kind === 's' ? p.skribl : p.id, html: j.html, from: from });
          return;
        }
        if (from && from.isConnected) from.focus({ preventScroll: true });
        rpSay(rpWhy(j));
      });
  }
  /* WHEN A REPLAY ENDS (Draw back, the mock's choice 2): where the row has
     Draw back's pen, "Watch again" and Draw back rise where the play button
     was, over the finished drawing: you have just watched it, so that is the
     moment to answer. They go as it plays again, by either. A glide up and a
     fade (social.css .db-end); under Reduce Motion a fade where they sit.
     ON A POST'S OWN PAGE THE INVITATION IS SAID ONCE (the Calm Post Page;
     the owner's "All yes to everything", Nov 20): the answer bar is there
     with Draw back in it (`lit`), so Watch again rises alone and the bar's
     Draw back lights up, the pill's own purple, until it plays again. The
     pill is there only while the box is full screen (below), where the bar
     is out of sight under it.
     IN A POST'S FULL SCREEN DRAW BACK RISES ALONE (the W8 mock's A and its
     second pick; the owner's "All yes", Dec 18): the band's Restart and Play
     are the end's Watch again, so that pill stays aside there, and Draw back
     stands 12px above the band's scrubber. It steps back with the band, so a
     finished drawing is still seen whole, and a tap brings both back
     (social.css). Its tap leaves the full screen first, then opens the
     editor over the page. */
  /* AND WHEN A BLOOB HAS WRITTEN ITSELF OUT (its words in front; FUTURE.md 6az), the same, in the foot its paper leaves free, so nothing lies on a word.
     Where its maker's name stands there too there is room for one: Draw back on a card, Watch again on its own page, whose bar has the other. In full
     screen they are put by (social.css): the band is there, and they are once it is closed. */
  doc.addEventListener('skribl:ended', function (e) { ended(e.target); });
  doc.addEventListener('skribl:written', function (e) { ended(e.detail.box, true); });
  function ended(box, words) {
    var art = box && box.closest ? box.closest('.post-art') : null;
    var root = art && art.closest('[data-post], .post-page');
    var pen = root && root.querySelector('.post-row .db-pen');
    var kind = words ? 'wd-end' : 'db-end';
    if (!art || !pen || box.querySelector(':scope > .' + kind)) return;
    var lit = root.querySelector('.ans-bar .ans-draw');
    var end = doc.createElement('div');
    end.className = kind;
    var again = doc.createElement('button');
    again.type = 'button';
    again.className = 'db-again';
    again.innerHTML = '<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" focusable="false"><path d="M4 2.5l9 5.5-9 5.5z" fill="currentColor"/></svg>';
    again.appendChild(doc.createTextNode(say('db_again') || 'Watch again'));
    end.appendChild(again);
    if (lit) lit.classList.add('is-go');
    var go = doc.createElement('button');
    go.type = 'button';
    go.className = 'db-go';
    go.setAttribute('data-drawback', pen.getAttribute('data-drawback'));
    go.setAttribute('data-drawback-first', pen.getAttribute('data-drawback-first') || '');
    if (pen.hasAttribute('data-drawback-own')) go.setAttribute('data-drawback-own', '');
    go.innerHTML = (pen.querySelector('svg') || { outerHTML: '' }).outerHTML;
    go.appendChild(doc.createTextNode(say('db_go') || 'Draw back'));
    /* ON A POST'S OWN PAGE IT IS THE FULL SCREEN'S ALONE: put in as the box
       goes full screen and taken out as it comes back, so the page itself
       holds Draw back once, in the bar, and nothing hidden besides. */
    function goWhere() {
      var full = box.classList.contains('is-immersive');
      if (full && !go.parentNode) end.appendChild(go);
      else if (!full && go.parentNode) go.remove();
    }
    if (lit) goWhere();
    else end.appendChild(go);
    if (words && art.querySelector('[data-skribl-name]')) { end.classList.add('has-name'); if (!lit) again.remove(); }
    /* Its own click, so the box's tap (play or pause) never takes it first.
       In a full screen the editor would open under it: the full screen is
       asked to leave (lib/postfull.js, `skribl:leavefull`), and the editor
       opens once the box is a card again, a frame later. A desk's real full
       screen goes a moment after it is asked (an iPhone's stand-in at once),
       and as it goes it gives the focus back to its button: the editor opens
       after that, so the focus is the editor's. One that never says it has
       gone is not waited for long. */
    go.addEventListener('click', function (ev) {
      ev.preventDefault();
      ev.stopPropagation();
      var up = sideUp(go);      // (before it goes: away)
      away();
      var open = function () {
        if (window.SocialComposer && window.SocialComposer.drawBack) {
          window.SocialComposer.drawBack({ id: go.getAttribute('data-drawback'), first: go.getAttribute('data-drawback-first'),
                                           own: go.hasAttribute('data-drawback-own'), side: up, from: pen });
        }
      };
      if (!box.classList.contains('is-immersive')) { open(); return; }
      var left = false, wait = 0, out = new MutationObserver(function () { if (!box.classList.contains('is-immersive')) then(); });
      function then() {
        if (left) return;
        left = true;
        out.disconnect();
        clearTimeout(wait);
        window.requestAnimationFrame(open);
      }
      out.observe(box, { attributes: true, attributeFilter: ['class'] });
      wait = setTimeout(then, 1500);
      box.dispatchEvent(new CustomEvent('skribl:leavefull', { bubbles: true }));
    });
    /* In the drawing's own box, at its foot; the box's own replay button
       steps aside while they are up (they say it in words). */
    box.appendChild(end);
    /* The box can run taller than the drawing (room for its line): the pills
       stand 12px above the drawing's own foot, measured, AND MEASURED AGAIN
       whenever the box changes size: a drawing that ended in a post's full
       screen left them 886px up once it was a card again (Dec 4). IN THE
       FULL SCREEN Draw back stands 12px above the band's scrubber, the
       topmost of its controls (the whole band where it has none), measured
       as the box or the band changes size (going full screen and coming
       back are both a new size); a band not yet shown is not measured.
       A PAPER NARROWER THAN THE TWO ARE (most phones under 390px; they were cut off at its edges): a little less air in each, and where that is not enough there is one, Draw back,
       as beside a name, since a tap on the paper watches it again. (A tall drawing in BloobToob stands one over the other.) And over a Bloob's foot, which goes with its width, no
       higher than that leaves. */
    var band = null;
    function wide() { return (again.offsetParent ? again.offsetWidth + 8 : 0) + (go.offsetParent ? go.offsetWidth : 0) > box.clientWidth - 8; }
    function place() {
      var br = box.getBoundingClientRect();
      end.classList.remove('is-snug', 'is-one');
      if (wide()) end.classList.add('is-snug');
      if (go.parentNode && (words || !box.closest('.wt-slide')) && wide()) end.classList.replace('is-snug', 'is-one');
      if (box.classList.contains('is-immersive')) {
        var st = box.closest('.skribl-post-stage'), bar = st && st.querySelector('.player-bar');
        if (bar && bar !== band) { band = bar; if (fit) fit.observe(bar); }
        var top = bar && (bar.querySelector('.player-progress:not([hidden])') || bar);
        if (top && top.getClientRects().length) end.style.bottom = Math.max(12, br.bottom - top.getBoundingClientRect().top + 12) + 'px';
        return;
      }
      var cv = box.querySelector('canvas, img'), cr = cv ? cv.getBoundingClientRect() : br;
      end.style.bottom = words ? Math.max(4, Math.min(12, 0.18 * br.width - 44)) + 'px' : Math.max(12, br.bottom - cr.bottom + 12) + 'px';
    }
    var fit = window.ResizeObserver ? new ResizeObserver(place) : null;
    if (fit) fit.observe(box);
    place();
    box.classList.add('db-ended');
    void end.offsetHeight;
    end.classList.add('is-up');
    /* A long one pushed back up to be read again, or held by a hand as its last line was written, has words where they stand: they step aside, and are there at its foot. */
    var view = words && box.querySelector('.skribl-words-view');
    function aside() { var up = view.scrollTop < view.scrollHeight - view.clientHeight - 4; end.classList.toggle('is-up', !up); end.inert = up; }
    if (view) { view.addEventListener('scroll', aside, { passive: true }); aside(); }
    function away() {
      if (!end.parentNode) return;
      watch.disconnect();
      if (fit) fit.disconnect();
      if (view) view.removeEventListener('scroll', aside);
      end.remove();
      box.classList.remove('db-ended');
      if (lit) lit.classList.remove('is-go');
    }
    again.addEventListener('click', function (ev) {
      ev.preventDefault();
      ev.stopPropagation();
      away();
      var p = box._skriblInline;
      if (p && p.play) p.play();
    });
    var watch = new MutationObserver(function () {
      if (box.classList.contains('is-playing')) { away(); return; }
      if (lit) goWhere();
    });
    watch.observe(box, { attributes: true, attributeFilter: ['class'] });
  }

  /* HER SAY, ON HER OWN STRIP (the owner's "All yes to everything", Nov 20):
     as an eye hides a draw-back from her post or brings it back (eye.js says
     so on its cell), the page's own counts follow at once: the label is what
     everyone else sees ("2 draw-backs"; none at none), the quiet line under
     it how many are hidden, hers alone ("1 hidden from your post"), and the
     row's pen one fewer or one more, with its name. ONE FEWER OR ONE MORE,
     FROM WHAT THEY SAID (Nov 27): the counts are every draw-back's (the
     page says them), and the strip holds twelve, SEE ALL's page a page at
     a time, so the tiles on the page are not all there are to count. The
     page of every draw-back is a strip to this too ([data-db-strip]). */
  doc.addEventListener('social:eye', function (e) {
    var cell = e.target, strip = cell && cell.closest ? cell.closest('[data-db-strip]') : null;
    if (!strip) return;
    var off = !!(e.detail && e.detail.hidden), h = strip.querySelector('[data-db-hidden]');
    var label = strip.querySelector('.db-title'), n = strip.querySelector('[data-db-n]'), noun = strip.querySelector('[data-db-noun]');
    var shown = Math.max(0, (n ? +n.textContent || 0 : 0) + (off ? -1 : 1));
    var hidden = Math.max(0, (h ? +h.textContent || 0 : 0) + (off ? 1 : -1));
    if (n) n.textContent = String(shown);
    if (noun) noun.textContent = noun.getAttribute(shown === 1 ? 'data-one' : 'data-many');
    if (label) label.hidden = !shown;
    var note = strip.querySelector('[data-db-note]');
    if (h) h.textContent = String(hidden);
    if (note) note.hidden = !hidden;
    var page = strip.closest('.post-page'), pen = page ? page.querySelector(':scope > .post-row .db-pen') : null;
    if (!pen) return;
    var c = pen.querySelector('span'), now = Math.max(0, (c ? +c.textContent || 0 : 0) + (e.detail && e.detail.hidden ? -1 : 1));
    if (!c && now) { c = doc.createElement('span'); pen.appendChild(c); }
    if (c) { if (now) c.textContent = String(now); else pen.removeChild(c); }
    pen.setAttribute('aria-label', (say('db_go') || 'Draw back')
      + (now ? ', ' + now + ' ' + (now === 1 ? say('db_one') || 'draw-back' : say('db_many') || 'draw-backs') : ''));
  });

  /* SEE ALL'S LOAD MORE (the page of every draw-back on a post; the owner's
     C, Nov 27): the next page of tiles after the last, fading in (social.css,
     .db-grid > .is-new), and the button gone once there are no more. One
     that did not come leaves the button to try again, and the page says so. */
  doc.addEventListener('click', function (e) {
    var more = e.target.closest ? e.target.closest('[data-db-more]') : null;
    var grid = doc.querySelector('[data-db-grid]'), next = more ? more.getAttribute('data-db-next') : '';
    if (!more || !grid || !next || more.disabled) return;
    more.disabled = true;
    fetch(more.getAttribute('data-db-more') + '?before=' + encodeURIComponent(next), { credentials: 'same-origin' })
      .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
      .then(function (j) {
        var box = doc.createElement('div');
        box.innerHTML = j.html || '';
        Array.prototype.slice.call(box.children).forEach(function (t) {
          if (!(reduced && reduced.matches)) t.classList.add('is-new');
          grid.appendChild(t);
        });
        more.setAttribute('data-db-next', j.next || '');
        more.hidden = !j.next;
        more.disabled = false;
      }, function () {
        more.disabled = false;
        tell(pageSay, say('network'));
      });
  });

  /* DRAW BACK (the owner's "All yes", Nov 19): the row's pen opens the
     composer, and the Pad over it with the drawing faint under the pen
     (compose.js drawBack). WHAT SOMEBODY DRAWS ON IS WHAT THEY ARE LOOKING AT
     (FUTURE.md 6az): a paper with two sides says which is up, "bloob" its words
     or "skribl" its drawing; '' where it has the one. */
  function sideUp(from) {
    var root = from.closest('[data-post], .post-page'), n = root && root.querySelector('.post-art [data-skribl-name], .post-art [data-skribl-words]');
    return !n ? '' : n._two ? n._two.side() : n.matches('[data-front], [data-skribl-words]') ? 'bloob' : 'skribl';
  }
  doc.addEventListener('click', function (e) {
    var d = e.target.closest('[data-drawback]');
    if (!d || !window.SocialComposer || !window.SocialComposer.drawBack) return;
    e.preventDefault();
    window.SocialComposer.drawBack({ id: d.getAttribute('data-drawback'), first: d.getAttribute('data-drawback-first'),
                                     own: d.hasAttribute('data-drawback-own'), side: sideUp(d), from: d });
  });
  doc.addEventListener('click', function (e) {
    var b = e.target.closest('[data-repost-menu]');
    if (b && rpSheet) {
      e.preventDefault();
      var p = postOf(b);
      if (!p) return;
      rpNow = p;
      rpFrom = b;
      var st = rpState(p, b), row = rpWrap.querySelector('[data-rp="repost"]');
      /* A drawing shown outside a post: Quote alone (only its maker posts it),
         and to its maker Post it where Repost would be (the owner's A, Nov
         24): the composer, it attached, for their own words. */
      row.hidden = !p.repost;
      var postRow = rpWrap.querySelector('[data-rp="post"]');
      if (postRow) postRow.hidden = !(!p.repost && p.kind === 's' && p.mine && p.skribl
                                       && window.SocialComposer && window.SocialComposer.post);
      row.querySelector('[data-rp-name]').textContent = say(st.on ? 'rp_undo' : 'rp_do');
      row.querySelector('[data-rp-say]').textContent = say(st.on ? 'rp_undo_say' : 'rp_do_say');
      rpWrap.querySelector('[data-rp="quote"]').hidden = !p.quoted;
      /* POST AGAIN: on your own drawing in a post (its card's data-again). */
      var againRow = rpWrap.querySelector('[data-rp="again"]');
      if (againRow) againRow.hidden = !(p.again && p.mine && p.kind === 'p' && window.SocialComposer && window.SocialComposer.again);
      rpSheet.open(b);
      return;
    }
    var o = e.target.closest('[data-repost-out]');
    if (o && rpOut) {
      e.preventDefault();
      kindWords(postOf(o));
      rpOut.open(o);
    }
  });
  if (rpWrap) {
    rpWrap.addEventListener('click', function (e) {
      var a = e.target.closest('[data-rp]');
      if (!a || !rpNow) return;
      if (a.getAttribute('data-rp') === 'repost') {
        /* Nothing asked first: the sheet goes down, focus back on the repost. */
        rpSheet.close();
        rpAct(rpNow, !rpState(rpNow).on);
      } else if (a.getAttribute('data-rp') === 'again') {
        /* A copy of your drawing in Make, as Post it brings one: the sheet
           goes down, the composer comes up with it attached. */
        rpSheet.close();
        window.SocialComposer.again({ url: rpNow.again, from: rpFrom });
      } else if (a.getAttribute('data-rp') === 'post') {
        /* The sheet goes down and the composer comes up with the drawing in
           it; closed unposted, focus goes back to the repost. */
        rpSheet.close();
        window.SocialComposer.post({ id: rpNow.skribl, from: rpFrom });
      } else {
        quote(rpNow, rpFrom);
      }
    });
  }

  function resetReport() {
    var form = reportWrap.querySelector('[data-report-form]');
    form.reset();
    var send = reportWrap.querySelector('[data-report-send]');
    send.disabled = false;
    send.hidden = false;
    var c = reportWrap.querySelector('.post-sheet-acts [data-make-close]');
    if (c && c.hasAttribute('data-was')) { c.textContent = c.getAttribute('data-was'); c.removeAttribute('data-was'); }
    tell(reportWrap.querySelector('[data-report-say]'), '');
  }
  if (reportWrap) {
    reportWrap.querySelector('[data-report-form]').addEventListener('submit', function (e) {
      e.preventDefault();
      if (!current) return;
      var send = reportWrap.querySelector('[data-report-send]'), box = reportWrap.querySelector('[data-report-say]');
      var picked = reportWrap.querySelector('input[name=reason]:checked');
      /* NOTHING IS PICKED FOR THEM (the Bluesky diagnostic, Nov 28): a
         quick Send used to file the first reason; it says what is missing. */
      if (!picked) { tell(box, say('pick')); return; }
      send.disabled = true;
      tell(box, say('sending'));
      /* A drawing shown outside a post is reported as itself, and a
         comment's card as the comment (the comment thread, step 3). */
      var drawing = current.kind === 's';
      post(reportWrap.getAttribute('data-report'),
           { kind: drawing ? 'drawing' : current.kind === 'c' ? 'comment' : 'post', target: drawing ? current.skribl : current.id,
             reason: picked ? picked.value : 'other', note: (reportWrap.querySelector('.post-note').value || '').trim() },
           { 'X-Social-CSRF': token })
        .then(function (j) {
          if (j.status === 202) {
            tell(box, say('reported'));
            send.hidden = true;
            var c = reportWrap.querySelector('.post-sheet-acts [data-make-close]');
            if (c) { c.setAttribute('data-was', c.textContent); c.textContent = say('done'); }
            return;
          }
          send.disabled = false;
          tell(box, j.status === 429 ? say('report_limited') : j.error === 'network' ? say('network') : say('failed'));
        });
    });
  }

  /* DELETED FROM YOUR OWN PAGE (a profile's card: the owner's "Yes", Nov 14)
     you stay there, and the post folds away where it was: it fades, then its
     room closes and the next rises into its place, as a muted person's cards
     fold on Home (mutes.js); under Reduce Motion it fades, and its room goes
     once it can't be seen. Focus goes to the next card's ⋯ (else the one
     before, else the tab), and the last one gone leaves the tab's own kind
     words. Once it has folded away THE SITE'S TOAST says so, near the finger,
     in Home's own words (the owner's "Yes", Nov 14: it said so on the tab's
     status line at the foot of the tab), a status a screen reader hears; no
     Undo, a delete is final, and clear of the cards' ⋯, the next delete's
     first press (mutes.js, window.SocialToast). From a post's own page, and
     Home, the site's answer leads on: Home, its note. */
  var FOLD_EASE = 'cubic-bezier(0.4, 0, 0.2, 1)';
  function foldAway(card, words) {
    var list = card.parentElement, panel = card.closest('[data-prof-panel]');
    var cards = Array.prototype.slice.call(list.querySelectorAll(':scope > .post-card'));
    var at = cards.indexOf(card), next = cards[at + 1] || cards[at - 1] || null;
    var to = next ? next.querySelector('.post-more') : doc.querySelector('.prof-tab[aria-current="page"]');
    if (to) to.focus({ preventScroll: true });
    tell(pageSay, '');
    var gap = parseFloat(getComputedStyle(list).rowGap) || 0, still = !!(reduced && reduced.matches);
    function gone() {
      card.remove();
      var none = panel && panel.querySelector('[data-prof-none]');
      if (none && !list.querySelector('.post-card') && none.hidden) {
        none.hidden = false;
        if (none.animate) none.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, easing: 'ease' });
      }
      if (window.SocialToast) window.SocialToast.rise(words || say('deleted'), { plain: true, clear: '[data-prof-list] .post-card [data-post-menu]' });
      else tell(pageSay, words || say('deleted'));
    }
    if (!card.animate) { gone(); return; }
    card.style.pointerEvents = 'none';
    var out = card.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 200, easing: 'ease', fill: 'forwards' });
    out.onfinish = function () {
      /* Unseen it stays, whatever moving it into its room does to its fade. */
      card.style.opacity = '0';
      if (still) { gone(); return; }
      /* Its room, a box of no padding of its own, closes: the card's own
         padding would hold it open. */
      var room = doc.createElement('div'), h = card.getBoundingClientRect().height;
      room.style.overflow = 'hidden';
      list.insertBefore(room, card);
      room.appendChild(card);
      var shut = room.animate([{ height: h + 'px', marginBottom: '0px' }, { height: '0px', marginBottom: -gap + 'px' }],
                              { duration: 340, easing: FOLD_EASE, fill: 'forwards' });
      shut.onfinish = function () { room.remove(); gone(); };
    };
  }

  if (deleteWrap) {
    deleteWrap.querySelector('[data-delete-now]').addEventListener('click', function (e) {
      if (!current) return;
      var b = e.currentTarget, box = deleteWrap.querySelector('[data-delete-say]'), was = current;
      b.disabled = true;
      tell(box, say('deleting'));
      post(current.del || deleteWrap.getAttribute('data-delete').replace('__ID__', encodeURIComponent(current.id)), {},
           { 'X-Social-CSRF': token })
        .then(function (j) {
          var card = was.el;
          if (j.ok && card && card.classList.contains('post-card') && card.closest('[data-profile]')) {
            del.close(true);
            b.disabled = false;
            tell(box, '');
            foldAway(card);
            return;
          }
          if (j.ok && j.go) { window.location.assign(j.go); return; }
          b.disabled = false;
          tell(box, why(j));
        });
    });
  }

  if (studioWrap) {
    studioWrap.querySelector('[data-studio-now]').addEventListener('click', function (e) {
      if (!current || !current.studio) return;
      var b = e.currentTarget, box = studioWrap.querySelector('[data-studio-say]');
      b.disabled = true;
      tell(box, say('moving'));
      post(current.studio, {}, { 'X-Social-CSRF': token }).then(function (j) {
        /* Moved: the Studio, where it waits on the easel. */
        if (j.ok && j.go) { window.location.assign(j.go); return; }
        b.disabled = false;
        tell(box, why(j));
      });
    });
  }

  /* ---- ANYWHERE ON A CARD OPENS ITS POST ----------------------------------
     (the owner's yes, Nov 12.) A tap or a click on a card's own ground opens
     its page, as its words and its time do: they are its real links, for a
     keyboard and a screen reader, and the card is not one big link. What
     does a thing of its own keeps it: the drawing plays and pauses and never
     opens the post (its player keeps its own taps from reaching here); the
     face, the name and the @handle open the person's page; ⋯ and the repost
     do their own job; the 💬 opens the comments; any other control its own. A
     press that moved is a drag, not a tap, and a click that ends a text
     selection opens nothing, a link's included. With Ctrl or ⌘, or the
     middle button, the post opens in a new tab, as a link's would.
     THE LINE UNDER THE DRAWING IS THE CARD'S TOO (Nov 13, from the owner's
     "I thought on card?"): "Drawn in 16 sec · watching at" and the space
     around the drawing open the post; the speed and its choices (a group),
     the heart, the scrubber and the loop keep theirs. The player and its
     line keep their clicks from bubbling (docs/INTEGRATION.md, the lead: a
     host's whole-post link must not open on a scrub or a speed), so a click
     in the drawing's part of the card (.post-art, the site's own) is heard
     here on the way down, and only there. */
  var OWN = 'a, button, input, textarea, select, label, summary, [role="button"], [role="slider"], [role="group"], [tabindex]';
  var ART = '.post-art';
  var press = null;
  doc.addEventListener('pointerdown', function (e) { press = { x: e.clientX, y: e.clientY }; }, true);
  /* A keyboard's click (Enter on a link) has no press behind it (detail 0). */
  function moved(e) {
    return e.detail > 0 && !!press && Math.abs(e.clientX - press.x) + Math.abs(e.clientY - press.y) > 6;
  }
  function selectedIn(card) {
    var s = window.getSelection ? window.getSelection() : null;
    return !!s && !s.isCollapsed && !!String(s).trim() && (card.contains(s.anchorNode) || card.contains(s.focusNode));
  }
  /* The card a tap on its own ground opened, or null. */
  function tapped(e) {
    var card = e.target && e.target.closest ? e.target.closest('.post-card') : null;
    if (!card || e.defaultPrevented) return null;
    var own = e.target.closest(OWN);
    if (own && card.contains(own)) return null;
    if (moved(e) || selectedIn(card)) return null;
    return card;
  }
  function openCard(e) {
    var card = e.target && e.target.closest ? e.target.closest('.post-card') : null;
    if (!card) return;
    var a = e.target.closest('a');
    if (a && card.contains(a)) {
      /* A drag that selected words, ending on a link, is a selection. */
      if (moved(e) && selectedIn(card)) e.preventDefault();
      return;
    }
    if (e.button !== 0 || !tapped(e)) return;
    var url = card.getAttribute('data-url');
    if (!url) return;
    if (e.ctrlKey || e.metaKey || e.shiftKey) window.open(url, '_blank', 'noopener');
    else window.location.assign(url);
  }
  function inArt(e) { return !!(e.target && e.target.closest && e.target.closest(ART)); }
  doc.addEventListener('click', function (e) { if (inArt(e)) openCard(e); }, true);
  doc.addEventListener('click', function (e) { if (!inArt(e)) openCard(e); });
  doc.addEventListener('auxclick', function (e) {
    if (e.button !== 1) return;
    var card = tapped(e);
    if (card && card.getAttribute('data-url')) window.open(card.getAttribute('data-url'), '_blank', 'noopener');
  });

  /* THE ADDRESS IS THE POST'S OWN: the note it was sent here with (posts.py
     JUST_POSTED) said what it had to as the page was made, so a reload, a Back
     to it and the address passed on are the page as any other. */
  if (doc.querySelector('.post-page')) try {
    var here = new URL(window.location.href);
    if (here.searchParams.has('note')) { here.searchParams.delete('note'); window.history.replaceState(window.history.state, '', here.pathname + here.search + here.hash); }
  } catch (e) { /* (it is said to its maker alone, and only while it is new) */ }

  /* ---- a post's own page: it plays by itself ----------------------------- */
  var page = doc.querySelector('.post-page[data-autoplay]');
  function playOwn() {
    if (!page || (reduced && reduced.matches) || !window.SkriblInline) return;
    /* Nor for whoever picked "When I tap" (Settings, Watching; N4). */
    if (doc.documentElement.getAttribute('data-watch-self') === 'tap') return;
    /* The post's own drawing alone: a comment's waits for a tap (phase 2). */
    var players = window.SkriblInline.mount(page.querySelector('.post-art') || page);
    /* Not under the Blooby app's splash (splash.js): it plays as that goes. */
    var after = window.BloobySplash ? window.BloobySplash.after : function (fn) { fn(); };
    /* A DRAWING WRAPPED IN PAPER WAITS TO BE OPENED (Wrap, step 3): its
       paper and Open tag stay until a tap, as on its link page. */
    if (players && players[0] && players[0].play && !players[0].el.classList.contains('is-wrapped')) after(function () { players[0].play(); });
  }
  /* OPENED AT A COMMENT (#c-<id>: a row in Activity, notifications), the
     comment decides (comments.js, window.SocialPlayOwn): a drawing answer
     draws itself and the post's own waits, since one plays at a time; any
     other comment, and the post's own plays here as always. */
  window.SocialPlayOwn = playOwn;
  /* OPENED ON ITS WORDS (a row of Search's Bloobs; posts.letters_at): the
     paper turns over to them, and its drawing plays by itself the first time
     it is turned back to. */
  var onWords = page && page.querySelector('.post-art :is([data-skribl-two], [data-skribl-name], [data-skribl-words])[data-at]');
  if (onWords) page.addEventListener('skribl:turned', function back(e) {
    if (e.detail.side !== 'skribl') return;
    page.removeEventListener('skribl:turned', back);
    playOwn();
  });
  /* THE FIRST ONE OF YOURS WITH WORDS, JUST POSTED (posts.py post_new's #sign): it is there, finished, and you are asked to sign it (sign.js). */
  /* AND BLOOBY LEAPS OUT FIRST (leap.js, there for the maker of a drawing just posted): it begins to draw itself, or to be signed, as he drops back. */
  else if (window.location.hash === '#sign' && page && window.SocialSign) leapt(function () { window.SocialSign.first(playOwn); });
  else if (!(/^#c-/.test(window.location.hash || '') && doc.querySelector('[data-comments]'))) leapt(playOwn);
  function leapt(f) { if (window.BloobyLeap) window.BloobyLeap.then(f); else f(); }

  /* ---- a post's own page: THE ANSWERS LINE ON THE FOOT (the owner's "All
     yes", Dec 24, to "Your own post, after a friend draws back"; post.html
     says why, social.css .pp-peek how it looks) -----------------------------
     ONLY WHILE THE DRAW-BACKS ARE OUT OF SIGHT. The line is on (.is-on)
     while the draw-backs' own label ("1 draw-back", with the row of them
     under it) is still under where the line stands, and off the moment that
     label would come up over it: the line steps away and the label and the
     first of the row are there instead, so nothing is said twice. Scrolled
     back up, it is there again; scrolled past them, down among the comments,
     it stays away (they have been seen).
     ASKED OF WHERE THE LABEL IS, EACH TIME THE PAGE MOVES, a frame at most
     after it does. (First built on an IntersectionObserver, which says only
     when a thing comes into the screen or leaves it: a page sent straight
     from its top to its end, by the End key or a link to a comment, never
     had the label on the screen, so nothing was said, and the line stood on
     among the comments. Its own row found it before it shipped.) THE PAGE'S
     OWN SCROLLER IS ASKED (social.js SocialScroll): in the Home Screen app
     the page never scrolls, its frame does, and a listener on the window
     hears nothing there.
     A TAP GLIDES DOWN TO THEM: the draw-backs' own label 96px under the
     screen's top, the page's own scroll (put there under Reduce Motion), and
     a keyboard's place goes with it (the label takes the focus, unseen).
     HER SAY CHANGES WHAT IT WOULD SAY: once an eye on this page has hidden a
     draw-back or brought one back (eye.js, social:eye), the line's tiles
     and names are no longer the page's, so it stays away until the page is
     opened again. */
  var peek = doc.querySelector('[data-pp-peek]');
  var peekHead = peek ? (doc.querySelector('.db-strip .db-head') || doc.querySelector('.db-strip .db-row')) : null;
  if (peek && peekHead) {
    var peekStale = false, peekAsked = false, peekFoot = 0;
    // What the line stands on: the bar, and the answer bar where the page has one.
    ['.nav', '.ans-bar'].forEach(function (sel) {
      var el = doc.querySelector(sel);
      if (el && window.getComputedStyle(el).position === 'fixed') peekFoot += el.getBoundingClientRect().height;
    });
    var peekLook = function () {
      peekAsked = false;
      // Where the line's own top is: the screen's foot, less what it stands on and its own height.
      var edge = window.innerHeight - peekFoot - Math.max(44, peek.offsetHeight);
      var there = peekHead.getClientRects().length > 0 && peekHead.getBoundingClientRect().top >= edge;
      peek.classList.toggle('is-on', !peekStale && there);
    };
    var peekAsk = function () { if (!peekAsked) { peekAsked = true; window.requestAnimationFrame(peekLook); } };
    window.SocialScroll.on(peekAsk);
    window.addEventListener('resize', peekAsk);
    window.addEventListener('pageshow', peekAsk);
    peekLook();
    peek.addEventListener('click', function (e) {
      var to = doc.getElementById('dbTitle') || peekHead;
      if (!to) return;
      e.preventDefault();
      var y = to.getBoundingClientRect().top + window.SocialScroll.y() - 96;
      var still = !!(reduced && reduced.matches);
      window.SocialScroll.to(Math.max(0, y), still ? 'auto' : 'smooth');
      if (!to.hasAttribute('tabindex')) to.setAttribute('tabindex', '-1');
      try { to.focus({ preventScroll: true }); } catch (err2) { /* an old browser scrolls to it: the same place */ }
    });
    doc.addEventListener('social:eye', function () { peekStale = true; peek.classList.remove('is-on'); });
  }

  /* ---- DRAW BACK, TWO HANDS: what you watch (the owner's "all yes", Nov
     25, to the Two Hands mock: "It changes only what you watch, never the
     drawing") ------------------------------------------------------------
     On a two-hands draw-back's own page, the one pill under the drawing:
     Both, hers alone, his alone, each its own player (post.html). A choice
     glides the pill's tint, puts away the view that was, and fades the
     chosen one in where it stood, the same shape; if the one put away was
     playing, the chosen one plays from its start. */
  doc.addEventListener('click', function (e) {
    var b = e.target && e.target.closest ? e.target.closest('.hands-seg > button[data-hands]') : null;
    var box = b ? b.closest('[data-hands-box]') : null;
    if (!box || b.getAttribute('aria-pressed') === 'true') return;
    var want = b.getAttribute('data-hands');
    var was = box.querySelector('[data-hands-view]:not([hidden])');
    var now = box.querySelector('[data-hands-view="' + want + '"]');
    if (!now || now === was) return;
    var Inline = window.SkriblInline;
    var before = was && Inline ? Inline.mount(was)[0] : null;
    var playing = !!(before && before.state && before.state().state === 'playing');
    Array.prototype.forEach.call(b.parentNode.querySelectorAll('button[data-hands]'), function (o) {
      o.setAttribute('aria-pressed', o === b ? 'true' : 'false');
    });
    if (window.SocialPill) window.SocialPill.choose(b.parentNode, b);
    if (before && before.pause) before.pause();
    if (was) was.hidden = true;
    now.classList.remove('is-in');
    now.hidden = false;
    void now.offsetWidth;
    now.classList.add('is-in');
    var after = Inline ? Inline.mount(now)[0] : null;
    if (playing && after && after.play) after.play();
  });

  /* ---- the feed: Load more ------------------------------------------------ */
  var feed = doc.querySelector('[data-feed]');
  var more = doc.querySelector('[data-feed-next]');
  if (feed && more) {
    more.addEventListener('click', function () {
      var next = more.getAttribute('data-feed-next');
      if (!next) return;
      more.disabled = true;
      fetch(feed.getAttribute('data-more') + '?before=' + encodeURIComponent(next), { credentials: 'same-origin' })
        .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
        .then(function (j) {
          var box = doc.createElement('div');
          box.innerHTML = j.html || '';
          var added = Array.prototype.slice.call(box.children);
          added.forEach(function (c) { feed.appendChild(c); });
          added.forEach(function (c) { when(c); });
          if (window.SkriblInline) window.SkriblInline.mount(feed);
          if (j.next) more.setAttribute('data-feed-next', j.next);
          else { more.setAttribute('data-feed-next', ''); more.hidden = true; }
          more.disabled = false;
        }, function () {
          more.disabled = false;
          tell(pageSay, say('network'));
        });
    });
  }

})();
