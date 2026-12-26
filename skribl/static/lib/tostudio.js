/* WHAT THE STUDIO IS OWED, KEPT WHOLE UNTIL IT HAS IT (Dec 26; both editors).
 *
 * With no signal Done says "Kept on this device. Your Studio gets it when
 * you're back online." What went then was whatever was on the canvas: New in
 * between, or a file opened, and the drawing that had been promised was
 * nowhere, and its promise with it.
 *
 * So the moment that is said, the whole of it is kept here as it would have
 * been sent (its lines, its photo, its song and its paper, its name, its
 * picture), in this browser's store, one record a piece, and it goes by itself
 * when the signal is back or the next time either editor opens, whatever the
 * canvas holds by then. lib/savedrafts.js asks (keepSelf's own refusals, and
 * flush); this comes once the page is up, for somebody with a Studio alone
 * (_skribl_vendor.html), and a piece it could not keep waits beside the slot
 * instead (savedrafts.js park, lib/othertab.js).
 *
 *   SkriblToStudio.keep(k, who, r) -> Promise<bool>   r: { kind, title,
 *                         payload, thumbnail, id, base, held }: `id` is the
 *                         piece it is in the Studio, from the copy `base`;
 *                         `held`, the piece it may be (the last one kept
 *                         here), looked at before it is written over
 *   SkriblToStudio.gone(k)     the Studio has it: nothing more to send
 *   SkriblToStudio.as(k)       { id, base } of a piece sent from here while
 *                         another page still showed it, or null: that page
 *                         writes on into it, and never makes a second
 *   SkriblToStudio.flush(io)   everything owed goes: the canvas's own first,
 *                         further along than what was kept of it, then what is
 *                         on no canvas now, one after another; and one page at
 *                         a time (two open as the signal comes back would each
 *                         send the same piece). io is savedrafts.js's own: who,
 *                         owed(), again() keeps the canvas's, key() its name,
 *                         save, load, same (does it begin as that one does) and
 *                         say(words): said once, where pieces wait for room
 *
 * FOR ONE PERSON ONLY (`who`, a few letters the server says). A browser can be
 * a family's: a drawing kept with no signal, and somebody else signed in by the
 * time it is back, is not sent to theirs. It waits for its own.
 *
 * A LINE FOR EACH IS KEPT IN localStorage (NOTE), written once its record has
 * landed and never before: "it is kept" is asked as the canvas is given away,
 * where nothing can be waited for. A record with no line is nobody's: the line
 * goes first. One sent leaves its line a week, saying what it was sent as.
 */
(function (global) {
  'use strict';
  var NOTE = 'skribl.drafts.tostudio', KEY = 'tostudio:', WEEK = 7 * 864e5;
  function lines() {
    try { return JSON.parse(global.localStorage.getItem(NOTE)) || []; } catch (e) { return []; }
  }
  function write(l) {
    if (l.length) global.localStorage.setItem(NOTE, JSON.stringify(l)); else global.localStorage.removeItem(NOTE);
  }
  function but(k) { return lines().filter(function (n) { return n.k !== k && !(n.id && Date.now() - n.at > WEEK); }); }
  function store() { return global.SkriblDraftStore; }
  function keep(k, who, r) {
    if (!store()) return Promise.resolve(false);
    return store().put(KEY + k, r).then(function () {
      write(but(k).concat({ k: k, who: who, at: Date.now() }));
      return true;
    }).catch(function (e) {
      console.error('[skribl] a drawing could not be kept for the Studio:', e);
      return lines().some(function (n) { return n.k === k && !n.id; });   // (the last one kept of it is there still)
    });
  }
  function gone(k, as) {
    var was = lines().some(function (n) { return n.k === k; });
    if (!was && !as) return;
    try { write(but(k).concat(as ? { k: k, at: Date.now(), id: as.id, base: as.updatedAt } : [])); } catch (e) { return; }   // still said to be owed: sent again, never lost
    store().del(KEY + k).catch(function () { /* nobody's now */ });
  }
  function as(k) {
    var n = lines().filter(function (x) { return x.k === k && x.id; })[0];
    return n ? { id: n.id, base: n.base } : null;
  }
  // (Half a minute at most for one's turn: a page put to sleep in the middle of its own would hold it for ever.)
  function turn(run) {
    var L = global.navigator && global.navigator.locks, A = global.AbortSignal;
    if (!L || !L.request) return run();
    return L.request('skribl-tostudio', A && A.timeout ? { signal: A.timeout(30000) } : {}, run);
  }
  /* One piece, as Done would have sent it (savedrafts.js keepWrite): over its
     own copy, from the copy it was made from; changed on another device since,
     both are kept; deleted there since, it is a new piece. */
  function put(r, io) {
    function fresh(copy) {
      return io.save(null, { kind: r.kind, title: r.title + (copy ? ' (copy)' : ''), payload: r.payload, thumbnail: r.thumbnail });
    }
    function over(id, base) {
      var body = { kind: r.kind, title: r.title, payload: r.payload, thumbnail: r.thumbnail };
      if (base) body.baseUpdatedAt = base;
      return io.save(id, body).catch(function (e) {
        if (e.conflict || /not found/i.test(e.message)) return fresh(e.conflict);
        throw e;
      });
    }
    if (r.id) return over(r.id, r.base);
    if (!r.held) return fresh();
    return io.load(r.held.id).then(function (d) {
      return io.same(d.payload, r.payload) ? over(r.held.id, r.held.base || d.updatedAt) : fresh();
    }, function (e) {
      if (/not found/i.test(e.message)) return fresh();
      throw e;
    });
  }
  /* One went from where it was kept. A slot may hold it still (Flip sends the
     Pad's too): that editor takes it up again, as the piece it only ever kept
     itself (savedrafts.js takeUp). */
  function sent(kind, sum) {
    var k = 'skribl.drafts.held.' + kind, S = global.localStorage;
    try {
      if (S.getItem(k)) return;
      S.setItem(k, sum.id);
      S.setItem(k + '.self', sum.id);
      if (sum.updatedAt) S.setItem(k + '.base', sum.updatedAt);
    } catch (e) { /* no word of it: kept again it is a second piece, never lost */ }
  }
  function flush(io) {
    return turn(function () {
      return Promise.resolve(io.owed() ? io.again() : 0).then(function () {
        var skip = '';
        try { if (io.owed()) skip = io.key(); } catch (e) {}
        return send(skip, io);
      });
    });
  }
  function send(skip, io) {
    var full = '';
    return lines().filter(function (n) { return n.who === io.who && !n.id && n.k !== skip; }).reduce(function (before, n) {
      return before.then(function () { return store().get(KEY + n.k); }).then(function (r) {
        // (The store has ANSWERED that it has none: nothing left to send.)
        if (!r) { gone(n.k); return; }
        return put(r, io).then(function (sum) {
          gone(n.k, sum);
          sent(r.kind, sum);
        });
      }).catch(function (e) {
        // It waits for the next time, as it is.
        if (/full/i.test(e.message)) full = e.message;
      });
    }, Promise.resolve()).then(function () { if (full) io.say('A drawing is waiting on this device. ' + full); });
  }

  global.SkriblToStudio = { keep: keep, gone: gone, as: as, flush: flush };
})(window);
