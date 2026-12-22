/* KEPT WHILE IT IS DRAWN: the drawing in an editor opened over a host's page.
 *
 * On its own page the Pad keeps its drawing (editor_draft.js); opened from a
 * host's composer it kept none, because the author's own draft must never land
 * in somebody's post, nor a post's drawing over the draft (v315). So a reload,
 * a nudge tapped on a phone (whose app has one window), or a phone putting the
 * app away took whatever had not been added yet. Nothing somebody is making is
 * lost, so since Dec 21 it is kept, in a place of its own that is neither: one
 * for each thing the host opens the editor FOR.
 *
 * THE HOST NAMES THE DOOR (lib/composehost.js keep(key)): "a post", "a comment
 * on this", "a letter to her", in words of its own that only it reads. Opened
 * for that door again, on this page or a later one, the editor comes up with
 * the drawing as it was left, under every rule a drawing handed back has: it is
 * laid in by the editor's own `load` way, saying nothing. Another door's is
 * never shown there. No key, nothing kept, as before.
 *
 * WHAT IS KEPT is what the editor's own autosave writes (its lines, what was
 * undone, its takes, its paper, its shape), so a long drawing is packed as its
 * own page's is, and its photo, its song and what its wrap weighs (a paper it
 * was given, its tune) beside it, once each time they change.
 * Written when the editor would have saved itself (a moment after the pen
 * lifts, never under it), and as the page goes.
 *
 * WHERE. The drawing goes to the drafts' own store (lib/draftstore.js,
 * IndexedDB). A NOTE in localStorage says what is kept and when, and the note
 * is the word on it: no note, nothing is kept, whatever the store still holds.
 * That is what lets a host say "posted" or "taken out" as it leaves the page
 * (composehost forget), when a store may not answer in time. And A PAGE THAT IS
 * GOING writes the drawing itself into the note, because a write to the store
 * can die with the page and one to localStorage cannot; the next write to the
 * store takes it out again.
 *
 * NEWER WINS. `since` is when the host was handed the drawing it is laying in
 * itself (Edit drawing): what was kept before that is that drawing, and is let
 * be; what was drawn after it is newer, and is laid in its place.
 *
 * Kept a fortnight, as the site keeps a post half written (compose.js KEPT),
 * two dozen at most, the oldest let go first. Compose only: the player and the
 * editors' own pages never load it. Pad and Flip alike: each hands it how it
 * writes itself down and how it is laid in (attach).
 */
(function (global) {
  'use strict';

  var NOTE = 'skribl_kept:', STORE = 'compose:', DAY = 864e5, DAYS = 14, MOST = 24;
  /* Characters a going page may put in its note: localStorage is about five
     million for the whole address, the Pad's and Flip's own drafts among
     them. A packed drawing of two hours is under a million. */
  var NOTE_MAX = 1500000;

  var ed = null;        // how this editor writes itself down and is laid in (attach)
  var slot = '';        // what is kept here: the host's key, and which editor
  var owned = false;    // this page laid it in or wrote it, so an empty canvas is a deliberate one
  var laying = false;   // what was kept is on its way in: nothing is written over it
  /* `rev` counts changes: `safe` is the one written down, `begun` the one last
     begun, `held` the one the host holds too. */
  var rev = 0, safe = 0, begun = -1, held = 0, seq = 0;
  var bytes = { photo: null, music: null, wrap: null };   // the photo, the song and the wrap as last kept

  function note(k) {
    try { var v = global.localStorage.getItem(NOTE + k); return v ? JSON.parse(v) : null; } catch (e) { return null; }
  }
  function mark(k, v) {
    try { global.localStorage.setItem(NOTE + k, JSON.stringify(v)); return true; } catch (e) { return false; }
  }
  function letGo(k) {
    try { global.localStorage.removeItem(NOTE + k); } catch (e) { /* none to let go */ }
    var S = global.SkriblDraftStore;
    if (S) ['', '|photo', '|music', '|wrap'].forEach(function (x) { S.del(STORE + k + x).catch(function () {}); });
  }
  function why(what, e) { console.error('[skribl] kept while drawn, ' + what + ': ' + (e ? (e.name || 'Error') + ': ' + e.message : 'unknown')); }

  /* ---- a photo and a song: bytes in the store, data: URLs in the editors. A
     wrap is words already (lib/wrappaper.js whole()), kept as they are. ---- */
  function urlOf(blob) {
    return new Promise(function (ok, no) {
      var r = new FileReader();
      r.onload = function () { ok(r.result); };
      r.onerror = function () { no(r.error); };
      r.readAsDataURL(blob);
    });
  }
  function keepBytes(kind, url) {
    if ((url || null) === bytes[kind]) return null;
    bytes[kind] = url || null;
    if (!url) return global.SkriblDraftStore.del(STORE + slot + '|' + kind).catch(function () {});   // taken off: its bytes go too
    return (kind === 'wrap' ? Promise.resolve(new Blob([url])) : fetch(url).then(function (r) { return r.blob(); }))
      .then(function (b) { return global.SkriblDraftStore.put(STORE + slot + '|' + kind, { blob: b }); })
      .catch(function (e) { if (bytes[kind] === url) bytes[kind] = null; throw e; });   // the next write tries again
  }

  /* ---- writing it down ------------------------------------------------------ */
  /* `going`: the page may be gone before the store has it. True when it is
     safe already, whatever happens to the page. */
  function write(going) {
    var S = global.SkriblDraftStore, k = slot, r = rev, mine = ++seq, text, m;
    if (ed.empty()) {
      /* Emptied by the person (New, Clear, the last line undone with nothing
         to redo): nothing to keep, as on the editor's own page. */
      if (owned) letGo(k);
      safe = r;
      return true;
    }
    try { text = ed.text(); m = ed.media(); } catch (e) { why('not written', e); return false; }
    var head = { at: Date.now(), photo: !!m.photo, music: !!m.music, wrap: !!m.wrap, shape: ed.shape() };
    var D = global.SkriblSavedDrafts, base = D && D.base ? D.base() : null;
    if (base) head.base = base;                 // the saved draft it was drawn on, as it stood
    /* The drawing itself in the note only where the page may be going; else a
       note that is there stays as it is until the store has the new one. */
    var here = !!going && text.length < NOTE_MAX && mark(k, Object.assign({ text: text }, head));
    if (!here && !note(k) && !mark(k, head)) return false;
    owned = true;
    begun = r;
    if (here) safe = r;
    if (S) Promise.all([S.put(STORE + k, { at: head.at, text: text }), keepBytes('photo', m.photo), keepBytes('music', m.music), keepBytes('wrap', m.wrap)]).then(function () {
      if (mine !== seq) return;                 // a newer one is on its way
      safe = Math.max(safe, r);
      /* The store has it, so its note need not. No note: the host let it go
         meanwhile, and none is made again. */
      if (note(k)) mark(k, head);
    }, function (e) { why('the store', e); });
    return here;
  }

  /* The editor's own moment to save. A photo or a song still being read is
     waited for: written now, it would be left out. */
  function save() {
    if (!slot || laying || rev === safe) return;
    if (ed.busy()) global.setTimeout(save, 800);
    else write(false);
  }

  global.SkriblKeep = {
    /* The editor's side, once, as it starts: { editor, empty(), busy(),
       shape() -> "WxHxPAGES", text(), media() -> { photo, music, wrap },
       lay(text, media) }. */
    attach: function (o) { ed = o; },
    /* Something changed: the editor's own autosave trigger. */
    changed: function () { rev++; },
    /* The host laid a drawing in: what is on the canvas is the host's too. */
    settle: function () { held = safe = rev; },
    /* Drawn on since the host last had it: ahead of what the host holds. */
    ahead: function () { return !!slot && rev !== held; },
    save: save,
    /* The page may be going: written now. True when it is safe to go. */
    flush: function () {
      if (!slot || laying) return !!slot && rev === held;
      if (rev === safe) return true;
      if (rev === begun && !note(slot)) return true;   // let go by the host, nothing drawn since
      return write(true);
    },
    /* Handed to the host (Add, Done): written as it stands, and the host's. */
    handed: function () { this.flush(); held = rev; },
    /* THE HOST SAYS WHAT THIS EDITOR IS FOR (skribl:compose:keep), once: what
       was kept for it is laid in, then `done`; `done` at once where there is
       nothing. */
    start: function (key, since, done) {
      if (slot || !key || !ed) { done(); return; }
      slot = String(key) + '/' + ed.editor;
      global.setTimeout(sweep, 4000);
      var n = note(slot), was = rev;
      if (!n || !(n.at > (since || 0)) || n.at < Date.now() - DAYS * DAY) { done(); return; }
      laying = true;
      var S = global.SkriblDraftStore, D = global.SkriblSavedDrafts, draft = null;
      function kept(on, x) { return on && S ? S.get(STORE + slot + x) : null; }
      function url(r) { return r && r.blob ? urlOf(r.blob) : null; }
      /* A SAVED DRAFT OPENED HERE (its address names it) comes first: what was
         drawn on it goes over it, while it is still the draft it was drawn on. */
      Promise.resolve(D && D.arriving ? D.arriving() : null).then(function (d) {
        draft = d;
        if (d) held = safe = rev;               // the draft as it came is the draft's
        was = rev;
        return d && n.base !== d.base ? null : n.text ? n : kept(true, '');
      }).then(function (rec) {
        return rec && rec.text && Promise.all([rec, kept(n.photo, '|photo'), kept(n.music, '|music'), kept(n.wrap, '|wrap')]);
      }).then(function (a) {
        return a && Promise.all([a[0], url(a[1]), url(a[2]), a[3] && a[3].blob ? new Response(a[3].blob).text() : null]);
      }).then(function (a) {
        if (!a || rev !== was) return;          // drawn on while it was on its way: what is there stays
        bytes = { photo: a[1], music: a[2], wrap: a[3] };
        ed.lay(a[0].text, bytes);
        if (draft && D.current() !== draft.id) D.resume(draft.id);   // still that draft, to save it again
        owned = true;
        safe = rev;
        held = since ? -1 : rev;                // newer than what the host holds, where it holds one
      }).catch(function (e) { why('not laid in', e); }).then(function () {
        laying = false;
        if (n.text && owned) write(false);      // into the store, and then out of its note
        else save();
        done();
      });
    }
  };

  /* What nobody came back for: a fortnight old, past two dozen, or in the
     store with no note (a host let it go as its page went). */
  function sweep() {
    var all = [], stay = {}, S = global.SkriblDraftStore;
    try {
      for (var i = 0; i < global.localStorage.length; i++) {
        var k = global.localStorage.key(i);
        if (k && k.indexOf(NOTE) === 0) all.push(k.slice(NOTE.length));
      }
    } catch (e) { return; }
    all.map(function (x) { return { k: x, at: (note(x) || {}).at || 0 }; })
      .sort(function (a, b) { return b.at - a.at; })
      .forEach(function (x, j) {
        if (x.k !== slot && (j >= MOST || x.at < Date.now() - DAYS * DAY)) letGo(x.k); else stay[x.k] = 1;
      });
    if (S) S.keys().then(function (ks) {
      ks.forEach(function (x) {
        if (typeof x === 'string' && x.indexOf(STORE) === 0 && !stay[x.slice(STORE.length).split('|')[0]]) S.del(x).catch(function () {});
      });
    }, function () { /* swept another time */ });
  }
})(window);
