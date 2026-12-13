/* THE OLD APP'S NOTE (_skribl_moving.html; skribl/moved.py, skribl/moving.py;
 * the owner's yes, Dec 13: the old Skribl icon shows one note, once, saying
 * where Skribl lives now, and on it "Bring my drawings").
 *
 * ONCE. The first time Skribl's own app opens at an address Skribl moved
 * from, the note rises over the editor, and this browser remembers it was
 * shown (SEEN_KEY); the ☰'s row ([data-mv-open]) opens it again whenever.
 *
 * WHAT COMES ALONG is what the new address has never seen: the drawings this
 * app posted that it holds the key for (lib/posted.js), and its drafts, kept
 * on this phone alone (lib/draftstore.js, 'saved:' records). The card says
 * how many, with up to three of their pictures; with nothing to bring, the
 * button just goes there.
 *
 * BRING MY DRAWINGS packs them (POST /api/moving: the server keeps each
 * drawing whose key fits and parks the drafts) and opens the address it
 * answers, the new address with a token, where the host asks once and the
 * drawings become theirs. In an installed app that address opens in the
 * browser, where they are signed in: Apple's rule, not a run (no iPhone
 * here). Nothing here is deleted: the old app keeps its own copies.
 */
(function (global) {
  'use strict';
  var doc = global.document;
  var SEEN_KEY = 'skribl_moved_note_v1';
  var note = doc.getElementById('movingNote');
  if (!note) return;
  var sheet = doc.getElementById('movingSheet');
  var W = note.dataset;
  var go = note.querySelector('[data-mv-go]');
  var said = note.querySelector('[data-mv-said]');
  var card = note.querySelector('[data-mv-card]');
  var opener = null;
  var held = { posts: [], drafts: [] };

  function read(k) { try { return global.localStorage.getItem(k); } catch (e) { return null; } }
  function write(k, v) { try { global.localStorage.setItem(k, v); } catch (e) { /* fails quiet */ } }
  function fill(t, n) { return String(t).replace('{n}', n); }

  /* What this app holds: its drawings with keys, and its drafts' records. */
  function gather() {
    var posted = [];
    try {
      posted = (global.SkriblPosted && global.SkriblPosted.list()) || [];
    } catch (e) { posted = []; }
    var posts = posted.filter(function (p) { return p && p.id && p.tok; })
      .map(function (p) { return { id: p.id, tok: p.tok, title: p.title || '' }; });
    var store = global.SkriblDraftStore;
    if (!store || !store.get) return Promise.resolve({ posts: posts, drafts: [] });
    return store.get('saved:index').then(function (idx) {
      var items = (idx && idx.items) || [];
      return Promise.all(items.map(function (it) {
        return store.get('saved:' + it.id).catch(function () { return null; });
      }));
    }).then(function (recs) {
      var drafts = (recs || []).filter(function (r) { return r && r.payload; }).map(function (r) {
        return { kind: r.kind === 'flip' ? 'flip' : 'pad', title: r.title || 'Untitled Skribl',
                 payload: r.payload, thumbnail: r.thumbnail || null };
      });
      return { posts: posts, drafts: drafts };
    }, function () { return { posts: posts, drafts: [] }; });
  }

  /* The card: how many come along, and up to three of their pictures. */
  function tell() {
    var n = held.posts.length, m = held.drafts.length;
    var bring = W.bring === '1' && (n || m);
    go.textContent = bring ? W.wordBring : W.wordThere;
    if (!n && !m) { card.hidden = true; return; }
    var a = n ? (n === 1 ? W.sayPostsOne : fill(W.sayPosts, n)) : '';
    var b = m ? (m === 1 ? W.sayDraftsOne : fill(W.sayDrafts, m)) : '';
    note.querySelector('[data-mv-say]').textContent =
      a && b ? W.sayAnd.replace('{a}', a).replace('{b}', b) : (a || b) + '.';
    var pics = note.querySelector('[data-mv-pics]');
    pics.textContent = '';
    /* Each drawing's poster, its address the server's (the mount point is the host's to choose). */
    var srcs = held.posts.slice(0, 3).map(function (p) { return W.poster.replace('__ID__', encodeURIComponent(p.id)); })
      .concat(held.drafts.map(function (d) { return d.thumbnail; }).filter(Boolean)).slice(0, 3);
    srcs.forEach(function (src) {
      var img = doc.createElement('img');
      img.alt = '';
      img.decoding = 'async';
      img.src = src;
      pics.appendChild(img);
    });
    card.hidden = false;
  }

  function still() {
    return !!(global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }
  function open(from) {
    opener = from || doc.activeElement;
    said.hidden = true;
    go.disabled = false;
    note.classList.toggle('mv-still', still());
    note.hidden = false;
    global.requestAnimationFrame(function () {
      note.classList.add('is-open');
      /* A DIALOG, AS EVERY SHEET HERE IS (lib/modalfocus.js): focus in, Tab
         kept inside while it is up, and back to what opened it after. */
      if (global.SkriblModal) global.SkriblModal.open(sheet, opener);
      go.focus();
    });
    write(SEEN_KEY, '1');
  }
  function close() {
    note.classList.remove('is-open');
    var done = function () {
      note.hidden = true;
      if (global.SkriblModal) global.SkriblModal.close(sheet);
      else if (opener && opener.focus) opener.focus();
    };
    global.setTimeout(done, still() ? 200 : 280);
  }

  function bring() {
    if (!(W.bring === '1' && (held.posts.length || held.drafts.length))) {
      global.location.href = W.there;
      return;
    }
    go.disabled = true;
    go.textContent = W.wordBusy;
    said.hidden = true;
    var headers = { 'Content-Type': 'application/json' };
    if (global.SKRIBL_CSRF_TOKEN) headers['X-Skribl-CSRF'] = global.SKRIBL_CSRF_TOKEN;
    fetch(W.api, {
      method: 'POST', credentials: 'same-origin', headers: headers,
      body: JSON.stringify({ posts: held.posts.map(function (p) { return { id: p.id, tok: p.tok }; }),
                             drafts: held.drafts })
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) {
        if (!r.ok || !j.href) throw new Error('no');
        global.location.href = j.href;
      });
    }).catch(function () {
      go.disabled = false;
      go.textContent = W.wordBring;
      said.textContent = W.wordFailed;
      said.hidden = false;
    });
  }

  note.addEventListener('click', function (e) {
    if (e.target.closest('[data-mv-close]')) close();
  });
  go.addEventListener('click', bring);
  doc.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !note.hidden) close();
  });
  doc.addEventListener('click', function (e) {
    var row = e.target.closest && e.target.closest('[data-mv-open]');
    if (!row) return;
    /* The ☰ goes down first, as a row picked does (both editors' closeMenu). */
    if (typeof global.closeMenu === 'function') global.closeMenu(true);
    /* Focus comes back to the ☰'s button, as for every sheet the ☰ opens:
       the row goes down with the ☰. */
    open(doc.getElementById('menuBtn') || doc.getElementById('moreBtn') || row);
  });

  function boot() {
    gather().then(function (got) {
      held = got;
      tell();
      if (!read(SEEN_KEY)) global.setTimeout(function () { open(null); }, 600);
    });
  }
  if (doc.readyState === 'complete') boot();
  else global.addEventListener('load', boot, { once: true });

  global.SkriblMoving = { open: open, close: close, held: function () { return held; } };
})(typeof window !== 'undefined' ? window : this);
