/* TWO TABS, TWO DRAWINGS, NOTHING LOST (SK-AUD-006; the owner's pick T1).
 *
 * Both editors keep one autosave slot in localStorage. Two tabs of one editor
 * shared it and the last to write won: tab A draws, tab B draws, and A's
 * drawing was gone the moment A closed. v321 (PF-008) said so in the tab that
 * lost the slot and offered to take it back -- which still needed someone to
 * press a button before closing the tab.
 *
 * Now no save replaces another tab's drawing. The slot remembers who wrote it
 * (`<key>:owner`, { w: writer, at: time }). A tab about to write over a drawing
 * it neither wrote nor opened moves that drawing aside first, to
 * `<key>:waiting:<writer>`; a tab that writes the slot takes its own waiting
 * copy back. So the slot always holds the newest drawing, and every other
 * tab's newest drawing waits beside it.
 *
 * On the next visit the newest opens, as it always did, and a waiting drawing
 * is OFFERED in one line that says when it was left: "Open it" or "Keep for
 * later" (it goes to Drafts). Only a drawing no open tab is still holding: the
 * tabs answer a roll call on a BroadcastChannel first.
 *
 * ONE QUESTION, ANSWERED ONCE (D2, the owner's pick A). "Open it" used to put
 * this tab's drawing where the other had waited, so the reload asked the same
 * question about the drawing just left, and "Open it" again swapped them back,
 * forever. Now it keeps this tab's drawing in Drafts first, as Save draft makes
 * one, and after the reload one note says where it went. Only if Drafts can't
 * take it does it wait in the other's place, as before: nothing is lost either
 * way. And the editor's "Draft restored" waits until no question is showing;
 * said at boot, it sat on the question's words.
 *
 *   var slot = SkriblOtherTab.slot(key)
 *   slot.read()           the newest drawing (the slot's text), or null
 *   slot.write(text)      write this tab's drawing; moves another's aside.
 *                         Throws what localStorage throws (a full store).
 *   slot.remove()         this tab's drawing is finished (posted, cleared):
 *                         removes it, never another tab's
 *   slot.adopt()          this tab just opened the drawing in the slot, so it
 *                         may write over that one without moving it
 *   slot.offer({ later(text, at) -> Promise<bool>, current() -> text,
 *                keep() -> Promise<bool>, fresh(), restored, note(words) })
 *                         after the editor has restored: offer what waits.
 *                         "Open it" keeps this tab's drawing in Drafts (keep();
 *                         if it can't, current() waits in the other's place),
 *                         makes the other the newest and reloads. note() is
 *                         the visit's one note, said once no question shows:
 *                         where "Open it" put the last drawing, or "Draft
 *                         restored" when the editor restored one.
 *   slot.frozen()         true once "Open it" has run: write nothing more
 *   slot.wouldMove()      a write now would move another tab's drawing aside
 *                         (a flush with nothing new skips it, or a tab closing
 *                         would make its older drawing the newest)
 *   slot.texts()          every drawing this slot keeps, as text: the newest
 *                         and each one waiting, this tab's and every other's.
 *                         null if any of them will not read (so nothing is
 *                         ever concluded from part of the list)
 *
 * Both editors call the same few; what differs is passed in -- how a drawing
 * becomes a draft, and what this tab is holding now.
 *
 * EACH DRAWING'S OWN BYTES (the developer audit of Dec 24, its fifth: "a
 * drawing can come back over another tab's photo"). A photo, a song and a
 * wrap's paper are too big for the slot, so their bytes go to the store
 * (lib/draftstore.js), and they went there under ONE key for every tab: tab
 * B's photo took the place of tab A's, and A's drawing, opened again, came
 * back over B's photo when the two files had one name (a phone names its
 * photos alike), and with no photo at all when they had two.
 *
 *   var bytes = SkriblOtherTab.bytes({ store, bases, texts, live, legacy, alone })
 *   bytes.mint()          a key of its own for a file just attached: an id,
 *                         which the drawing's copy names beside the file's name
 *   bytes.key(base, id)   where those bytes are kept ('pad:photo:<id>'); with
 *                         no id, the old one key ('pad:photo'), which a copy
 *                         from before this still reads
 *   bytes.wrote(text)     a copy was written: the ids it names are no longer
 *                         this page's alone
 *   bytes.has(base, id)   are the bytes there? (a holder writes them again)
 *   bytes.sweep(old)      take away what no drawing names any more (below);
 *                         `old`: the one keys from before this, too. A
 *                         promise of the keys it took.
 *
 * WHAT IS UNDER AN ID NEVER CHANGES: another file is another id. So two tabs
 * that opened one drawing hold one id, and neither can change what the other
 * reads.
 *
 * NOTHING IS TAKEN AWAY WHILE A DRAWING NAMES IT, and the sweep is the only
 * thing that takes bytes away. A key goes when no copy this slot keeps
 * (texts()) and nothing this page holds (`live`) names its id, AND one of:
 *   - no other tab of this editor is open (`alone`, the roll call): then
 *     nobody else can be holding it, and it goes at once, as it always did;
 *   - this page made it and never wrote a copy naming it (a photo picked and
 *     changed before the first save): nobody else can know of it;
 *   - it is more than a day old.
 * With another tab open, what is let go stays a day: that tab may have opened
 * the same drawing and hold the same file, with a copy not written yet. A tab
 * asleep answers no roll call; so a tab that holds a file asks, after it
 * saves, whether its bytes are still there, and writes them again if not
 * (the editor's own doing: editor_draft.js bytesStillThere). And if the
 * texts cannot all be read, nothing goes.
 *
 *   slot.alone()          a promise: true when no other tab of this editor
 *                         answers the roll call (false where there is no way
 *                         to ask)
 */
(function (global) {
  'use strict';
  var doc = global.document;
  function ls() { try { return global.localStorage; } catch (_) { return null; } }
  function ss() { try { return global.sessionStorage; } catch (_) { return null; } }

  // When a waiting drawing was left: its time today, its day before that.
  function when(at) {
    if (!at) return '';
    try {
      var d = new Date(at);
      var tm = d.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
      if (d.toDateString() === new Date().toDateString()) return ' at ' + tm;
      return ' on ' + d.toLocaleDateString([], { month: 'short', day: 'numeric' }) + ' at ' + tm;
    } catch (_) { return ''; }
  }

  /* THE QUESTION'S ONE LINE, made once a page: its words, Open it, Keep for
     later and Not now. The editors' own pages ask with it (offer, below), and
     so does a drawing kept over a host's page (lib/composekeep.js): one
     question, in one place, in the same words. */
  var asked = null;
  function line() {
    if (asked) return asked;
    var bar = doc.createElement('div');
    bar.className = 'othertab';
    bar.setAttribute('role', 'status');
    bar.setAttribute('aria-live', 'polite');
    bar.innerHTML = '<span class="othertab-words"></span>'
      + '<button type="button" class="othertab-open">Open it</button>'
      + '<button type="button" class="othertab-later">Keep for later</button>'
      + '<button type="button" class="othertab-x" aria-label="Not now">'
      + '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" '
      + 'stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button>';
    bar.hidden = true;
    doc.body.appendChild(bar);
    asked = { bar: bar, words: bar.querySelector('.othertab-words'), open: bar.querySelector('.othertab-open'),
              later: bar.querySelector('.othertab-later'), x: bar.querySelector('.othertab-x') };
    return asked;
  }
  function waitingWords(at) { return 'Another drawing is waiting, from a different tab' + when(at) + '.'; }
  var NO_ROOM = 'There\u2019s no room here to keep both. Keep it for later instead.';

  function slot(key) {
    var me = Math.random().toString(36).slice(2) + Date.now().toString(36);
    var OWNER = key + ':owner';
    var WAIT = key + ':waiting:';
    var KEPT = key + ':kept';   // sessionStorage: "Open it" kept this tab's drawing in Drafts
    var adopted = null;   // the owner record of the drawing this tab opened
    var frozen = false;   // set by "Open it": this page is about to reload
    var alive = {};       // writers that answered the roll call
    var heard = 0;        // ...and how many answers there have been, for a roll call of its own (alone)
    var chan = null;
    try {
      chan = new global.BroadcastChannel('skribl-tabs:' + key);
      chan.onmessage = function (e) {
        var m = e.data || {};
        if (m.who) chan.postMessage({ here: me });
        if (m.here) { alive[m.here] = true; heard++; }
      };
    } catch (_) { chan = null; }
    /* Is this the only tab of this editor open? The roll call the question
       waits for (offer), asked again: an open tab answers within a frame or
       two. With no way to ask, somebody may be there. */
    function alone() {
      return new Promise(function (resolve) {
        if (!chan) { resolve(false); return; }
        var was = heard;
        try { chan.postMessage({ who: true }); } catch (_) { resolve(false); return; }
        setTimeout(function () { resolve(heard === was); }, 300);
      });
    }

    function owner() {
      try { return JSON.parse(ls().getItem(OWNER) || 'null'); } catch (_) { return null; }
    }
    // A slot nobody signed (written before this, or empty) is anybody's.
    function mine(o) {
      return !o || !o.w || o.w === me || !!(adopted && o.w === adopted.w && o.at === adopted.at);
    }

    function write(text) {
      if (frozen) return;
      var s = ls();
      if (!s) throw new Error('no localStorage');
      var o = owner();
      var cur = s.getItem(key);
      if (cur && !mine(o)) {
        try {
          s.setItem(WAIT + o.w, JSON.stringify({ w: o.w, at: o.at, data: cur }));
        } catch (full) {
          // No room to move theirs: leave it in the slot and keep this tab's
          // drawing aside instead. Both survive, or the error says why.
          s.setItem(WAIT + me, JSON.stringify({ w: me, at: Date.now(), data: text }));
          return;
        }
      }
      s.setItem(key, text);
      try { s.setItem(OWNER, JSON.stringify({ w: me, at: Date.now() })); } catch (_) {}
      adopted = null;
      try { s.removeItem(WAIT + me); } catch (_) {}
    }

    function remove() {
      var s = ls();
      if (!s || frozen) return;
      try {
        if (mine(owner())) { s.removeItem(key); s.removeItem(OWNER); }
        s.removeItem(WAIT + me);
      } catch (_) {}
    }

    function adopt() { adopted = owner(); }
    // Would a write now move another tab's drawing aside? A tab closing with
    // nothing new must not: it would make its old drawing the newest.
    function wouldMove() {
      var s = ls();
      try { return !!(s && s.getItem(key) && !mine(owner())); } catch (_) { return false; }
    }

    function waiting() {
      var s = ls(), out = [];
      if (!s) return out;
      for (var i = 0; i < s.length; i++) {
        var k = s.key(i);
        if (!k || k.indexOf(WAIT) !== 0) continue;
        try {
          var rec = JSON.parse(s.getItem(k));
          if (rec && rec.data && rec.w !== me && !alive[rec.w]) out.push({ key: k, at: rec.at || 0, data: rec.data });
        } catch (_) {}
      }
      return out.sort(function (a, b) { return b.at - a.at; });
    }

    /* Every drawing this slot keeps, as text, for whoever asks what they
       name (bytes(), below). ALL OR NOTHING: a list with one copy missing
       would say that copy names nothing. */
    function texts() {
      var s = ls(), out = [];
      if (!s) return null;
      try {
        var cur = s.getItem(key);
        if (cur) out.push(cur);
        for (var i = 0; i < s.length; i++) {
          var k = s.key(i);
          if (!k || k.indexOf(WAIT) !== 0) continue;
          var rec = JSON.parse(s.getItem(k));
          if (!rec || typeof rec.data !== 'string') return null;
          out.push(rec.data);
        }
      } catch (_) { return null; }
      return out;
    }

    var bar = null;
    function hide() { if (bar) bar.hidden = true; }
    function offer(opts) {
      opts = opts || {};
      // The visit's one note: where "Open it" put the drawing this tab had
      // open (marked just before its reload), or else "Draft restored".
      var owed = null;
      try {
        var t = ss();
        if (t && t.getItem(KEPT)) { t.removeItem(KEPT); owed = 'The drawing you had open is in Drafts'; }
      } catch (_) {}
      if (!owed && opts.restored) owed = 'Draft restored';
      function say() { var w = owed; owed = null; if (w && opts.note) opts.note(w); }
      function go() {
        var list = waiting();
        if (!list.length) { hide(); say(); return; }
        var entry = list[0];
        var q = line();
        bar = q.bar;
        q.x.onclick = function () { hide(); say(); };
        var words = q.words;
        var openBtn = q.open;
        var laterBtn = q.later;
        words.textContent = waitingWords(entry.at);
        /* OPENED THE WAY EVERY VISIT OPENS ONE. The other becomes the newest
           and the page reloads: the editor's own boot restore -- the tested
           path, media and all -- does the rest. Nothing is replaced until this
           tab's drawing is safe: in Drafts, or else (`aside`) waiting in the
           other's place. If there is no room for that, nothing is. */
        function swap(aside, kept) {
          var s = ls();
          var put = [];
          try {
            if (aside) {
              var id = 'kept-' + Date.now().toString(36);
              s.setItem(WAIT + id, JSON.stringify({ w: id, at: Date.now(), data: aside }));
              put.push(WAIT + id);
            }
            /* THE QUESTION MAY HAVE STOOD A WHILE (the developer audit of Dec
               24, its fourth and eighth): another tab can have drawn on since,
               and the slot then holds a drawing newer than the one this page
               is showing and just kept. Written over here, its newest line
               was in no tab, no draft and no waiting copy. So what the slot
               holds, if this tab neither wrote nor opened it, waits, exactly
               as a write would have made it wait (write(), above). */
            var o = owner(), cur = s.getItem(key);
            if (cur && !mine(o)) {
              s.setItem(WAIT + o.w, JSON.stringify({ w: o.w, at: o.at, data: cur }));
              put.push(WAIT + o.w);
            }
            s.setItem(key, entry.data);
            s.setItem(OWNER, JSON.stringify({ w: 'opened-' + Date.now().toString(36), at: Date.now() }));
            s.removeItem(entry.key);
          } catch (_) {
            put.forEach(function (k) { try { s.removeItem(k); } catch (e) {} });
            words.textContent = NO_ROOM;
            return;
          }
          if (kept) { try { ss().setItem(KEPT, '1'); } catch (_) {} }
          /* Words in Text's box go with the drawing that waits (they are in
             it: `aside`), so the box is the other's to fill after the reload. */
          if (aside && opts.fresh) opts.fresh();
          frozen = true;
          hide();
          (opts.open || function () { global.location.reload(); })();
        }
        openBtn.onclick = function () {
          var current = opts.current ? opts.current() : null;
          if (!current || !opts.keep) { swap(current, false); return; }
          laterBtn.disabled = openBtn.disabled = true;
          Promise.resolve().then(opts.keep).then(function (ok) { return !!ok; }, function () { return false; })
            .then(function (ok) {
              laterBtn.disabled = openBtn.disabled = false;
              swap(ok ? null : (opts.current() || current), ok);
            });
        };
        laterBtn.onclick = function () {
          laterBtn.disabled = openBtn.disabled = true;
          Promise.resolve(opts.later(entry.data, entry.at)).then(function (ok) {
            laterBtn.disabled = openBtn.disabled = false;
            if (!ok) return;   // not kept: it stays waiting, and the editor said why
            owed = null;       // the editor said where it went: that was the note
            try { ls().removeItem(entry.key); } catch (_) {}
            go();
          }, function () { laterBtn.disabled = openBtn.disabled = false; });
        };
        bar.hidden = false;
      }
      // Nothing waiting, nothing to ask: the note is said at once.
      if (!waiting().length) say();
      // The roll call: an open tab answers within a frame or two.
      if (chan) { chan.postMessage({ who: true }); setTimeout(go, 300); } else go();
    }

    return { id: me, read: function () { var s = ls(); return s ? s.getItem(key) : null; },
             write: write, remove: remove, adopt: adopt, offer: offer, waiting: waiting, hide: hide, wouldMove: wouldMove,
             texts: texts, alone: alone, frozen: function () { return frozen; } };
  }

  /* EACH DRAWING'S OWN BYTES (the header says why and the rule). `opts`:
       store    lib/draftstore.js's four verbs
       bases    the kinds this editor keeps (['pad:photo', 'pad:music', ...])
       texts    () -> every copy that may name an id, or null (slot.texts)
       live     () -> the ids this page holds now, written yet or not
       legacy   (base, texts) -> true while a copy still names a file of
                this kind and no id: the old one key is still somebody's
       alone    () -> a promise: no other tab of this editor is open
                (slot.alone); without it, somebody may be */
  var DAY = 24 * 60 * 60 * 1000;
  function bytes(opts) {
    var minted = {};   // this page's ids: true once a copy naming it was written
    function mint() {
      var id = Date.now().toString(36) + '.' + Math.random().toString(36).slice(2, 10);
      minted[id] = false;
      return id;
    }
    function keyOf(base, id) { return id ? base + ':' + id : base; }
    function wrote(text) {
      if (typeof text !== 'string') return;
      Object.keys(minted).forEach(function (id) { if (!minted[id] && text.indexOf(id) >= 0) minted[id] = true; });
    }
    // An id begins with when it was made, so its age needs no read of its bytes.
    function age(id) {
      var t = parseInt(String(id).split('.')[0], 36);
      return isFinite(t) && t > 0 ? Date.now() - t : 0;
    }
    function has(base, id) {
      if (!opts.store || !id) return Promise.resolve(true);
      return opts.store.keys().then(function (ks) { return ks.indexOf(keyOf(base, id)) >= 0; });
    }
    function del(k) { return opts.store.del(k).then(function () { return k; }, function () { return null; }); }
    function sweep(old) {
      var store = opts.store;
      if (!store) return Promise.resolve([]);
      var nobody = opts.alone ? Promise.resolve().then(opts.alone).then(function (a) { return a === true; }, function () { return false; })
                              : Promise.resolve(false);
      return nobody.then(function (alone) { return store.keys().then(function (ks) {
        // Read AFTER the roll call and the keys: a copy written meanwhile is seen.
        var texts = opts.texts();
        if (!texts) return [];
        var live = opts.live ? opts.live() : [];
        var named = function (id) { return live.indexOf(id) >= 0 || texts.some(function (t) { return t.indexOf(id) >= 0; }); };
        var gone = [], olds = [];
        ks.forEach(function (k) {
          if (typeof k !== 'string') return;
          opts.bases.forEach(function (base) {
            if (k === base) { if (old) olds.push(k); return; }
            if (k.indexOf(base + ':') !== 0) return;
            var id = k.slice(base.length + 1);
            if (!id || named(id)) return;
            if (alone || minted[id] === false || age(id) > DAY) gone.push(k);
          });
        });
        /* The one keys from before this. Still somebody's while a copy names
           a file of that kind and no id (`legacy`). With another tab open,
           which may be a page of the old code between writing them and naming
           them, they are read for their own date (a paper's has none, and the
           old code named it before it wrote it). */
        var oldGone = Promise.all(olds.map(function (k) {
          var mine = true;
          try { mine = !!opts.legacy(k, texts); } catch (_) { mine = true; }
          if (mine) return null;
          if (alone) return del(k);
          return store.get(k).then(function (rec) {
            return (!rec || !rec.savedAt || Date.now() - rec.savedAt > DAY) ? del(k) : null;
          }, function () { return null; });
        }));
        return Promise.all([Promise.all(gone.map(del)), oldGone]).then(function (r) {
          return r[0].concat(r[1]).filter(Boolean);
        });
      }); }).catch(function () { return []; });
    }
    return { mint: mint, key: keyOf, wrote: wrote, has: has, sweep: sweep };
  }

  /* WHAT BOTH EDITORS DO WITH THE QUESTION'S TWO ANSWERS, on their own pages
     and over a host's (said once here: the Pad and Flip each pass what
     differs, how a waiting drawing becomes a draft and how they say a thing).
     WORDS WAITING IN TEXT'S BOX ARE NEVER DROPPED BY EITHER (Dec 23). Drafts
     holds a drawing and never that box. So a waiting drawing with words not
     written yet is not filed without them: it stays waiting, whole, and
     Open it brings it back with its words (until then it was filed, an empty
     draft where there were only words, and they were gone). And what is on
     the canvas with words waiting is not kept in Drafts either: keepShown
     says no, the drawing waits whole where it is kept, and Text's box is
     emptied for the other's words (wordsAway), this tab's own being in the
     drawing that waits. */
  function wordsAway() { if (global.SkriblText && global.SkriblText.forget) global.SkriblText.forget(); }
  function keepShown() {
    var D = global.SkriblSavedDrafts, T = global.SkriblText;
    if (T && T.words && T.words()) return false;
    return D && D.keepShown ? D.keepShown() : false;
  }
  /* `kind` 'pad' or 'flip'; `words`: it has words in Text's box; `say`: the
     editor's own toast. True once it is in Drafts, named for where it came
     from; the toast says where it went, or why it could not. */
  function keepLater(kind, payload, at, words, say) {
    var D = global.SkriblSavedDrafts, STAYS = 'Couldn\u2019t keep it \u2014 it stays waiting';
    if (words) { say(STAYS); return false; }
    if (!D || !D.keep) return false;
    var t = at ? new Date(at).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }) : '';
    return D.keep(kind, 'From another tab' + (t ? ', ' + t : ''), payload).then(
      function () { say(D.where() === 'account' ? 'Kept in your drafts' : 'Kept in Drafts on this browser'); return true; },
      function (e) { say((e && e.message) || STAYS); return false; });
  }

  /* `line()`: the question's line itself ({ bar, words, open, later, x }), for a
     keeper with a store of its own; `words(at)` and `noRoom`, what it says. */
  global.SkriblOtherTab = { slot: slot, line: line, words: waitingWords, noRoom: NO_ROOM,
                            keepLater: keepLater, keepShown: keepShown, wordsAway: wordsAway, bytes: bytes };
})(window);
