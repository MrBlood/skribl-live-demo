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
 * TWO TABS, ONE DOOR, NOTHING LOST (Dec 23; the Pad's own page has had it
 * since T1, lib/othertab.js). A door kept one drawing, and the last tab to
 * write it won: Make's Draw open in two tabs, a line in each, and the first
 * line was gone with nothing said. Now a page signs what it writes (`by`), and
 * writes over the door's drawing only where that drawing is its own: one it
 * wrote, one it laid in, or none. Where it is another tab's that this page
 * never showed, this page's drawing goes to a waiting place of its own beside
 * it (`<slot>~<page>`) and the other is left whole. Opened for that door again,
 * the door's own drawing is laid in as it always was, and one that waits is
 * OFFERED in the Pad's own line and words, with when it was left: "Open it"
 * (what is on the canvas is kept in Drafts first) or "Keep for later" (it goes
 * to Drafts). Only one no open tab still holds: the tabs answer a roll call
 * first. And the host lets go of this page's drawing alone (composehost
 * forget asks this page's editor, `forget`; with none open it leaves a word,
 * and the next editor lets go of what was handed to a host), never of another
 * tab's.
 *
 * AND ONE DRAWING OPEN IN TWO OF THEM (Dec 26; the Pad's own page has had it
 * since Dec 25, lib/othertab.js ONE DRAWING IN TWO TABS). A drawing laid in is
 * that page's to write over, so New there, or every line undone and another
 * drawn, took it out of the door; and the page still showing it had nothing new
 * to write, and wrote nothing. It was nowhere. Now a page with nothing new asks
 * as it goes, and as the door's note changes, whether ANYTHING OF ITS DRAWING
 * IS STILL AT THE DOOR (see): when nothing is, it waits beside it, to be offered
 * the next time, and goes again only once all of it is back at the door (New
 * undone) or in Drafts. A page asleep hears nothing, and one the browser throws
 * away says nothing: so the page letting the drawing go sets it aside as it
 * opened it, for the page it came from, where that page answered the roll call
 * and has not said it was going (leave).
 * The drawings are in a store that a page going cannot read, so a note says
 * WHICH DRAWING IT IS (`of`, gist). And a drawing gone from the door is as often
 * one that was POSTED, with nothing there or the next one begun: a page that
 * lets a drawing go leaves a word of it at the door (LET), and with no such word
 * nothing is kept.
 *
 * Kept a fortnight, as the site keeps a post half written (compose.js KEPT),
 * two dozen at most, the oldest let go first. Compose only: the player and the
 * editors' own pages never load it. Pad and Flip alike: each hands it how it
 * writes itself down and how it is laid in (attach).
 */
(function (global) {
  'use strict';

  var NOTE = 'skribl_kept:', GONE = 'skribl_gone:', LET = 'skribl_let:', STORE = 'compose:', DAY = 864e5, DAYS = 14, MOST = 24;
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
  var bytes = { photo: null, music: null, wrap: null };   // the photo, the song and the wrap as last kept, at `home`
  /* TWO TABS (the header): this page among them; the note of the drawing it
     laid in ({ by, at }); where its own drawing was last written (the slot, or
     its waiting place); a waiting one it opened, let go once this page's own
     writing has it; and the pages that answered the roll call. */
  var me = Math.random().toString(36).slice(2) + Date.now().toString(36);
  var adopted = null, home = '', taking = '', alive = {}, chan = null;
  var beside = false;   // this page has a waiting place of its own, written
  /* ONE DRAWING IN TWO OF THEM: which drawing this page's is, as it last wrote
     it or laid it in (gist); whether it waits beside the door because another
     page let it go (see); the drawing this page opened: which (`from`), and as
     it was then, for the page it came from (leave); and that one once it is put
     there ({ k, o }). */
  var of = null, lent = false, from = null, opened = null, put = null;
  var gave = -1;        // the change that was handed to the host: its note says so (`h`)

  function note(k) {
    try { var v = global.localStorage.getItem(NOTE + k); return v ? JSON.parse(v) : null; } catch (e) { return null; }
  }
  function mark(k, v) {
    try { global.localStorage.setItem(NOTE + k, JSON.stringify(v)); return true; } catch (e) { return false; }
  }
  function unmark(k) { try { global.localStorage.removeItem(NOTE + k); } catch (e) { /* none to let go */ } }
  /* WHAT A HOST HELD AND LET GO OF, for a door (`k`, its slot): a note that
     says it was handed to a host and not drawn on since (`h`) is the drawing
     that host posted, sent or took out, wherever it waits: the copy a page
     handed before it was reloaded among them. One signed and never handed is
     another tab's own, and stays. One from before pages signed theirs is the
     door's, as it always was. */
  function gone(k) {
    try {
      var S = global.localStorage, i, x, n;
      for (i = S.length; i--;) {
        x = S.key(i);
        if (x !== NOTE + k && x.indexOf(NOTE + k + '~') !== 0) continue;
        n = JSON.parse(S.getItem(x) || 'null');
        if (n && (n.h || (!n.by && x === NOTE + k))) S.removeItem(x);
      }
      S.removeItem(GONE + k);
    } catch (e) { /* no storage: nothing was kept */ }
  }
  function letGo(k) {
    unmark(k);
    var S = global.SkriblDraftStore;
    if (S) ['', '|photo', '|music', '|wrap'].forEach(function (x) { S.del(STORE + k + x).catch(function () {}); });
  }
  /* Is what the door holds this page's to write over? None; one kept before
     pages signed theirs; its own; or the one it laid in, as it was then. */
  function holds(n) {
    return !n || !n.by || n.by === me || !!(adopted && n.by === adopted.by && n.at === adopted.at);
  }
  function aside(who) { return slot + '~' + who; }
  /* Where this page's drawing goes now: the door's own place, or beside it. */
  function place() { return holds(note(slot)) ? slot : aside(me); }
  /* WHICH DRAWING IT IS, in a few words a note can hold: when it was begun, how
     many lines it has, where its first two dozen begin, as any copy rounds them,
     its photo, its song, the words waiting in Text's box, its own words, its
     Bloob: when the first was written, and what they say; and the ones that say
     what it shows. From the editor
     as it stands (`first`), never by reading the drawing's text again: that is
     a long one's whole save over again. */
  function gist(m) {
    var f = ed.first(), T = global.SkriblText, w = f.bloob;
    function short(u) { return u ? u.length + ':' + u.slice(-24) : 0; }
    return { b: f.at || 0, n: f.n, l: f.lines.map(function (q) {
      return [Math.round(q.x * 100) / 100, Math.round(q.y * 100) / 100, Math.round(q.t || 0)].join();
    }), r: [short(m.photo), short(m.music), (T && T.words && T.words()) || 0, (w && w.at) || 0, w ? short(w.text) : 0, short(f.told)] };
  }
  /* Is anything of drawing `b` in `a` (each a gist)? One of its lines is enough:
     drawn on with, or undone in part, it is that drawing further along; with
     none of its own, its photo, its song or its words. `whole`: all of it. */
  function shares(a, b, whole) {
    if (!a || !b || (a.b && b.b && a.b !== b.b)) return false;
    var l = b.l.map(function (k) { return a.l.indexOf(k) >= 0; });
    if (whole) return a.n >= b.n && l.every(Boolean) && b.r.every(function (v, i) { return !v || a.r[i] === v; });
    return l.length ? l.some(Boolean) : b.r.some(function (v, i) { return v && a.r[i] === v; });
  }
  /* What was let go at this door, the last six: `kept` where it was filed in
     Drafts first, so that no other page need keep it too. */
  function lets() { try { return JSON.parse(global.localStorage.getItem(LET + slot)) || []; } catch (e) { return []; } }
  function say(list) {
    try {
      if (list.length) global.localStorage.setItem(LET + slot, JSON.stringify(list)); else global.localStorage.removeItem(LET + slot);
    } catch (e) { /* no word of it: another page still showing it keeps nothing more */ }
  }
  function tell(it, kept) {
    if (it) say(lets().filter(function (x) { return !shares(x.of, it); }).concat({ of: it, at: Date.now(), kept: kept ? 1 : 0 }).slice(-6));
  }
  /* Drawing `it` goes from the door, by this page. */
  function leave(it, kept) {
    tell(it, kept);
    from = null;
    if (kept) opened = null; else putAside();
  }
  // ...and waits, as this page opened it, for the page it came from (the header), unless that one has written it down itself.
  function putAside() {
    var o = opened, S = global.SkriblDraftStore, k = o && aside(o.by);
    opened = null;
    if (!o || !alive[o.by] || note(k)) return;
    var head = Object.assign({}, o.head, { by: o.by, at: Date.now(), let: 1 });
    if (!(o.text.length < NOTE_MAX && mark(k, Object.assign({ text: o.text }, head))) && !mark(k, head)) return;
    put = { k: k, o: o };
    if (S) Promise.all([S.put(STORE + k, { at: head.at, text: o.text })].concat(['photo', 'music', 'wrap'].map(function (x) {
      return o.media[x] && blobOf(x, o.media[x]).then(function (b) { return S.put(STORE + k + '|' + x, { blob: b }); });
    }))).catch(function (e) { why('set aside', e); });
  }
  /* Asked of a page with nothing new to write, whose drawing was the door's. */
  function see() {
    if (!slot || laying || !owned || !of || rev !== safe || gave === rev || !(home === slot || lent) || ed.empty()) return;
    var n = note(slot), word = lets().filter(function (x) { return shares(x.of, of); })[0];
    if (lent) {
      // Only all of it: drawn on here since, or undone in part there, the copy that waits has what the door has not.
      if (note(aside(me)) && !(n && shares(n.of, of, true)) && !(word && word.kept)) return;
      // (Or another page has taken it from there, while this one slept: asked of again, as at first.)
      letGo(aside(me));
      beside = lent = false;
      home = slot;
      bytes = { photo: undefined, music: undefined, wrap: undefined };
    }
    if (!word || word.kept || (n && (holds(n) || shares(n.of, of)))) return;
    write(true, aside(me));
    lent = !!note(aside(me));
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
  function blobOf(kind, url) { return kind === 'wrap' ? Promise.resolve(new Blob([url])) : fetch(url).then(function (r) { return r.blob(); }); }
  function keepBytes(k, kind, url) {
    if ((url || null) === bytes[kind]) return null;
    bytes[kind] = url || null;
    if (!url) return global.SkriblDraftStore.del(STORE + k + '|' + kind).catch(function () {});   // taken off: its bytes go too
    return blobOf(kind, url).then(function (b) { return global.SkriblDraftStore.put(STORE + k + '|' + kind, { blob: b }); })
      .catch(function (e) { if (bytes[kind] === url) bytes[kind] = undefined; throw e; });   // the next write tries again
  }

  /* ---- writing it down ------------------------------------------------------ */
  /* `going`: the page may be gone before the store has it. True when it is
     safe already, whatever happens to the page. `to`: beside the door, this
     page's drawing let go of by another (see). */
  function write(going, to) {
    var S = global.SkriblDraftStore, k = to || place(), r = rev, mine = ++seq, text, m;
    if (ed.empty()) {
      /* Emptied by the person (New, Clear, the last line undone with nothing
         to redo): nothing to keep, as on the editor's own page. Its own, and
         never another tab's. */
      if (owned) { if (k === slot) leave(of); letGo(k); if (beside) letGo(aside(me)); beside = lent = false; }
      safe = r;
      return true;
    }
    try { text = ed.text(); m = ed.media(); } catch (e) { why('not written', e); return false; }
    /* A place it has not written yet (the door's own after its waiting one, or
       the other way): its photo, song and wrap are written there whole. */
    if (k !== home) bytes = { photo: undefined, music: undefined, wrap: undefined };
    var head = { at: Date.now(), by: me, photo: !!m.photo, music: !!m.music, wrap: !!m.wrap, shape: ed.shape() };
    var D = global.SkriblSavedDrafts, base = D && D.base ? D.base() : null;
    if (base) head.base = base;                 // the saved draft it was drawn on, as it stood
    head.of = of = gist(m);
    if (to) head.let = 1;
    if (k === slot) {
      // Every line of what this page opened undone, and another drawn: that one is let go as New lets it go.
      if (from && !shares(of, from)) leave(from);
      // At the door (again): not let go; and one put aside for the page it came from is a copy too many, unless that page has drawn on.
      say(lets().filter(function (x) { return !shares(x.of, of); }));
      if (put && shares(of, put.o.head.of, true)) {
        var w = note(put.k);
        if (w && shares(of, w.of, true)) letGo(put.k);
        opened = put.o; from = opened.head.of; put = null;
      }
    }
    /* The drawing itself in the note only where the page may be going; else a
       note that is there stays as it is until the store has the new one. */
    var here = !!going && text.length < NOTE_MAX && mark(k, Object.assign({ text: text }, head));
    if (!here && !note(k) && !mark(k, head)) return false;
    owned = true;
    begun = r;
    home = k;
    if (k !== slot) beside = true;
    if (here) safe = r;
    if (S) Promise.all([S.put(STORE + k, { at: head.at, text: text }), keepBytes(k, 'photo', m.photo), keepBytes(k, 'music', m.music), keepBytes(k, 'wrap', m.wrap)]).then(function () {
      if (mine !== seq) return;                 // a newer one is on its way
      safe = Math.max(safe, r);
      /* The store has it, so its note need not. No note: the host let it go
         meanwhile, and none is made again. Another tab's by now: theirs stays. */
      var n = note(k);
      if (r === gave) head.h = 1;
      if (n && (k !== slot || holds(n))) mark(k, head);
      /* In the door's own place, what waited for this page waits no more: its
         own waiting copy, and one it opened from another tab (opened()). */
      if (k === slot && beside) { letGo(aside(me)); beside = lent = false; }
      if (taking) { letGo(taking); taking = ''; }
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
       first() -> { at, n, lines, bloob }: when it was begun, how many lines, where
       the first two dozen begin, and its own words; shape() -> "WxHxPAGES", text(), media() -> { photo, music, wrap },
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
      if (rev === safe) { see(); return true; }
      if (rev === begun && !note(home || slot)) return true;   // let go by the host, nothing drawn since
      return write(true);
    },
    /* Handed to the host (Add, Done): written as it stands, and the host's.
       Its note says so (`h`), for a host that has to let it go from a page
       that never opened this editor (composehost forget); drawn on again, the
       next write's note does not. */
    handed: function () {
      this.flush();
      held = gave = rev;
      var k = slot ? home || place() : '', n = k ? note(k) : null;
      if (n && (k !== slot || holds(n))) { n.h = 1; mark(k, n); }
    },
    /* THE HOST IS LETTING GO OF THIS PAGE'S DRAWING for `key/editor` (posted,
       sent, taken out: composehost forget, asked as its page may be going).
       Its note goes, where this page keeps it: its waiting place where that is
       where it was last written (the door may be free again by now, and what
       waits there is still this page's); else the door's own place where this
       page holds it, and never where another tab has drawn on since. And what
       else was handed to a host and still waits (gone, below). The same door's
       other editor (a host that does not say which made it names both) is
       answered here too. False where this editor was opened for another door:
       the host leaves a word for that one's next editor. */
    forget: function (k) {
      function door(x) { return x.slice(0, x.lastIndexOf('/')); }
      if (!slot || door(k) !== door(slot)) return false;
      if (k === slot) { unmark(home && home !== slot ? home : place()); of = from = opened = null; }   // the host has it: an empty canvas after lets go of nothing
      gone(k);
      return true;
    },
    /* THE HOST SAYS WHAT THIS EDITOR IS FOR (skribl:compose:keep), once: what
       was kept for it is laid in, then `done`; `done` at once where there is
       nothing. */
    start: function (key, since, done) {
      if (slot || !key || !ed) { done(); return; }
      slot = String(key) + '/' + ed.editor;
      global.setTimeout(sweep, 4000);
      rollCall();
      global.addEventListener('storage', function (e) { if (e.key === NOTE + slot) see(); });
      /* A host let go of this door's drawing from a page that had no editor
         open for it, and left a word (composehost forget). */
      try { if (global.localStorage.getItem(GONE + slot)) gone(slot); } catch (e) { /* no storage */ }
      var n = note(slot), was = rev;
      if (!n || !(n.at > (since || 0)) || n.at < Date.now() - DAYS * DAY) {
        /* Not laid in: one past its fortnight, or the drawing the host is
           laying in itself, which was handed to it (`h`; or kept before pages
           signed theirs). This page's to write over, either way. One signed
           and never handed is another tab's that no host holds: it stays. */
        if (n && (!n.by || n.h || n.at < Date.now() - DAYS * DAY)) adopted = { by: n.by, at: n.at };
        done();
        offer();
        return;
      }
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
        home = slot;
        ed.lay(a[0].text, bytes);
        adopted = { by: n.by, at: n.at };       // shown here, so this page may write over it
        of = from = gist(bytes);
        if (n.by) opened = { by: n.by, text: a[0].text, media: Object.assign({}, bytes), head: { photo: n.photo, music: n.music, wrap: n.wrap, shape: n.shape, of: of } };
        global.setTimeout(function () { if (opened && !alive[opened.by]) opened = null; }, 3000);   // nobody to keep it for
        if (draft && D.current() !== draft.id) D.resume(draft.id);   // still that draft, to save it again
        owned = true;
        safe = rev;
        held = since ? -1 : rev;                // newer than what the host holds, where it holds one
      }).catch(function (e) { why('not laid in', e); }).then(function () {
        laying = false;
        if (n.text && owned) write(false);      // into the store, and then out of its note
        else save();
        done();
        offer();
      });
    }
  };

  /* ---- another tab's drawing, waiting for this door (the header's TWO TABS) -- */
  /* The roll call: a page holding this door answers with its name, so what an
     open tab is still drawing is never offered to another. */
  function rollCall() {
    try {
      chan = new global.BroadcastChannel('skribl-kept:' + slot);
      chan.onmessage = function (e) {
        var d = e.data || {};
        if (d.who) chan.postMessage({ here: me });
        if (d.here) alive[d.here] = true;
        if (d.gone) delete alive[d.gone];
      };
      global.addEventListener('pagehide', function (e) { if (!e.persisted) chan.postMessage({ gone: me }); });
    } catch (e) { chan = null; }
  }
  /* What waits beside this door, from pages that are gone: newest first. */
  function waiting() {
    var out = [], pre = NOTE + slot + '~';
    try {
      for (var i = 0; i < global.localStorage.length; i++) {
        var k = global.localStorage.key(i);
        if (!k || k.indexOf(pre) !== 0) continue;
        var who = k.slice(pre.length), n = note(slot + '~' + who);
        if (n && who !== me && !alive[who] && n.at > Date.now() - DAYS * DAY) out.push({ k: slot + '~' + who, at: n.at });
      }
    } catch (e) { /* no storage: nothing waits */ }
    /* One set aside whose drawing is whole at the door after all (New undone
       while the page it was for was asleep) is a copy too many. */
    var at = (note(slot) || {}).of;
    out = out.filter(function (w) {
      var n = note(w.k);
      if (!n.let || !shares(at, n.of, true)) return true;
      letGo(w.k);
      return false;
    });
    return out.sort(function (a, b) { return b.at - a.at; });
  }
  /* A kept drawing as the editor is handed one: its words, and its photo, its
     song and its wrap out of the store. Null where it is no longer there. */
  function fetchKept(k) {
    var n = note(k), S = global.SkriblDraftStore;
    if (!n) return Promise.resolve(null);
    function kept(on, x) { return on && S ? S.get(STORE + k + x) : null; }
    function url(r) { return r && r.blob ? urlOf(r.blob) : null; }
    return Promise.resolve(n.text ? n : kept(true, '')).then(function (rec) {
      return rec && rec.text ? Promise.all([rec.text, kept(n.photo, '|photo'), kept(n.music, '|music'), kept(n.wrap, '|wrap')]) : null;
    }).then(function (a) {
      return a && Promise.all([a[0], url(a[1]), url(a[2]), a[3] && a[3].blob ? new Response(a[3].blob).text() : null]);
    }).then(function (a) {
      return a && { text: a[0], media: { photo: a[1], music: a[2], wrap: a[3] }, at: n.at };
    });
  }
  /* THE OFFER, once the door's own drawing is in: the Pad's own line and words
     (lib/othertab.js line), one waiting drawing at a time, the newest first.
     "Keep for later" files it in Drafts as it is (the editor's `later`), and
     only then lets it go. "Open it" keeps what is on the canvas in Drafts
     first (the editor's `keepShown`), lays the other in as any kept drawing is
     laid in, and lets it go once this page's own writing has it. Where Drafts
     cannot take what is on the canvas (no network, a photo still being read),
     it waits where it is kept instead, as another tab's would, and this page
     goes on under a new name (the Pad's own page does the same: lib/othertab.js
     D2); only where even that cannot be written is nothing opened, and the
     line says so. Not now leaves it waiting, to be offered the next time. */
  function offer() {
    var T = global.SkriblOtherTab;
    if (!T || !T.line || !ed.later) return;
    function go() {
      var list = waiting(), q = T.line();
      if (!list.length) { q.bar.hidden = true; return; }
      var entry = list[0];
      function busy(on) { q.open.disabled = q.later.disabled = !!on; }
      function gone() { letGo(entry.k); go(); }   // nothing left of it to show: no question
      q.words.textContent = T.words(entry.at);
      q.x.onclick = function () { q.bar.hidden = true; };
      q.later.onclick = function () {
        busy(true);
        fetchKept(entry.k).then(function (rec) {
          if (!rec) { busy(false); gone(); return null; }
          return Promise.resolve(ed.later(rec.text, rec.media, rec.at)).then(function (ok) {
            busy(false);
            if (!ok) return;                    // (kept in Drafts, and the editor said where)
            tell((note(entry.k) || {}).of, true);
            gone();
          });
        }).catch(function (e) { busy(false); why('not kept for later', e); });
      };
      q.open.onclick = function () {
        busy(true);
        fetchKept(entry.k).then(function (rec) {
          if (!rec) { busy(false); gone(); return null; }
          var full = !ed.empty();
          return Promise.resolve(full && ed.keepShown ? ed.keepShown() : !full).then(function (ok) { return !!ok; }, function () { return false; })
            .then(function (ok) {
              busy(false);
              if (!ok) {
                if (rev !== safe && !write(true)) { q.words.textContent = T.noRoom; return; }
                me = Math.random().toString(36).slice(2) + Date.now().toString(36);
                adopted = opened = from = null;
                beside = lent = false;
                home = '';
                if (ed.fresh) ed.fresh();       // Text's box is the other's to fill: this page's words wait with its drawing
              }
              else if (full && place() === slot) leave(of, true);
              q.bar.hidden = true;
              laying = true;
              try {
                bytes = { photo: undefined, music: undefined, wrap: undefined };   // written whole, wherever this page writes
                ed.lay(rec.text, rec.media);
              } finally { laying = false; }
              owned = true;
              taking = entry.k;
              rev++;
              save();                           // a photo or a song still being read is waited for
              if (full && ok && ed.note) ed.note('The drawing you had open is in Drafts');
              global.setTimeout(go, 600);      // another may wait behind it
            });
        }).catch(function (e) { busy(false); why('not opened', e); });
      };
      busy(false);
      q.bar.hidden = false;
    }
    /* An open tab answers within a frame or two. */
    if (chan) { try { chan.postMessage({ who: true }); } catch (e) { /* closed */ } global.setTimeout(go, 300); } else go();
  }

  /* What nobody came back for: a fortnight old, past two dozen, or in the
     store with no note (a host let it go as its page went). And a host's word
     for a door nobody has opened since (GONE), a fortnight on. */
  function sweep() {
    var all = [], stay = {}, S = global.SkriblDraftStore;
    try {
      for (var i = global.localStorage.length; i--;) {
        var k = global.localStorage.key(i);
        if (k && k.indexOf(NOTE) === 0) all.push(k.slice(NOTE.length));
        else if (k && k.indexOf(LET) === 0 && !((JSON.parse(global.localStorage.getItem(k)).pop() || {}).at > Date.now() - DAYS * DAY)) global.localStorage.removeItem(k);
        else if (k && k.indexOf(GONE) === 0 && !(+global.localStorage.getItem(k) > Date.now() - DAYS * DAY)) global.localStorage.removeItem(k);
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
