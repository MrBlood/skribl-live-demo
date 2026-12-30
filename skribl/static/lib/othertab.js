/* TWO TABS, TWO DRAWINGS, NOTHING LOST (SK-AUD-006; the owner's pick T1).
 *
 * Both editors keep one autosave slot in localStorage. Two tabs of one editor
 * shared it and the last to write won: tab A draws, tab B draws, and A's
 * drawing was gone the moment A closed. v321 (PF-008) said so in the tab that
 * lost the slot and offered to take it back -- which still needed someone to
 * press a button before closing the tab.
 *
 * Now no save replaces another tab's drawing. The slot remembers who wrote it
 * (`<key>:owner`, { w: writer, at: time, saw: the copies it had seen }). A tab about to write over a drawing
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
 *   slot.watch(now)       now() -> this page's drawing as it is kept, or null
 *                         with nothing on it: what the next three ask of it
 *   slot.aside()          nothing new here, and the slot is another tab's:
 *                         this page's drawing waits beside it, if nothing of
 *                         it is left there (below, ONE DRAWING IN TWO TABS)
 *   slot.leave()          another drawing is taking this one's place here (a
 *                         file opened; remove() says it by itself)
 *   SkriblOtherTab.done() this page's drawing is kept elsewhere now, as it
 *                         stands: posted, or in Drafts
 *   SkriblOtherTab.heard()   another tab of this editor has been heard from
 *   SkriblOtherTab.park()    this page's drawing makes way, and its maker's
 *                         Studio is owed it and could not be given it whole
 *                         (lib/savedrafts.js): it waits, to be offered.
 *                         Its key, for unpark(key): the Studio has it now
 *   slot.texts()          every drawing this slot keeps, as text: the newest
 *                         and each one waiting, this tab's and every other's.
 *                         null if any of them will not read (so nothing is
 *                         ever concluded from part of the list)
 *
 * Both editors call the same few; what differs is passed in -- how a drawing
 * becomes a draft, and what this tab is holding now.
 *
 * ONE DRAWING IN TWO TABS (Dec 25; the second cold read of the fix below, a
 * whole drawing each time). A drawing opened in a second tab is that tab's to
 * write over (adopt). So New there, or a file opened, or Clear and another
 * drawn, took it out of the slot, and nothing was moved aside, since it was
 * that tab's own; and the first tab, which still showed it, closed with
 * nothing new to write and left the newest alone. It was nowhere. Now a page
 * with nothing new asks, as it is put away or closed, whether ANYTHING OF ITS
 * DRAWING IS STILL IN THE NEWEST COPY (carries): one line of it is enough,
 * since drawn on with, or undone in part, it is that drawing further along.
 * When nothing is, it waits as any other tab's does. And it asks at once when
 * the slot is emptied by another tab: one the browser throws away in the
 * background says nothing as it goes. NOR DOES ONE ALREADY ASLEEP hear that,
 * so the tab letting the drawing go sets it aside, as it opened it, for the
 * page it came from, if that page answered the roll call as this one opened
 * and has not said it was going (leave). A copy set aside so is marked
 * (`let`): it goes again when the drawing turns out to be whole in the slot
 * after all (New undone), or in another that waits. What was posted, or filed
 * in Drafts, as it stands or drawn on since, is kept already and waits for
 * nobody (done; lib/savedrafts.js unchanged); nor does one that waits already,
 * left by a tab that had opened it and has gone. What is left: a tab asleep
 * before the other one opened.
 *
 * TWO TABS CLOSED IN ONE BREATH (Dec 27; the iPhone's own engine, asked). Safari tells
 * one tab what another has written a moment late. So the second to close took
 * the slot for its own still, and wrote over the drawing the first had put
 * there an instant before. A page put away with another about leaves its
 * drawing where it would wait as well (write, `away`): whole in the slot at
 * the next visit, as it is but for that, it goes without a word.
 *
 * AND ONE CLOSED WHILE THE OTHER STAYS OPEN (Dec 28; a row that was red once in
 * a hundred, on a slow machine). The same late moment, and the one written over
 * is there still: closed later, with nothing new, it found its lines in the
 * newest copy, one being enough, and left; its last line, or the words just
 * typed on its back, were nowhere. So whoever writes the newest signs it with
 * the copies it had SEEN (`saw`: who wrote each, and when), and carries on what
 * the one before it had. A page whose last copy is not among them was written
 * over by one that did not know (ranOver): it asks for the whole of its drawing
 * there and not for a line of it, and what is not there waits, at once where
 * the browser tells it so, else as it goes. (A page from before this signs with
 * none: it is asked the harder question too, and no more than that.)
 *
 * EACH DRAWING'S OWN BYTES (the developer audit of Dec 24, its fifth: "a
 * drawing can come back over another tab's photo"). A photo, a song and a
 * wrap's paper are too big for the slot, so their bytes go to the store
 * (lib/draftstore.js), and they went there under ONE key for every tab: tab
 * B's photo took the place of tab A's, and A's drawing, opened again, came
 * back over B's photo when the two files had one name (a phone names its
 * photos alike), and with no photo at all when they had two.
 *
 *   var bytes = SkriblOtherTab.bytes({ name, store, bases, texts, live,
 *                                      legacy, loose, hold, held, unhold })
 *   bytes.mint()          a key of its own for a file just attached: an id,
 *                         which the drawing's copy names beside the file's name
 *   bytes.key(base, id)   where those bytes are kept ('pad:photo:<id>'); with
 *                         no id, the old one key ('pad:photo')
 *   bytes.note()          say again what this page holds (below): after
 *                         anything it took up or let go
 *   bytes.has(base, id)   are the bytes there? Rejects when the store cannot
 *                         be asked: that is not "no" (a holder writes what is
 *                         not there again, and must not for a silence)
 *   bytes.find(base, id, name)   the record a copy means, { key, id, rec } or
 *                         null: under its own key; or, named with no key,
 *                         under the old one key, or where that key's bytes
 *                         were moved to (below), by the same name
 *   bytes.places(base)    for a paper named with no key, which has no name to
 *                         go by: the keys to try, in order (the old one key,
 *                         where its bytes were moved to, then the papers kept,
 *                         newest first)
 *   bytes.sweep()         take away what no drawing names and nobody holds
 *                         (below). A promise of the keys it took.
 *
 * WHAT IS UNDER AN ID NEVER CHANGES: another file is another id. So two tabs
 * that opened one drawing hold one id, and neither can change what the other
 * reads.
 *
 * NOTHING IS TAKEN AWAY WHILE A DRAWING NAMES IT OR A PAGE HOLDS IT, and the
 * sweep is the only thing that takes bytes away. A key goes when no copy this
 * slot keeps (texts()) names its id AND no open page holds it. What goes then
 * goes at once.
 *
 * WHO HOLDS WHAT IS WRITTEN DOWN, NOT ASKED (Dec 25; the fix's own cold read).
 * The first build asked: a roll call, and nobody answering in 300 ms was read
 * as nobody being there. A tab asleep in the background answers nothing, nor
 * does a busy one, and its photo went from under it; with somebody answering,
 * what was let go was kept "a day", counted from when the file was ATTACHED,
 * so yesterday's photo went at once all the same. So each page writes what it
 * holds beside the slot (`<key>:holds:<page>`, { at, ids }: slot.hold), as it
 * takes a file up and at every save, and takes its note away as it goes
 * (pagehide, unless the browser is keeping the page for Back). A sweep reads
 * every note. No question is asked, so a page that cannot answer loses
 * nothing. A note seven days old is a page that died without saying so, and
 * is ignored and removed: a page asleep that long finds, when it wakes and
 * saves, that its bytes are gone, and writes them again from the file in hand
 * (the editor's own doing: editor_draft.js bytesStillThere). If the copies or
 * the notes cannot all be read, nothing goes.
 *
 * THE OLD ONE KEYS ('pad:photo', with no id) are a page of the code before
 * this's, or a copy's that names a file and no key. A page of that code may
 * still be open, holding in memory what it wrote there, and it writes no
 * note: it will name its file again, by name alone, at its next save, and it
 * never asks whether its bytes are still there. So an old one key is never
 * simply deleted. It is MOVED, by the first sweep that sees it and whoever
 * names it: copied to a key of its own, its place written down (`<key>:old`,
 * { base: [{ id, name, at }, ...] }, the newest first), and only then
 * deleted, and only if it is still the record that was copied (store.delIf:
 * another page may have written there meanwhile). AND EACH PLACE HAS A KEY OF
 * ITS OWN BESIDE THAT LIST (`<key>:old:<id>`, Dec 29): the list is read and
 * written whole, so two pages tidying in the same instant each wrote it
 * without the other's, and a file moved by one was nobody's, for the next
 * sweep. Read together, either is enough. A copy that names a file
 * with no key is looked for under the old one key first and then, by the
 * same name, where that key's bytes went (find). Each place is remembered a
 * month, and for as long after as a copy still names that kind with no key.
 * Why moved, and at once (Dec 25, the fix's second cold read; until then it
 * stayed for as long as a copy named it so): put the version before back (a
 * rollback), and that code draws whatever is under the old one key under any
 * drawing whose photo has that NAME. A drawing left waiting by that code can
 * name it for weeks, and a newer drawing's photo has the same name, as a
 * phone's do. Gone from there, that code asks for the photo again by name.
 * WHAT THIS CANNOT MEND: a copy written by the code before names its file by
 * name alone, so wherever its bytes are looked for, the same name is the same
 * file, as it always was for that code. Every copy THIS code writes names a
 * key.
 * A PAPER HAS NO NAME. A copy that says a paper and no key (the version
 * before, put back, writes one) is found its bytes among the papers kept, by
 * the lengths of what the copy left out (places; lib/wrappaper.js merge). So
 * while any copy names a paper so, the eight newest papers that nothing
 * names are not taken: they are all that are ever tried for it (`loose`).
 * This code's own copies never say a paper with no key: one written before
 * a first paper's bytes have landed says the key they are going to
 * (`wrap.to`, lib/wrapbytes.js say), which is tried first and alone.
 *
 *   slot.hold(ids)        write down what this page holds (a page's note)
 *   slot.held()           what every OTHER page's note names, or null if one
 *                         of them will not read; a note seven days old is
 *                         removed
 *   slot.unhold()         this page's note, taken away
 *   slot.amend(text)      this tab's own drawing, where it WAITS, said again
 *                         (a key that has just landed, named): never the slot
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
  // (`here`: one that was on this very canvas, park.)
  function waitingWords(at, here) { return 'Another drawing is waiting, ' + (here ? 'left' : 'from a different tab') + when(at) + '.'; }
  var NO_ROOM = 'There\u2019s no room here to keep both. Keep it for later instead.';

  /* IS ANYTHING OF ONE DRAWING IN ANOTHER'S COPY (the header: ONE DRAWING IN TWO
     TABS)? `a` is the copy, `b` the drawing, both as kept. Begun at two moments
     they are two drawings, whatever they share (the same word, typed first in
     each, begins its lines in the same places). Else one of its lines is
     enough, undone ones too; with none of its own, its photo's or its song's
     own key, the words waiting in Text's box, or those on its back, begun at one
     moment. `whole`: all there is of it, every line, each of those, the words
     typed for its post, those that say what it shows, and the ones on its back
     AS THEY STAND (Dec 27: the same lines in two tabs, a poem typed behind one
     of them, and the copy that had it was judged one too many). A copy that will not read holds nothing:
     the drawing waits, and nothing is lost. */
  function starts(d) {
    var P = global.SkriblPointPack, out = {};
    function take(list, packed) {
      (packed ? P.unpack(packed).points : list || []).forEach(function (q) { if (q && q.start) out[q.x + ',' + q.y + ',' + q.t] = true; });
    }
    (d.frames || []).forEach(function (f) { if (f) take(f.strokes, f.packed); });
    take(d.strokes, d.packed);
    take(d.redoStrokes, d.redoPacked);
    return out;
  }
  function begun(d) { return (d.takes && d.takes[0] && d.takes[0].at) || 0; }
  function carries(a, b, whole) {
    try {
      if (begun(a) && begun(b) && begun(a) !== begun(b)) return false;
      var theirs = starts(a), lines = Object.keys(starts(b)).map(function (k) { return !!theirs[k]; });
      var rest = ['photoMeta', 'photo', 'musicMeta'].filter(function (k) { return b[k] && b[k].id; })   // (`photo`: Flip's word for it)
        .map(function (k) { return !!a[k] && a[k].id === b[k].id; }).concat(b.text ? [a.text === b.text] : [],
          b.bloob ? [!!a.bloob && (whole ? JSON.stringify(a.bloob) === JSON.stringify(b.bloob) : a.bloob.at === b.bloob.at)] : []);
      if (!whole) return (lines.length ? lines : rest).some(Boolean);
      var all = lines.concat(rest, b.mediaInIdb ? [!!a.mediaInIdb] : [],   // (a flip from before its files had keys)
        b.post ? [JSON.stringify(a.post) === JSON.stringify(b.post)] : [], b.told ? [a.told === b.told] : []);
      return !!all.length && all.every(Boolean);
    } catch (_) { return false; }
  }
  // A drawing as it stands, in a few characters (done): its lines, their colours, its media, its words not written
  // yet or not posted yet, the ones on its back, and those that say what it shows.
  function sum(d) {
    var t = JSON.stringify([d.frames, d.packed, d.strokes, d.recolors, d.photoMeta || d.photo, d.musicMeta, d.text, d.post].concat(d.bloob ? [d.bloob] : [], d.told ? [d.told] : [])), h = 0;
    for (var i = 0; i < t.length; i++) h = (h * 31 + t.charCodeAt(i)) | 0;
    return t.length + '.' + h;
  }
  var page = null;   // this page's own slot, once it is watched

  function slot(key) {
    var me = Math.random().toString(36).slice(2) + Date.now().toString(36);
    var OWNER = key + ':owner';
    var WAIT = key + ':waiting:';
    var KEPT = key + ':kept';   // sessionStorage: "Open it" kept this tab's drawing in Drafts
    var HOLDS = key + ':holds:';   // what each open page holds, by its bytes' ids (bytes(), below)
    var DONE = key + ':done';      // drawings kept elsewhere as they stood, the last dozen (done, below)
    var its = null;       // the editor's own word for what its page shows (watch)
    var wrote = 0;        // when this page last wrote its drawing down, as it signed it
    var ran = 0;          // ...and the last of those written over unseen that it has seen to (ranOver)
    var from = null;      // the page whose drawing this one opened, while it shows it
    var opened = null;    // ...and that drawing as it was then, where that page is open too
    var adopted = null;   // the owner record of the drawing this tab opened
    var frozen = false;   // set by "Open it": this page is about to reload
    var alive = {};       // writers that answered the roll call
    var away = false;     // this page is being put away
    global.addEventListener('pagehide', function () { away = true; }, true);
    global.addEventListener('pageshow', function () { away = false; }, true);
    var chan = null;
    try {
      chan = new global.BroadcastChannel('skribl-tabs:' + key);
      chan.onmessage = function (e) {
        var m = e.data || {};
        others = true;
        if (m.who) chan.postMessage({ here: me });
        if (m.here) {
          alive[m.here] = true;
          if (its && m.here === from && !opened) opened = its();
        }
        if (m.gone) delete alive[m.gone];
      };
    } catch (_) { chan = null; }
    var others = !chan;   // another page of this editor has been heard from (or cannot be)

    /* WHAT THIS PAGE HOLDS, WRITTEN DOWN (the header: WHO HOLDS WHAT). Written
       when it changes, and again every ten minutes it is said, so that a page
       somebody is using never has an old note. Nothing held is no note. */
    var STALE = 7 * 24 * 60 * 60 * 1000, AGAIN = 10 * 60 * 1000;
    var heldText = null, heldAt = 0;
    function hold(ids) {
      var s = ls();
      if (!s) return false;
      var list = (ids || []).filter(Boolean).map(String).sort();
      var text = list.join(','), now = Date.now();
      // (...unless it is no longer there: the browser's storage emptied under the page.)
      if (text === heldText && now >= heldAt && now - heldAt < AGAIN && (!list.length || s.getItem(HOLDS + me) !== null)) return true;
      try {
        if (list.length) s.setItem(HOLDS + me, JSON.stringify({ at: now, ids: list })); else s.removeItem(HOLDS + me);
        heldText = text; heldAt = now;
        return true;
      } catch (_) { heldText = null; return false; }   // no room: said again at the next asking
    }
    function unhold() {
      heldText = null;
      try { ls().removeItem(HOLDS + me); } catch (_) {}
    }
    /* ALL OR NOTHING, as texts() is: a note that will not read may be a
       page's that holds something. One seven days old is a page that died
       without saying so (a note in the future is a clock set back, and
       counts as new). */
    function held() {
      var s = ls(), out = [], dead = [];
      if (!s) return null;
      try {
        for (var i = 0; i < s.length; i++) {
          var k = s.key(i);
          if (!k || k.indexOf(HOLDS) !== 0 || k === HOLDS + me) continue;
          var rec = JSON.parse(s.getItem(k));
          if (!rec || !Array.isArray(rec.ids)) return null;
          if (Date.now() - rec.at >= STALE) { dead.push(k); continue; }
          for (var j = 0; j < rec.ids.length; j++) out.push(String(rec.ids[j]));
        }
        dead.forEach(function (k) { s.removeItem(k); });
      } catch (_) { return null; }
      return out;
    }

    function owner() {
      try { return JSON.parse(ls().getItem(OWNER) || 'null'); } catch (_) { return null; }
    }
    // The copies whoever wrote the newest had seen, with that one: what the next signs with (the header, ONE CLOSED WHILE THE OTHER STAYS OPEN).
    function seen(o) {
      var had = (o && o.saw) || {}, out = {};
      Object.keys(had).sort(function (a, b) { return had[b] - had[a]; }).slice(0, 11).forEach(function (w) { out[w] = had[w]; });
      if (o && o.w) out[o.w] = o.at;
      return out;
    }
    // (Signed all the same where there is no room for the list: a slot under another's name is that one's to write over.)
    function sign(at, o) {
      try { ls().setItem(OWNER, JSON.stringify({ w: me, at: at, saw: seen(o) })); } catch (_) {
        try { ls().setItem(OWNER, JSON.stringify({ w: me, at: at })); } catch (e) {}
      }
    }
    // This page's last copy was written over by one that had not seen it, and so moved nothing aside.
    function ranOver() {
      var o = owner();
      return !!(wrote && o && o.w && o.w !== me && !(((o.saw || {})[me] || 0) >= wrote));
    }
    // A slot nobody signed (written before this, or empty) is anybody's.
    function mine(o) {
      return !o || !o.w || o.w === me || !!(adopted && o.w === adopted.w && o.at === adopted.at);
    }

    function write(text) {
      if (frozen) return;
      var s = ls();
      if (!s) throw new Error('no localStorage');
      // (Every line of what this page opened undone, and another drawn: leave, below.)
      if (opened && alive[from] && !carries(JSON.parse(text), opened)) leave();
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
      wrote = Date.now();
      sign(wrote, o);
      adopted = null;
      try {
        if (away && others) s.setItem(WAIT + me, JSON.stringify({ w: me, at: wrote, data: text, let: 1 }));
        else s.removeItem(WAIT + me);
      } catch (_) { try { s.removeItem(WAIT + me); } catch (e) {} }      // (no room for two: it is in the slot)
    }

    /* ONE DRAWING IN TWO TABS (the header). */
    function watch(now) {
      its = now;
      page = { done: done, heard: function () { return others; }, park: park };
      // Another tab has emptied the slot (New, Clear, a post): asked now, not only as this page goes. (With a line here
      // not saved yet, that save is on its way, and takes the copy back.) And so is a copy written over unseen.
      global.addEventListener('storage', function (e) { if ((e.key === key && e.newValue === null) || (e.key === OWNER && ran !== wrote && ranOver())) aside(); });
      global.addEventListener('pagehide', function (e) { if (chan && !e.persisted) chan.postMessage({ gone: me }); });
    }
    function parsed(k) { try { return JSON.parse(ls().getItem(k)); } catch (_) { return null; } }
    // A copy set aside (not moved by a save): `who`'s, and whose drawing is whole in it.
    function put(who, at, data) {
      var s = ls(), rec = JSON.stringify({ w: who, at: at, data: data, let: 1 }), P = global.SkriblPosted;
      try { s.setItem(WAIT + who, rec); } catch (full) {
        // Room is made as a save makes it (lib/posted.js), or there is none.
        if (!P || !P.reclaim || !P.reclaim(rec.length)) throw full;
        s.setItem(WAIT + who, rec);
      }
    }
    function elsewhere(d) { return (parsed(DONE) || []).indexOf(sum(d)) >= 0; }
    // What waits beside the slot, this page's own left out: the newest first.
    function beside() {
      var s = ls(), out = [];
      for (var i = 0; s && i < s.length; i++) {
        var k = s.key(i), rec = k && k.indexOf(WAIT) === 0 && parsed(k);
        if (rec && rec.data && rec.w !== me) out.push({ key: k, w: rec.w, at: rec.at || 0, data: rec.data, let: rec.let });
      }
      return out.sort(function (a, b) { return b.at - a.at; });
    }
    // Is all of drawing `d` in one of these?
    function among(list, d) {
      return list.some(function (w) { try { return carries(JSON.parse(w.data), d, true); } catch (_) { return false; } });
    }
    function open(w) { return !!alive[w.w]; }
    function shut(w) { return !alive[w.w]; }
    function aside() {
      // (Nor as "Open it" reloads this page: what was here is in Drafts, or waits in the other's place.)
      if (!its || frozen || !ls()) return;
      try {
        var d = its(), there = parsed(key), had = parsed(WAIT + me), S = global.SkriblSavedDrafts, over = ranOver();
        if (over) ran = wrote;      // (once is enough: the other's next save says the same)
        // (One set aside for it already goes only when all of it is there: a file opened over it may be an early version of it. Nor is a line enough
        // where whoever wrote the newest had not seen this page's last: ranOver.)
        if (!d || (there && carries(there, d, !!had || over)) || elsewhere(d) || (S && S.unchanged && S.unchanged())
            // ...or it waits already, left by a tab that had opened it and has gone. (An open tab's copy is that tab's to take away.)
            || among(beside().filter(shut), d)) {
          if (had) ls().removeItem(WAIT + me);   // one copy too many
        } else if (!had || had.let) put(me, wrote || Date.now(), JSON.stringify(d));
      } catch (e) { console.error('[skribl] the drawing here could not be kept beside another tab\u2019s:', e); }
    }
    /* The drawing this page opened goes from here, and the page it came from
       may still show it: it waits for that one as this one opened it. Not
       where that page has written it down itself since: in the slot, or
       waiting under its own name with whatever it drew on. */
    function leave() {
      try {
        if (opened && alive[from] && !elsewhere(opened) && !parsed(WAIT + from) && (mine(owner()) || !carries(parsed(key) || {}, opened))) {
          put(from, Date.now(), JSON.stringify(opened));
        }
      } catch (e) { console.error('[skribl] a drawing let go could not be kept for the tab it came from:', e); }
      from = opened = null;
    }
    // The drawing here is owed to its maker's Studio, which has not got it (lib/savedrafts.js park): it waits, as it stands.
    function park() {
      try {
        var d = !frozen && ls() ? its() : null, who = 'owed-' + Date.now().toString(36);
        if (d) { put(who, Date.now(), JSON.stringify(d)); return WAIT + who; }
      } catch (e) { console.error('[skribl] a drawing your Studio is owed could not be kept here:', e); }
      return '';
    }
    /* As it stands; and, drawn on here since, as this page opened it, which is
       how the page it came from still shows it. */
    function done() {
      var d = !frozen && ls() ? its() : null;
      if (!d) return;
      try {
        said(opened && carries(d, opened) ? [sum(d), sum(opened)] : [sum(d)]);
      } catch (_) {}
    }
    function said(l) { ls().setItem(DONE, JSON.stringify(l.concat(parsed(DONE) || []).slice(0, 12))); }

    function remove() {
      var s = ls();
      if (!s || frozen) return;
      leave();
      try {
        if (mine(owner())) { s.removeItem(key); s.removeItem(OWNER); }
        s.removeItem(WAIT + me);
        wrote = 0;      // (its last copy went by its own hand)
      } catch (_) {}
    }

    /* THIS TAB'S OWN DRAWING, WHERE IT WAITS, SAID AGAIN (Dec 25; the fix's second
       cold read). A tab whose drawing another tab has moved aside may learn
       something its waiting copy does not say yet: the key its paper's bytes
       have just landed under. It must not write the slot for that (its older
       drawing would become the newest); but the copy that waits is its own.
       Only if one waits: a copy another tab has opened or filed since is not
       made again. True if it was said. */
    function amend(text) {
      var s = ls();
      if (!s || frozen) return false;
      try {
        var cur = s.getItem(WAIT + me);
        if (!cur) return false;
        var rec = JSON.parse(cur);
        s.setItem(WAIT + me, JSON.stringify({ w: me, at: (rec && rec.at) || Date.now(), data: text }));
        return true;
      } catch (_) { return false; }
    }

    function adopt() { adopted = owner(); from = adopted && adopted.w; }
    // Would a write now move another tab's drawing aside? A tab closing with
    // nothing new must not: it would make its old drawing the newest.
    function wouldMove() {
      var s = ls();
      try { return !!(s && s.getItem(key) && !mine(owner())); } catch (_) { return false; }
    }

    function waiting() {
      var all = beside(), out = all.filter(shut);
      /* One set aside whose drawing is whole in the slot after all (New was
         undone), or in another that waits (two tabs showed it), is a copy too
         many; whole in an open tab's, it is that tab's and not asked about.
         The oldest first, so that of two alike the newest stays. */
      out.slice().reverse().forEach(function (w) {
        var d, rest = out.filter(function (o) { return o !== w; });
        try { d = w.let && JSON.parse(w.data); } catch (_) {}
        if (!d) return;
        if (carries(parsed(key) || {}, d, true) || among(rest, d)) ls().removeItem(w.key);
        else if (!among(all.filter(open), d)) return;
        out = rest;
      });
      return out;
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
        words.textContent = waitingWords(entry.at, /^owed-/.test(entry.w));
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
            s.setItem(OWNER, JSON.stringify({ w: 'opened-' + Date.now().toString(36), at: Date.now(), saw: seen(o) }));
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
            try { ls().removeItem(entry.key); said([sum(JSON.parse(entry.data))]); } catch (_) {}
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
             write: write, amend: amend, remove: remove, adopt: adopt, offer: offer, waiting: waiting, hide: hide, wouldMove: wouldMove,
             watch: watch, aside: aside, leave: leave,
             texts: texts, hold: hold, held: held, unhold: unhold, frozen: function () { return frozen; } };
  }

  /* EACH DRAWING'S OWN BYTES (the header says why and the rule). `opts`:
       name     the slot's own key: the old keys' places are written beside it
       store    lib/draftstore.js (get, put, del, keys, has, delIf)
       bases    the kinds this editor keeps (['pad:photo', 'pad:music', ...])
       texts    () -> every copy that may name an id, or null (slot.texts)
       live     () -> the ids this page holds now, written yet or not
       legacy   (base, texts) -> true while a copy still names a file of
                this kind and no id: where the old one key's bytes went is
                remembered for it
       loose    the kinds whose bytes a copy with no key is found among by
                the bytes themselves (a paper has no name): while a copy
                names one so, none of that kind is taken
       hold, held, unhold   the slot's own (slot.hold, slot.held, slot.unhold) */
  var DAY = 24 * 60 * 60 * 1000, OLD_KEPT = 30 * DAY;
  function bytes(opts) {
    var store = opts.store, bases = opts.bases || [];
    var OLD = opts.name + ':old';   // where each old one key's bytes went: { base: [{ id, name, at }, ...] }, the newest first
    var loose = opts.loose || [];
    var fresh = {};     // ids made in this turn, before the page has put them where live() finds them
    var parking = {};   // ids being written for what an old one key held
    var left = false;   // the page has gone (pagehide): it holds nothing, whatever is asked after
    function holding() {
      var ids = {};
      (opts.live ? opts.live() : []).forEach(function (id) { if (id) ids[id] = true; });
      Object.keys(fresh).forEach(function (id) { ids[id] = true; });
      Object.keys(parking).forEach(function (id) { ids[id] = true; });
      return Object.keys(ids);
    }
    function note() {
      if (left || !opts.hold) return;
      try { opts.hold(holding()); } catch (_) {}
    }
    /* An id is this page's from the moment it is made: written down here,
       before its bytes are, so that no sweep sees a key nobody holds yet
       (unless there was no room to write the note: what a sweep then takes,
       its holder writes again when it next asks). The page puts it where
       live() finds it in the same turn. */
    function mint() {
      var id = Date.now().toString(36) + '.' + Math.random().toString(36).slice(2, 10);
      fresh[id] = true;
      note();
      Promise.resolve().then(function () { delete fresh[id]; });
      return id;
    }
    function keyOf(base, id) { return id ? base + ':' + id : base; }
    // An id begins with when it was made.
    function made(id) {
      var at = parseInt(String(id).split('.')[0], 36);
      return isFinite(at) ? at : 0;
    }
    function has(base, id) {
      if (!store || !id) return Promise.resolve(true);
      var k = keyOf(base, id);
      if (store.has) return store.has(k);
      // (A store with no way to ask for one key: its list, unless it has just failed to give one.)
      return store.keys().then(function (ks) {
        if (store.degraded && store.degraded()) throw new Error('the store could not be asked');
        return ks.indexOf(k) >= 0;
      });
    }
    function del(k) { return store.del(k).then(function () { return k; }, function () { return null; }); }

    function oldRead() {
      try {
        var o = JSON.parse(ls().getItem(OLD) || '{}'), out = {};
        if (!o || typeof o !== 'object') return null;
        Object.keys(o).forEach(function (base) {
          var list = (Array.isArray(o[base]) ? o[base] : [o[base]]).filter(function (e) { return e && e.id; });
          if (list.length) out[base] = list;
        });
        // ...and each place's own (the header).
        for (var i = 0, L = ls(), k, e; i < L.length; i++) {
          k = L.key(i);
          if (!k || k.indexOf(OLD + ':') !== 0) continue;
          e = JSON.parse(L.getItem(k));
          if (!e || !e.id || !e.base || (out[e.base] || []).some(function (x) { return x.id === e.id; })) continue;
          (out[e.base] = (out[e.base] || []).concat([e])).sort(function (x, y) { return y.at - x.at; });
        }
        return out;
      } catch (_) { return null; }
    }
    function oldWrite(o) {
      try {
        if (Object.keys(o).length) ls().setItem(OLD, JSON.stringify(o)); else ls().removeItem(OLD);
        return true;
      } catch (_) { return false; }
    }
    function wants(base, texts) {
      try { return !!(opts.legacy && opts.legacy(base, texts)); } catch (_) { return true; }   // a copy that will not read may
    }
    /* Is what is under a key now the record that was read? Asked of the
       record as stored, inside the delete's own transaction (store.delIf). */
    function sameRecord(cur, rec) {
      if (!cur) return false;
      if (typeof rec.json === 'string') return cur.json === rec.json;
      if (cur.name !== rec.name) return false;
      return (cur.savedAt || 0) === (rec.savedAt || 0);
    }
    /* AN OLD ONE KEY, MOVED (the header: THE OLD ONE KEYS). Copied first, its
       place written down second, deleted last and only if unchanged: stopped
       anywhere on the way, the bytes are still somewhere a copy can find
       them. A promise of the old key when it went, else null. */
    function park(base, wanted) {
      return store.get(base).then(function (rec) {
        if (!rec) return null;
        var id = mint();
        parking[id] = true;
        var done = function () { delete parking[id]; note(); };
        return store.put(keyOf(base, id), rec).then(function () {
          var o = oldRead();
          if (!o) throw new Error('the old keys\' places cannot be read');
          var place = { id: id, name: rec.name || null, at: Date.now() };
          o[base] = [place].concat(o[base] || []);
          try { ls().setItem(OLD + ':' + id, JSON.stringify({ base: base, id: id, name: place.name, at: place.at })); } catch (_) { /* the list has it */ }
          if (!oldWrite(o)) throw new Error('no room to write its place down');
          return store.delIf(base, function (cur) { return sameRecord(cur, rec); });
        }).then(function (went) { done(); return went ? base : null; }, function (e) {
          done();
          /* NO ROOM FOR THE COPY, AND NOTHING THIS BROWSER KEEPS NAMES THE OLD ONE: it goes, unmoved (the cold read of
             Dec 27, its fifth). It stood for good: each new photo that did not fit beside it was refused, and what
             was in the way was nobody's. Asked again here, not as the sweep began; one that will not read may. */
          if (/Quota/i.test(String(e && e.name)) && !wanted()) return store.delIf(base, function (cur) { return sameRecord(cur, rec); }).then(function (went) { return went ? base : null; });
          throw e;
        });
      });
    }
    /* The record a copy means (the header). Named with no key: the old one
       key first, as it always was; then, by the same name, where that key's
       bytes were moved to, the newest so moved that is still there. What is
       under the old one key by another name is still handed back, so the
       caller can say whose it found. */
    function find(base, id, name) {
      if (!store) return Promise.resolve(null);
      if (id) return store.get(keyOf(base, id)).then(function (rec) { return rec ? { key: keyOf(base, id), id: id, rec: rec } : null; });
      return store.get(base).then(function (rec) {
        var there = rec ? { key: base, id: null, rec: rec } : null;
        if (rec && (name == null || rec.name === name)) return there;
        var o = oldRead();
        var went = ((o && o[base]) || []).filter(function (e) { return name == null || e.name === name; });
        return went.reduce(function (found, e) {
          return found.then(function (hit) {
            return hit || store.get(keyOf(base, e.id)).then(function (moved) { return moved ? { key: keyOf(base, e.id), id: e.id, rec: moved } : null; });
          });
        }, Promise.resolve(null)).then(function (hit) { return hit || there; });
      });
    }
    function places(base) {
      if (!store) return Promise.resolve([]);
      return store.keys().then(function (ks) {
        var o = oldRead() || {}, went = (o[base] || []).map(function (e) { return e.id; }), out = [];
        var ids = ks.filter(function (k) { return typeof k === 'string' && k.indexOf(base + ':') === 0; })
                    .map(function (k) { return k.slice(base.length + 1); })
                    .sort(function (x, y) { return made(y) - made(x); });
        if (ks.indexOf(base) >= 0) out.push({ key: base, id: null });
        went.forEach(function (id) { if (ids.indexOf(id) >= 0 && out.length < 8) out.push({ key: keyOf(base, id), id: id }); });
        ids.forEach(function (id) { if (went.indexOf(id) < 0 && out.length < 8) out.push({ key: keyOf(base, id), id: id }); });
        return out;
      });
    }
    function sweep() {
      if (!store) return Promise.resolve([]);
      return store.keys().then(function (ks) {
        // Read AFTER the keys: a copy or a note written meanwhile is seen.
        var texts = opts.texts(), others = opts.held ? opts.held() : [], old = oldRead();
        if (!texts || !others || !old) return [];
        note();
        var mine = holding(), now = Date.now(), dropped = false;
        // Asked once a kind, and only when it matters: it reads every copy through.
        var asked = {}, wanted = function (base) { if (!(base in asked)) asked[base] = wants(base, texts); return asked[base]; };
        Object.keys(old).forEach(function (base) {
          var keep = old[base].filter(function (e) {
            if (now - e.at < OLD_KEPT || wanted(base)) return true;
            try { ls().removeItem(OLD + ':' + e.id); } catch (_) {}
            return false;
          });
          if (keep.length !== old[base].length) dropped = true;
          if (keep.length) old[base] = keep; else delete old[base];
        });
        if (dropped) oldWrite(old);
        var named = function (id) {
          if (mine.indexOf(id) >= 0 || others.indexOf(id) >= 0) return true;
          for (var b in old) { if (old[b].some(function (e) { return e.id === id; })) return true; }
          return texts.some(function (t) { return t.indexOf(id) >= 0; });
        };
        var gone = [], olds = [], spared = {};
        ks.forEach(function (k) {
          if (typeof k !== 'string') return;
          bases.forEach(function (base) {
            // MOVED, WHOEVER NAMES IT (the header: THE OLD ONE KEYS), and only by a store that can then delete it
            // safely: without that every sweep would copy it again.
            if (k === base) { if (store.delIf) olds.push(base); return; }
            if (k.indexOf(base + ':') !== 0) return;
            var id = k.slice(base.length + 1);
            // ...and while a copy names a paper with no key, its bytes are among the papers kept (`loose`): the
            // eight newest that nothing names stay, which are all that are ever tried for it (places); the older go.
            if (!id || named(id)) return;
            if (loose.indexOf(base) >= 0 && wanted(base)) (spared[base] = spared[base] || []).push(id); else gone.push(k);
          });
        });
        Object.keys(spared).forEach(function (base) {
          spared[base].sort(function (x, y) { return made(y) - made(x); }).slice(8).forEach(function (id) { gone.push(keyOf(base, id)); });
        });
        return Promise.all([Promise.all(gone.map(del)),
                            Promise.all(olds.map(function (base) {
                              return park(base, function () { var t = opts.texts(); return !t || wants(base, t); }).catch(function () { return null; }); }))])
          .then(function (r) { return r[0].concat(r[1]).filter(Boolean); });
      }).catch(function () { return []; });
    }
    if (global.addEventListener) {
      // The page is going, and is not being kept for Back: it holds nothing now.
      global.addEventListener('pagehide', function (e) {
        if (e && e.persisted) return;
        left = true;
        if (opts.unhold) { try { opts.unhold(); } catch (_) {} }
      });
      // ...and a page that is shown again, or seen again, has not gone after all (kept for Back; or an engine that
      // says pagehide of a page it only put away): it says what it holds again.
      var back = function () { if (left) { left = false; note(); } };
      global.addEventListener('pageshow', back);
      if (doc && doc.addEventListener) doc.addEventListener('visibilitychange', function () { if (doc.visibilityState === 'visible') back(); });
    }
    return { mint: mint, key: keyOf, note: note, has: has, find: find, places: places, sweep: sweep };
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

  /* WHAT THE STORE STILL OWES IS ASKED FOR AGAIN, AND WHEN (Dec 25 for the Pad's drawing; both editors' since Dec 29). A drawing's photo, its song and
     its paper are asked for as it opens, and one answer late or refused (a phone's store can take its time) stood for the whole visit over bytes that
     were kept. So while something is owed it is asked for again: three times by itself, after a save (half a minute apart), when the page is looked at
     again, and as somebody goes to see about it (a drawer, a sheet; lib/opensurfaces.js).
     NOT in a tab whose drawing another tab has gone on with, nothing new here (`moved`): a file come back is a save, and only looking at the older tab
     made its drawing the newest again and set the other aside. NOR by itself with the pen down (`down`): a photo opened then holds the line up.
     WHAT is owed, and what the store has already answered, is each editor's own: `ask(sure)`; `sure` where somebody is looking, so it is asked whatever it
     said before. `may`: whether there is anything here to ask for at all. What it returns is open: how many times by itself (n), when last (at), what waits (t). */
  function again(o) {
    var me = { n: 0, at: -1e12, t: 0, now: now, later: later, afresh: function () { clearTimeout(me.t); me.t = me.n = 0; } };
    function now(sure, timed) {
      if (!o.may() || (!sure && !timed && performance.now() - me.at < 30000) || o.moved()) return;
      if (timed && o.down()) { wait(400); return; }
      me.at = performance.now();
      o.ask(!!sure);
    }
    function wait(ms) { me.t = setTimeout(function () { me.t = 0; now(false, true); }, ms); }
    function later() { if (me.n < 3 && !me.t) wait([2000, 8000, 30000][me.n++]); }
    document.addEventListener('visibilitychange', function () { if (document.visibilityState !== 'hidden') now(true); });
    document.addEventListener('skribl:opened', function () { now(true); });
    return me;
  }

  /* `line()`: the question's line itself ({ bar, words, open, later, x }), for a
     keeper with a store of its own; `words(at)` and `noRoom`, what it says. */
  global.SkriblOtherTab = { slot: slot, done: function () { if (page) page.done(); }, heard: function () { return !!page && page.heard(); },
                            park: function () { return page ? page.park() : ''; },
                            unpark: function (k) { try { ls().removeItem(k); } catch (_) {} },
                            line: line, words: waitingWords, noRoom: NO_ROOM,
                            keepLater: keepLater, keepShown: keepShown, wordsAway: wordsAway, bytes: bytes, again: again };
})(window);
