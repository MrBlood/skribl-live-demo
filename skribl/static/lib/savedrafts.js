/* Saved drafts — ⋯ "Save draft" and "Open a draft…" on both editors (v316), and the Library's Drafts tab (v317).
 *
 * WHAT IT IS FOR, in the owner's words: "a way to save skribl drafts (not on
 * my machine as a file), so I could just click the pen to add a skribl to the
 * post, load the saved skribl, then add it to post." A draft is the editor's
 * own draft object (the one a .skribl backup file holds), so opening one is
 * the path opening a backup already takes, on the editor that made it.
 *
 * TWO PLACES, ONE LIST. Signed in (a host that supplies current_user_id), a
 * draft goes to the author's account through /api/drafts and follows them to
 * any device. Signed out (the standalone demo has no accounts) it stays in THIS
 * browser, in IndexedDB beside the autosave's media store. The sheet says
 * which, so nobody believes a browser-only draft is on their phone too.
 *
 * WHAT IT OWNS: the list sheet, save (create, or overwrite the draft that is
 * open), open (on this editor, or hand-off to the other one with ?draft=<id>),
 * delete (two taps). WHAT IT DOES NOT: serialising and loading a drawing,
 * which each editor passes in, because the Pad's and Flip's documents differ.
 *
 * The editors and the Library load it; the Library lists, ends its rows
 * (rowEnd: Save a .skribl file, Delete) and never calls init(), so open()
 * does nothing there. The player never saves anything
 * (verify_player_isolation).
 */
(function (global) {
  'use strict';

  // A DRAWING KEPT WITH NO NAME, AS THE SHEET SHOWS IT (brand.py page_words,
  // shown_title): the engine keeps "Untitled Skribl" as its title, and the
  // sheet says the page's words for one ("Untitled drawing" where a host
  // names the app). What is saved keeps the engine's.
  function shownTitle(t) {
    return !t || t === 'Untitled Skribl' ? (global.SKRIBL_WORDS || {}).untitled || 'Untitled Skribl' : t;
  }

  var doc = global.document;
  var cfg = global.SKRIBL_DRAFTS || {};
  var LIMIT = cfg.limit || 25;
  var THUMB_W = 240;

  function jsonHeaders() {
    var h = { 'Content-Type': 'application/json' };
    if (global.SKRIBL_CSRF_TOKEN) h['X-Skribl-CSRF'] = global.SKRIBL_CSRF_TOKEN;
    return h;
  }
  /* NO SIGNAL IS SAID IN THE APP'S OWN WORDS (Dec 23, the grid's square "a piece
     in the Studio x the signal gone"). A request that never reached the
     server is refused by the browser with words of its own, and they were
     shown as they came: Save with no signal said "Failed to fetch" (an
     iPhone's are "Load failed"), which names nothing a person did and nothing
     they can do. The sentence is the site's own for a post, a comment or a
     face that did not arrive. The drawing is on the canvas still, and kept
     on the device as it always is. */
  var NO_SIGNAL = 'That didn\u2019t reach us. Check your connection and try again.';
  function reach(url, init) {
    return fetch(url, init).catch(function () { throw new Error(NO_SIGNAL); });
  }
  function failWith(r) {
    return r.json().catch(function () { return {}; }).then(function (d) {
      var e = new Error(d.error || ('The drafts service answered ' + r.status + '.'));
      e.conflict = !!d.conflict;   // a 409 from a save made over an older copy (below)
      throw e;
    });
  }

  /* ---- where drafts live ---------------------------------------------- */
  var server = {
    where: 'account',
    list: function () {
      return reach(cfg.api, { credentials: 'same-origin' })
        .then(function (r) { return r.ok ? r.json() : failWith(r); })
        .then(function (d) { return d.items || []; });
    },
    load: function (id) {
      return reach(cfg.api + '/' + encodeURIComponent(id), { credentials: 'same-origin' })
        .then(function (r) { return r.ok ? r.json() : failWith(r); });
    },
    save: function (id, body) {
      return reach(id ? cfg.api + '/' + encodeURIComponent(id) : cfg.api, {
        method: id ? 'PUT' : 'POST', credentials: 'same-origin',
        headers: jsonHeaders(), body: JSON.stringify(body)
      }).then(function (r) { return r.ok ? r.json() : failWith(r); });
    },
    remove: function (id) {
      return reach(cfg.api + '/' + encodeURIComponent(id), {
        method: 'DELETE', credentials: 'same-origin', headers: jsonHeaders()
      }).then(function (r) { if (!r.ok && r.status !== 404) return failWith(r); });
    }
  };

  /* This browser: an index record of summaries, and one record per draft. */
  var IDX = 'saved:index';
  function store() {
    if (!global.SkriblDraftStore) throw new Error('This browser cannot keep drafts.');
    return global.SkriblDraftStore;
  }
  /* A READ THAT FAILED IS NOT AN EMPTY LIST (v317). This swallowed the error
     and answered [] -- so a storage hiccup showed "no drafts", and a save that
     followed wrote an index holding only the new draft over the real one,
     which is how the owner's drafts "were there, then they disappeared". The
     error now travels: the sheet says so, and save and delete refuse to write
     an index they could not read. */
  function readIndex() {
    return store().get(IDX).then(function (v) { return (v && v.items) || []; });
  }
  /* THE WAY BACK for drafts an index already lost. Each draft's record
     ('saved:<id>') outlived the index that listed it, so the list gathers any
     record the index does not name and writes it back in. And the other way:
     a row whose record is gone (a delete that stopped half-way) is dropped,
     not shown as a draft that answers "not found". */
  function byNewest(a, b) { return String(b.updatedAt || '').localeCompare(String(a.updatedAt || '')); }
  function recover(items) {
    if (!store().keys) return Promise.resolve(items);
    return store().keys().then(function (ks) {
      var have = {}, known = {};
      ks.forEach(function (k) { have[k] = true; });
      var kept = items.filter(function (i) { return have['saved:' + i.id]; });
      var pruned = kept.length !== items.length;
      items = kept;
      items.forEach(function (i) { known['saved:' + i.id] = true; });
      var lost = ks.filter(function (k) {
        return typeof k === 'string' && k.indexOf('saved:') === 0 && k !== IDX && !known[k];
      });
      if (!lost.length) {
        if (!pruned) return items;
        return store().put(IDX, { items: items }).then(function () { return items; },
                                                      function () { return items; });
      }
      return Promise.all(lost.map(function (k) {
        return store().get(k).catch(function () { return null; });
      })).then(function (recs) {
        var back = recs.filter(function (r) { return r && r.id && r.payload; }).map(function (r) {
          return { id: r.id, kind: r.kind === 'flip' ? 'flip' : 'pad', title: r.title || 'Untitled Skribl',
                   thumbnail: r.thumbnail || null, createdAt: r.savedAt || null, updatedAt: r.savedAt || null };
        });
        if (!back.length && !pruned) return items;
        var all = items.concat(back).sort(byNewest);
        return store().put(IDX, { items: all }).then(function () { return all; },
                                                     function () { return all; });
      });
    }, function () { return items; });
  }
  var local = {
    where: 'browser',
    list: function () { return readIndex().then(recover); },
    load: function (id) {
      return store().get('saved:' + id).then(function (rec) {
        if (!rec) throw new Error('Draft not found.');
        // The moment it was written, under the name the account's drafts give it: what a save made
        // from this copy says it was made from (below).
        return rec.updatedAt ? rec : Object.assign({ updatedAt: rec.savedAt || null }, rec);
      });
    },
    save: function (id, body) {
      return readIndex().then(function (items) {
        var now = new Date().toISOString();
        var existing = id ? items.filter(function (i) { return i.id === id; })[0] : null;
        /* A SAVE MADE OVER AN OLDER COPY IS REFUSED HERE TOO (the developer audit
           of Dec 24, its eleventh: one draft open in two tabs, saved from each,
           and the second wrote over the first without a word). The account's
           drafts have always refused it (skribl/drafts.py, 409); this
           browser's own took no notice of the copy a save was made from. Now
           it asks: the draft changed since the copy this tab opened or last
           wrote, and the save is a conflict, which Save answers as it always
           has for the account's, by keeping both. Read and written a moment
           apart, not as one: two saves in the same instant could still both
           pass, and people do not save twice in an instant. */
        if (existing && body.baseUpdatedAt && existing.updatedAt && existing.updatedAt !== body.baseUpdatedAt) {
          var changed = new Error('This draft changed in another tab.');
          changed.conflict = true;
          throw changed;
        }
        if (!existing && items.length >= LIMIT) {
          throw new Error('Your drafts are full. Delete one to make room for this one.');   // this browser's: no Studio here (skribl/drafts.py full_words)
        }
        var sum = {
          id: existing ? existing.id : ('b' + Date.now().toString(36) + Math.random().toString(36).slice(2, 8)),
          kind: body.kind, title: body.title || 'Untitled Skribl', thumbnail: body.thumbnail || null,
          createdAt: existing ? existing.createdAt : now, updatedAt: now
        };
        var rest = items.filter(function (i) { return i.id !== sum.id; });
        // The record carries its own summary, so recover() can rebuild a row.
        return store().put('saved:' + sum.id, { id: sum.id, kind: sum.kind, title: sum.title, payload: body.payload,
                                                thumbnail: sum.thumbnail, savedAt: sum.updatedAt })
          .then(function () { return store().put(IDX, { items: [sum].concat(rest) }); })
          .then(function () { return sum; });
      });
    },
    // THE RECORD FIRST, THEN THE ROW (v317). The other order, with recover()
    // re-adding any record the index does not name, brought a draft back
    // whenever the second step failed. Now a failed first step changes nothing,
    // and a failed second step leaves a row recover() drops on the next list.
    remove: function (id) {
      return readIndex().then(function (items) {
        return store().del('saved:' + id).then(function () {
          return store().put(IDX, { items: items.filter(function (i) { return i.id !== id; }) });
        });
      });
    }
  };

  var backend = (cfg.signedIn && cfg.api) ? server : local;

  /* ---- SAVED MEANS SAVED IN THE STUDIO --------------------------------- */
  /* The owner's yes (Dec 24, "I like all your ideas") to A on the page
     "Blooby, walked": "a piece drawn from the Studio saves itself into the
     Studio, at the moment it says Saved". Walked first-hand that morning:
     the Studio, Draw, a line, Done, "Saved. Play to watch it, or Keep drawing
     to add more", back: the Studio empty. The word was true of the phone
     alone (the editor's own autosave); the Studio had the piece only once
     the menu's Save was pressed, and nobody would guess that.

     WHERE A HOST NAMES THE PERSON'S STUDIO (skribl.set_studio: the Pad's and
     Flip's own pages, signed in; never a composer, whose drawing is its
     post's), keepSelf() keeps the drawing in their drafts, which are the
     Studio's work in progress: made the first time, written over after. The
     Pad asks as Done says Saved (app.js endRecordingTake). QUIET: no name is
     asked for and nothing more is said when it lands; the menu's Save still
     asks for a name the first time (asks(): a piece that only ever kept
     itself has not been asked).

     ONE PIECE, NOT A COPY EACH TIME. A page forgets which draft its canvas
     is at every load (init), so a drawing kept, left and come back to would
     be kept again as a second piece of the same name (the menu's Save did
     that: Save, reload, Save, two drafts; where there is a Studio it takes
     the piece up as this does, saveAsking). So the draft the canvas was last
     (held, with the moment it was written) is looked at once a page, and
     taken up again only if the canvas BEGINS AS IT DOES (sameStart: its
     first sitting's moment, or its first points): the same piece, further
     along. Anything else on the canvas is a new piece, and a hint gone
     stale never writes over another drawing. It is written over only from
     the copy this browser last wrote (baseUpdatedAt, as Save sends it):
     changed somewhere else since, both are kept, as Save keeps both.

     ONE AT A TIME: a Done while the last one is still on its way waits for
     it and keeps once more, so two taps never make two pieces.

     NEVER WITHOUT WHAT HAS NOT COME BACK (Dec 26). A drawing opened again asks
     this browser's store for its photo, its song and its paper, and a phone's
     store can answer late, or refuse. Kept meanwhile, the Studio's copy was
     written over WITHOUT ITS PHOTO, by nothing more than opening a piece and
     going back (both editors; made to happen first), and that copy may be the
     only one that has it. So while anything of it is owed (late) the Studio's
     copy is left as it is, whole, and is owed the piece as it is owed one with
     no signal; and it says so at Done, where "Saved" would not be true. The
     menu's Save keeps both, as for a draft changed on another device; and a
     post made from the piece does not let it go (releasing). A file still
     being read is waited for, five seconds at most, as Open it waits (until).
     WHEN IT CANNOT REACH THE STUDIO the drawing is where it always was, on
     the device, and the toast says that in place of "Saved": it is owed, and
     goes by itself when the signal is back, at the next Done, or the next
     time the page opens; a full Studio says so in the server's own words.
     WHATEVER THE CANVAS HOLDS BY THEN (Dec 26). What went was what was on
     the canvas: New in between, or a file opened, and the drawing that had
     been promised was nowhere. So the whole of it is kept for the Studio as
     that is said (lib/tostudio.js), and it is that that goes. One that could
     not be kept so (its photo has not come back; the store refuses; the file
     that keeps it is not in yet) waits beside the slot as it makes way
     (park), and is offered as another tab's drawing is. Owed to the person
     signed in as it was said, and to nobody else who signs in on this
     browser. */
  /* NOT A POSTED DRAWING OPENED AGAIN (Wrap it again, the Library's Edit:
     window.SKRIBL_REWRAP, SKRIBL_REEDIT): that is the post's, and a copy of
     it kept as work in progress, at Done or on the way back, would be a
     second piece nobody made. */
  var studio = !!cfg.studio && !global.SKRIBL_REWRAP && !global.SKRIBL_REEDIT;
  var thin = null;   // the draft the menu's Save last wrote without what had not come back (save)
  var keepRun = null, keepMore = false, lookedUp = false, leaving = false;
  /* THE PIECE ON THE CANVAS, as Drafts knows it: its draft's id there, the copy
     it was made from (`base`), what was kept of it (`work`), whether it only
     ever kept itself (`only`), and the name it has there (`title`).
     ONE OF THESE A CANVAS (Dec 26). They were the page's, and a save told the
     page when it landed: Done, New while it was still on its way, a line, Done,
     and the page took the second drawing for the first one's piece and wrote it
     over. New, or a drawing opened, begins another (forget), a save tells the
     one it was made of, and New's Undo brings that one back (resume). */
  var cur = { id: null };
  var KEPT_HERE = 'Kept on this device. ';
  function selfKeeps() { return !!(opts && studio && backend === server); }
  var WHO = cfg.who || '1';
  function owed(v) {
    try {
      var k = heldKey() + '.owed', is = global.localStorage.getItem(k), mine = is === WHO || is === '1';   // ('1': written before it said whose)
      // (Another tab of this editor has the same note, and lets go of it for a piece of its own: this page's is its own too.)
      if (v === undefined) return mine || !!cur.owes;
      cur.owes = !!v;
      if (v) global.localStorage.setItem(k, WHO); else if (mine) global.localStorage.removeItem(k);
    } catch (e) {}
    return false;
  }
  // One piece's name in this browser, however far along: its editor, the piece it is in the Studio, and where it began;
  // with no line of its own yet, all there is of it.
  function pieceKey(p) {
    var from = born(p), t = from == null ? begins(p) || work(p) : '', h = 0, was = !cur.id && heldWas();
    for (var i = 0; i < t.length; i++) h = (h * 31 + t.charCodeAt(i)) | 0;
    function named(id) { return [opts.kind, id || '', from == null ? 'h' + h : from].join(':'); }
    // (Come back to since a reload, and kept for the Studio before it: that piece still.)
    return was && queued(named(was.id)) ? named(was.id) : named(cur.id);
  }
  // lib/tostudio.js, which comes once the page is up.
  function queue(then) {
    return (global.SkriblToStudio ? Promise.resolve() : global.skriblLoadVendor ? global.skriblLoadVendor('tostudio') : Promise.reject(new Error('no queue here')))
      .then(function () { return then(global.SkriblToStudio); });
  }
  // The line a piece kept for the Studio leaves (there: `who` it is for, and what it was sent as): asked here, where
  // nothing can be waited for. Is it kept whole, and not sent yet?
  function line(k) {
    try { return JSON.parse(global.localStorage.getItem('skribl.drafts.tostudio')).filter(function (n) { return n.k === k && n.who === WHO; })[0] || {}; } catch (e) { return {}; }
  }
  function queued(k) { var n = line(k); return !!n.k && !n.id; }
  /* THE CANVAS IS ABOUT TO BE ANOTHER DRAWING'S: a piece the Studio is owed
     and has not been kept for it waits beside the slot (above). One whose save
     is still on its way waits there too, until it lands (settled). */
  function park() {
    var T = global.SkriblOtherTab, k;
    if (!selfKeeps() || !owed() || cur.parked || !T || !T.park || (opts.hasContent && !opts.hasContent())) return;
    try { k = pieceKey(opts.serialize()); } catch (e) { k = null; }
    if (k && !queued(k)) cur.parked = T.park();
  }
  function unpark(c) {
    if (c.parked) global.SkriblOtherTab.unpark(c.parked);
    c.parked = '';
  }
  // This browser's note of the piece that only ever kept itself (its id): the one the menu's Save still owes a
  // name's asking, however its page comes back to it (taken up again, or opened from the Studio).
  function selfMark(v, c) {
    try {
      var k = heldKey() + '.self', id = (c || cur).id || '';
      if (v === undefined) return !!id && global.localStorage.getItem(k) === id;
      if (v && id) global.localStorage.setItem(k, id);
      else if (!v && global.localStorage.getItem(k) === id) global.localStorage.removeItem(k);
    } catch (e) {}
    return false;
  }
  // Where a drawing began: its first sitting's own moment where it keeps them, or the moment the words on its back were
  // begun (`bloob.at`), whichever came first; else its first points.
  function took(p) { var k = p && p.takes && p.takes[0]; return k && typeof k.at === 'number' ? k.at : null; }
  function wrote(p) { var b = p && p.bloob; return b && typeof b.at === 'number' ? b.at : null; }
  function born(p) { var t = took(p), w = wrote(p); return t == null ? w : w == null ? t : Math.min(t, w); }
  function begins(p) {
    var st = p && p.frames && p.frames[0] && p.frames[0].strokes;
    if (!st || !st.length || typeof st[0] !== 'object') return null;
    return JSON.stringify(st.slice(0, 12).map(function (q) { return [q.x, q.y, q.t]; }));
  }
  function sameStart(a, b) {
    if (!a || !b) return false;
    var ka = took(a), kb = took(b), wa = wrote(a);
    // (The same words' beginning is the same piece, whichever of the two had a line yet.)
    if (wa != null && wa === wrote(b)) return true;
    if (ka != null && kb != null) return ka === kb;
    var x = begins(a);
    return !!x && x === begins(b);
  }
  function typedName() { var el = nameField(); return el && el.value ? el.value.trim() : ''; }
  // A moment as the server says it two ways (a save's answer ends +00:00, a draft read back ends with nothing): one way.
  function moment(v) { return String(v || '').replace(/(\+00:00|Z)$/, ''); }
  // `quiet`: nobody pressed anything (what was owed, going by itself).
  function keepSelf(quiet) {
    if (!selfKeeps()) return Promise.resolve(null);
    if (keepRun) { keepMore = true; return keepRun; }
    var mine = keepRun = until(function () { return opts.busy && opts.busy(); }).then(function () { return keepOnce(quiet); }).then(function (r) {
      if (keepRun === mine) keepRun = null;
      if (keepMore) { keepMore = false; return keepSelf(); }
      return r;
    });
    return mine;
  }
  function keepOnce(quiet) {
    if (opts.hasContent && !opts.hasContent()) return Promise.resolve(null);
    if (late()) {
      owed(true);
      if (!leaving && quiet !== true) opts.toast(KEPT_HERE + 'Your Studio gets it when its ' + late() + ' is back.');
      return Promise.resolve(null);
    }
    var c = cur, payload, w, k, as;
    try { payload = opts.serialize(); w = work(payload); k = pieceKey(payload); as = line(k); } catch (e) { return Promise.resolve(null); }
    if (!c.id && as.id) { c.id = as.id; c.base = as.base; c.only = true; held(as.id); selfMark(true); }   // sent from where it was kept, while this page showed it
    if (c.id && w === c.work) { settled(c, k); return Promise.resolve(c.id); }   // the Studio has it as it is
    owed(true);   // from here until it has landed: a page closed while it is on its way sends it the next time it opens
    // (Its name and its picture now: another drawing may be on the canvas by the time it is sent.)
    var typed = typedName(), name = global.SkriblName && global.SkriblName.get(), pic = thumbFrom(opts.thumbnail && opts.thumbnail());
    return takeUp(c, payload, w).then(function () {
      if (c.id && w === c.work) { settled(c, k); return c.id; }
      return keepWrite(c, k, { kind: opts.kind, title: typed || c.title || name || 'Untitled Skribl', payload: payload, thumbnail: pic }, w, true, quiet === true);
    });
  }
  // The Studio has it: nothing of it is owed, on the canvas or where it was kept for the Studio (`k`, its name there).
  function settled(c, k) {
    if (!selfKeeps()) return;
    if (c === cur) owed(false);
    unpark(c);
    if (k && queued(k)) queue(function (Q) { Q.gone(k); }).catch(function () { /* sent once more, into the same piece */ });
  }
  /* The draft this canvas was, taken up again: once a page, and only the same piece. */
  function takeUp(c, payload, w) {
    if (c.id || lookedUp) return Promise.resolve();
    lookedUp = true;
    var was = heldWas();
    if (!was) return Promise.resolve();
    return backend.load(was.id).then(function (rec) {
      if (c.id || !sameStart(rec.payload, payload)) return;
      var same = false;
      try { same = work(rec.payload) === w; } catch (e) {}
      // With no note of the copy it was (kept before Dec 24), only a drawing unchanged is taken up.
      if (!was.base && !same) return;
      c.id = was.id;
      c.base = was.base || rec.updatedAt || null;
      c.only = selfMark(undefined, c);
      c.title = rec.title || null;
      if (same) c.work = w;
      if (c === cur && !typedName() && rec.title && global.SkriblName) global.SkriblName.set(rec.title);   // its name comes back with it, as a draft opened brings its own
    }, function (e) { if (e && e.message === NO_SIGNAL) lookedUp = false; });   // (not looked at: asked again, or it would be kept as a second piece)
  }
  function keepWrite(c, k, body, w, again, quiet) {
    var was = c.id, title = body.title, maybe = was ? null : heldWas();
    delete body.baseUpdatedAt;
    if (was && c.base) body.baseUpdatedAt = c.base;
    function landed(sum) {
      c.id = sum.id;
      c.base = sum.updatedAt || null;
      if (!was) c.only = true;
      c.title = sum.title || title;
      c.work = w;
      if (c === cur) { held(sum.id); selfMark(!!c.only); filed(); }
      settled(c, k);
      return sum.id;
    }
    return backend.save(was, body).then(landed, function (e) {
      // Deleted in the Studio since: what is on the canvas is a new piece.
      if (was && again && /not found/i.test(e.message)) { c.id = null; c.base = null; return keepWrite(c, k, body, w, false, quiet); }
      // Changed on another device since this browser wrote it: both are kept, as Save keeps both.
      if (was && e.conflict) {
        delete body.baseUpdatedAt;
        body.title = title + ' (copy)';
        was = maybe = null;
        return backend.save(null, body).then(function (sum) {
          opts.toast('This draft changed on another device, so yours was saved as a copy.');
          return landed(sum);
        }, notKept);
      }
      return notKept(e);
    });
    // Owed, whatever the reason, and kept whole for the Studio (WHATEVER THE CANVAS HOLDS BY THEN).
    function notKept(e) {
      var m = e && e.message ? e.message : '';
      if (c === cur) owed(true);
      // (On the way out by the arrow nothing is said, below; nor where nobody pressed anything: it was said at Done.)
      if (!leaving && !quiet) {
        opts.toast(KEPT_HERE + (m === NO_SIGNAL ? 'Your Studio gets it when you\u2019re back online.' : /full/i.test(m) ? m : 'It couldn\u2019t be saved to your Studio just now.'));
      }
      return queue(function (Q) {
        return Q.keep(k, WHO, { kind: body.kind, title: body.title, payload: body.payload, thumbnail: body.thumbnail, id: was, base: body.baseUpdatedAt || null, held: maybe });
      }).then(function (kept) { if (kept) unpark(c); return null; }, function () { return null; });
    }
  }
  if (studio && backend === server) {
    // Owed from a time with no signal: it goes when the signal is back, and the next time the page opens (lib/tostudio.js).
    var flush = function () {
      if (!opts) return;
      queue(function (Q) {
        return Q.flush({ who: WHO, owed: owed, save: backend.save, load: backend.load, same: sameStart,
                         again: function () { lookedUp = false; return keepSelf(true); }, say: function (m) { opts.toast(m); } });
      }).catch(function () { if (owed()) keepSelf(true); });
    };
    global.addEventListener('online', flush);
    global.setTimeout(flush, 3000);
    /* THE WAY BACK KEEPS THE PIECE TOO, AND WAITS FOR IT (two seconds at
       most). First for a piece on its way: Done and then the arrow at once,
       and the page before would be the Studio without it. And, the owner's
       yes of Dec 24 ("Three small looks is yes to all", its fifth: "both the
       Pad and Flip also keep the piece in the Studio when you tap the back
       arrow"), the arrow itself keeps what is on the canvas, in both
       editors: Flip has no Done, so a Flip reached the Studio only by its
       menu's Save, and a Pad left with a take still open had this device's
       copy alone. Kept as Done keeps it (keepSelf): one piece, quiet, and
       nothing sent while it is drawn. With nothing new since the last keep,
       nothing is written and the arrow goes at once.
       NOTHING IS SAID ON THE WAY OUT (`leaving`): a note risen as the page
       goes is a flicker nobody reads. A piece the Studio could not take is
       where it always was, on this device, and is owed: it goes by itself
       the next time the page opens or the signal is back, as at Done. So is
       one still on its way when the two seconds are up.
       The arrow's own press is history's Back (the page's first script,
       _skribl_back_boot.html), which stands aside for a press already taken. */
    // (A page brought back whole, by the browser's Forward: it speaks again.)
    global.addEventListener('pageshow', function () { leaving = false; });
    doc.addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('.editor-back') : null;
      if (!b || e.defaultPrevented) return;
      e.preventDefault();
      leaving = true;
      var run = keepRun || keepSelf(), landed = false;
      var went = false, go = function () { if (!went) { went = true; if (!landed) owed(true); global.history.back(); } };
      var done = function () { landed = true; go(); };
      run.then(done, done);
      global.setTimeout(go, 2000);
    }, true);
  }

  /* ---- helpers --------------------------------------------------------- */
  // (Words on their own are read off it: finer, _skribl_bloob_keep.html `small`, and never so heavy that a piece would be refused for its picture, skribl/drafts.py.)
  function thumbFrom(canvas, w) {
    if (!canvas || !canvas.width) return null;
    w = w || canvas.fine || THUMB_W;
    try {
      var t = doc.createElement('canvas');
      t.width = w;
      t.height = Math.max(1, Math.round(canvas.height * w / canvas.width));
      var x = t.getContext('2d');
      x.fillStyle = '#0d0f14';
      x.fillRect(0, 0, t.width, t.height);
      x.drawImage(canvas, 0, 0, t.width, t.height);
      var u = t.toDataURL('image/jpeg', 0.72);
      return w > THUMB_W && u.length > 90000 ? thumbFrom(canvas, Math.max(THUMB_W, Math.round(w / 1.6))) : u;
    } catch (e) { return null; }
  }
  function ago(iso) {
    if (!iso) return '';
    var t = Date.parse(/Z|[+-]\d\d:\d\d$/.test(iso) ? iso : iso + 'Z');
    if (isNaN(t)) return '';
    // The Library's vocabulary (lib/posted.js), which every page that shows
    // drafts loads first; the compact form only if it somehow did not.
    if (global.SkriblPosted && global.SkriblPosted.ago) return global.SkriblPosted.ago(t);
    var s = Math.max(0, (Date.now() - t) / 1000);
    if (s < 60) return 'just now';
    if (s < 3600) return Math.floor(s / 60) + 'm ago';
    if (s < 86400) return Math.floor(s / 3600) + 'h ago';
    if (s < 86400 * 7) return Math.floor(s / 86400) + 'd ago';
    return new Date(t).toLocaleDateString();
  }
  function el(tag, cls, text) {
    var e = doc.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  /* ---- the sheet ------------------------------------------------------- */
  var sheet = null, scrim = null, listEl = null, opts = null, opener = null, thisPic = null;

  function build() {
    scrim = el('div', 'sdrafts-scrim');
    scrim.hidden = true;
    sheet = el('div', 'sdrafts-sheet');
    sheet.id = 'savedDraftsSheet';
    sheet.hidden = true;
    sheet.setAttribute('role', 'dialog');
    sheet.setAttribute('aria-modal', 'true');
    sheet.setAttribute('aria-label', 'Your drafts');
    var head = el('div', 'sdrafts-head');
    var h = el('h2', 'sdrafts-title', 'Your drafts');
    var close = el('button', 'sdrafts-close');
    close.type = 'button';
    close.setAttribute('aria-label', 'Close');
    if (global.SkriblMarks) global.SkriblMarks.into(close, 'close', '\u2715'); else close.textContent = '\u2715';
    close.addEventListener('click', hide);
    head.appendChild(h);
    head.appendChild(close);
    var sub = el('p', 'sdrafts-sub', backend.where === 'account'
      ? 'Saved to your account, on every device you sign in on.'
      : 'Saved on this browser only.');
    listEl = el('div', 'sdrafts-list');
    // The scroll bar's lane, only while the list scrolls (styles.css).
    if (typeof global.ResizeObserver === 'function') new global.ResizeObserver(lane).observe(listEl);
    /* THIS DRAWING, and THE FILE BOTH WAYS (owner, after v323: drafts and
       backups as one choice). The ⋯ menu writes the name row and the two
       .skribl rows in .menu-movers (templates/skribl/_skribl_menu.html); the
       elements themselves move here, so the listeners each editor bound to
       them at load (lib/nametab.js; editor_menu.js / flip.js) come along. A
       tap on one puts this sheet away first: each opens something of its own. */
    var movers = doc.querySelector('.menu-movers');
    var nameBtn = movers && movers.querySelector('[data-drafts-slot="name"]');
    var fileBtns = movers ? [].slice.call(movers.querySelectorAll('[data-drafts-slot="file"]')) : [];
    var mine = el('div', 'sdrafts-this');
    thisPic = el('span', 'sdrafts-thumb sdrafts-this-thumb');
    thisPic.setAttribute('aria-hidden', 'true');
    var saveNow = el('button', 'sdrafts-save', 'Save');
    saveNow.type = 'button';
    saveNow.setAttribute('aria-label', 'Save this drawing to your drafts');
    saveNow.addEventListener('click', function () {
      if (asks()) hide();   // the name box drops from the header, under this sheet
      saveAsking().then(function (sum) { if (sum && !sheet.hidden) refresh(); });
    });
    mine.appendChild(thisPic);
    if (nameBtn) { nameBtn.addEventListener('click', hide, true); mine.appendChild(nameBtn); }
    mine.appendChild(saveNow);
    var savedLbl = el('h3', 'sdrafts-label', 'Saved drafts');
    var files = el('div', 'sdrafts-files');
    fileBtns.forEach(function (b) { b.addEventListener('click', hide, true); files.appendChild(b); });
    // A phone's grabber, like every other sheet's: tap it or swipe the sheet
    // down to close (lib/sheetswipe.js). Hidden above phone widths.
    var grab = el('div', 'sdrafts-grab');
    grab.setAttribute('aria-hidden', 'true');
    sheet.appendChild(grab);
    sheet.appendChild(head);
    sheet.appendChild(mine);
    sheet.appendChild(savedLbl);
    sheet.appendChild(sub);
    sheet.appendChild(listEl);
    if (fileBtns.length) {
      sheet.appendChild(el('h3', 'sdrafts-label', 'As a file'));
      sheet.appendChild(files);
    }
    doc.body.appendChild(scrim);
    doc.body.appendChild(sheet);
    scrim.addEventListener('click', hide);
    if (window.SkriblSheetSwipe) window.SkriblSheetSwipe.attach(sheet, { handle: grab, close: hide });
    sheet.addEventListener('keydown', function (e) { if (e.key === 'Escape') { e.stopPropagation(); hide(); } });
  }

  function hide() {
    if (!sheet || sheet.hidden) return;
    if (global.SkriblModal) global.SkriblModal.close(sheet);
    // Eases down on a phone with its dim, then hides (lib/sheetswipe.js).
    var gone = function () { sheet.hidden = true; scrim.hidden = true; };
    if (global.SkriblSheetSwipe) global.SkriblSheetSwipe.slideOut(sheet, { fade: [scrim], done: gone });
    else gone();
  }

  /* ONE ROW ASKS AT A TIME (v317). The owner's phone showed two rows both
     saying "Tap again" -- arming a row never disarmed the one armed before it,
     so an old question sat beside a new one. Every row registers how to put
     itself back, and arming any row puts every other one back first. */
  var disarmers = [];
  function disarmOthers(keep) {
    disarmers.forEach(function (d) { if (d !== keep) d(); });
  }

  /* When the store is not answering, drafts saved now are kept in a smaller
     one and older ones may not show until it answers: say so, above the list,
     rather than let an incomplete list pass for the whole one. */
  function stalled() {
    return backend === local && global.SkriblDraftStore && global.SkriblDraftStore.degraded
      && global.SkriblDraftStore.degraded();
  }
  var STALLED = 'This browser\u2019s storage is slow to answer. Drafts you save now are kept, and older ones will show when it answers.';
  function render(items) {
    listEl.textContent = '';
    disarmOthers(null);   // a stale question takes its listener with it
    disarmers = [];
    if (stalled()) listEl.appendChild(el('p', 'sdrafts-stalled', STALLED));
    if (!items.length) {
      listEl.appendChild(el('p', 'sdrafts-empty',
        'No saved drafts yet. Save this one with Save, above.'));
      return;
    }
    /* THE DRAFTS ARE ONE CARD (the owner's "B, equal lines", Nov 14: "Do we
       need everything to be in a pill?"), as the menu's own list draws it,
       a hairline between two rows (styles.css .sdrafts-card); a note above
       the list stays outside it. */
    var card = el('div', 'sdrafts-card');
    listEl.appendChild(card);
    items.forEach(function (it) {
      var row = el('div', 'sdrafts-row');
      var openBtn = el('button', 'sdrafts-open');
      openBtn.type = 'button';
      openBtn.setAttribute('data-draft-id', it.id);
      var pic = el('span', 'sdrafts-thumb');
      if (it.thumbnail) {
        var img = doc.createElement('img');
        img.alt = '';
        img.src = it.thumbnail;
        pic.appendChild(img);
      }
      var words = el('span', 'sdrafts-words');
      var name = el('span', 'sdrafts-name', shownTitle(it.title));
      var other = it.kind !== opts.kind;
      var meta = el('span', 'sdrafts-meta', (it.kind === 'flip' ? 'Flip' : 'Pad') + ' \u00B7 ' + ago(it.updatedAt)
        + (other ? ' \u00B7 opens in ' + (it.kind === 'flip' ? 'Flip' : 'Pad') : ''));
      words.appendChild(name);
      words.appendChild(meta);
      openBtn.appendChild(pic);
      openBtn.appendChild(words);
      var metaText = meta.textContent;
      openBtn.addEventListener('click', function () {
        // ONE TAP OPENS IT (openDraft, below): what is on the canvas goes to
        // Drafts first, so there is nothing to ask. A Delete asking on another
        // row is put back, as any row's tap puts it back.
        disarmOthers(null);
        openDraft(it, function (w) {
          meta.textContent = w || metaText;
          return meta.isConnected && !sheet.hidden;   // false: nobody sees the row
        });
      });
      row.appendChild(openBtn);
      /* ITS END IS THE LIBRARY'S (D3): one ⋯ with Open in Pad (or Flip), Save
         a .skribl file and Delete. At every width, because the sheet is a
         phone's width even on a desk (460px), and the menu floats over the
         list, which would cut it off. Open in the menu is the card's own tap,
         so it keeps work on the canvas in Drafts first. */
      rowEnd(row, it, {
        open: function () { openBtn.click(); },
        meta: meta,
        disarmers: disarmers,
        float: true,
        remove: function () {
          // The list is rebuilt, and the Delete that had focus goes with it;
          // a keyboard user left on <body> was outside the dialog, where Tab
          // and Escape no longer reached it (third review). Focus lands on the
          // row that took this one's place, or the sheet's close button.
          var at = Array.prototype.indexOf.call(listEl.querySelectorAll('.sdrafts-row'), row);
          var hadFocus = row.contains(document.activeElement);
          return backend.remove(it.id).then(function () {
            if (cur.id === it.id) cur.id = null;
            return refresh();
          }).then(function () {
            if (!hadFocus || sheet.hidden) return;
            var rows = listEl.querySelectorAll('.sdrafts-row');
            var next = rows[Math.min(at, rows.length - 1)];
            var target = (next && next.querySelector('.sdrafts-open')) || sheet.querySelector('.sdrafts-close');
            if (target) target.focus();
          });
        }
      });
      card.appendChild(row);
    });
    lane();
  }
  /* iOS paints its scroll bar OVER the list, so while the list scrolls the
     rows leave it a lane (v317); while it does not, they are as wide as the
     cards above and below them (owner's iPhone, after v324). */
  function lane() {
    if (listEl) listEl.classList.toggle('sdrafts-scrolls', listEl.scrollHeight > listEl.clientHeight + 1);
  }

  // Only the LATEST list draws: an earlier read that answers late would put a
  // just-deleted row back, which then answers "not found" (v317 review).
  var listSeq = 0;
  function refresh() {
    var mine = ++listSeq;
    listEl.textContent = '';
    listEl.appendChild(el('p', 'sdrafts-empty', 'Loading\u2026'));
    return backend.list().then(function (items) {
      if (mine === listSeq) render(items);
    }, function (e) {
      if (mine !== listSeq) return;
      /* A list that cannot be read says so and offers the way back, rather
         than "Loading…" for good (v317, the owner's iPhone). */
      listEl.textContent = '';
      listEl.appendChild(el('p', 'sdrafts-empty', e.message));
      var again = el('button', 'sdrafts-retry', 'Try again');
      again.type = 'button';
      again.addEventListener('click', refresh);
      listEl.appendChild(again);
    });
  }

  // The drawing on the canvas, small, as its draft would be saved.
  function paintThis() {
    if (!thisPic) return;
    thisPic.textContent = '';
    var src = thumbFrom(opts.thumbnail && opts.thumbnail());
    if (!src) return;
    var img = doc.createElement('img');
    img.alt = '';
    img.src = src;
    thisPic.appendChild(img);
  }

  function show(from) {
    if (!opts) return;   // the sheet is an editor's; the Library lists drafts itself
    if (!sheet) build();
    opener = from || null;
    if (global.SkriblSheetSwipe) global.SkriblSheetSwipe.cancelSlide(sheet);
    paintThis();
    sheet.hidden = false;
    scrim.hidden = false;
    if (global.SkriblSheetSwipe) global.SkriblSheetSwipe.slideIn(sheet);
    if (global.SkriblModal) global.SkriblModal.open(sheet, opener);
    refresh();
  }

  /* The other editor opens it: the draft's id rides in the URL of that
     editor's own menu link, so a composer session stays a composer session. */
  function handOff(it) {
    var url = opts.otherUrl && opts.otherUrl();
    if (!url) return;
    global.location.href = url + (url.indexOf('?') >= 0 ? '&' : '?') + 'draft=' + encodeURIComponent(it.id);
  }

  /* ONE TAP OPENS IT (the owner's "yes", after the Library's one line). It
     asked "Tap again -- this replaces what is on your canvas", and the second
     tap did: a drawing never saved was gone. Now what is on the canvas is kept
     in Drafts first, as the Library's Open it keeps it (keepFirst: not again
     if it is the draft it was opened as, unchanged; its photo and song waited
     for), so there is nothing to ask. A blank canvas keeps nothing. A draft
     for the other editor replaces nothing here, and that editor asks over its
     own work (?draft=, the one line). If the drawing cannot be kept, nothing
     is replaced and the row says why (say: its second line, a live region;
     a toast when the row is not on screen, the sheet closed while it kept).
     A second tap while one keeps and opens does nothing, so a double tap
     keeps one copy, not two; an open that never answers (a store that hangs)
     is given up after 20s, and its late answer opens nothing, so the list
     never stops listening. */
  var opening = null, forgot = {};   // (what forget() let go of, by the piece it was: resume)
  function openDraft(it, say) {
    if (it.kind !== opts.kind) { hide(); handOff(it); return; }
    if (opening && Date.now() - opening.at < 20000) return;
    var mine = opening = { at: Date.now() };
    var keep = !!(opts.hasContent && opts.hasContent());
    if (keep && say) say('Keeping your drawing in Drafts\u2026');
    (keep ? keepFirst() : Promise.resolve()).then(function () {
      return backend.load(it.id);
    }).then(function (rec) {
      if (opening !== mine) return;   // given up on: a later tap opens instead
      opening = null;
      if (say) say('');
      hide();
      opts.load(rec.payload);
      adopt(it.id, rec);
      opts.toast('Opened \u201C' + shownTitle(rec.title) + '\u201D'
        + (keep ? '. The drawing you had open is in Drafts.' : ''));
    }, function (e) {
      if (opening !== mine) return;
      opening = null;
      var w = (e && e.message ? e.message + ' ' : '') + (keep ? 'Nothing was replaced.' : '');
      if (!(say && say(w))) opts.toast(w);
    });
  }

  function save() {
    // A file still being read would be saved under its new name with the old
    // bytes, or not at all while the toast said Saved (third review). First,
    // because a photo on its way is work even before it counts as content.
    if (opts.busy && opts.busy()) { opts.toast('Preparing media \u2014 try again in a moment'); return Promise.resolve(null); }
    if (opts.hasContent && !opts.hasContent()) { opts.toast('Draw something to save'); return Promise.resolve(null); }
    var payload;
    try { payload = opts.serialize(); } catch (e) { opts.toast('Could not read the drawing to save it.'); return Promise.resolve(null); }
    var title = (global.SkriblName && global.SkriblName.get()) || 'Untitled Skribl';
    var body = { kind: opts.kind, title: title, payload: payload, thumbnail: thumbFrom(opts.thumbnail && opts.thumbnail()) };
    var c = cur, was = c.id, k = selfKeeps() ? pieceKey(payload) : '';
    /* THE COPY THIS SAVE IS MADE FROM (the v321 audit's SK-AUD-004). An
       account draft can be open on two devices; without this the second save
       replaced the first, silently. The server overwrites only if the stored
       draft is still the one this editor opened or last saved, and answers 409
       otherwise -- and then BOTH are kept: this one is saved as a new copy and
       the toast says why. This browser's own store has one writer per draft
       and ignores it. */
    if (was && c.base) body.baseUpdatedAt = c.base;
    var w = null;
    try { w = work(payload); } catch (e) {}
    // Something of it has not come back (keepSelf, NEVER WITHOUT): the draft that has it is not written over. One
    // saved so already (thin) never had it, and is this drawing's to go on saving into.
    var short = !!late();
    if (was && short && was !== thin) return asCopy('Your ' + late() + ' is still missing');
    function asCopy(why) {
      delete body.baseUpdatedAt;
      body.title = title + ' (copy)';
      return backend.save(null, body).then(function (sum) {
        c.id = sum.id;
        c.base = sum.updatedAt || null;
        thin = short ? sum.id : null;
        c.only = false; c.title = body.title;   // (named by the person's own Save, as below)
        if (c === cur) {
          held(sum.id);
          // (Its name with it, or the next Save would put the first one's name back on it: two drafts nobody could tell apart.)
          if (global.SkriblName && global.SkriblName.set) global.SkriblName.set(body.title);
          selfMark(false);
        }
        if (!short) settled(c, k);
        opts.toast(why + ', so ' + (/^This/.test(why) ? 'yours' : 'this') + ' was saved as a copy.');
        return sum;
      }, function (e2) { opts.toast(e2.message); return null; });
    }
    return backend.save(was, body).then(function (sum) {
      c.id = sum.id;
      c.base = sum.updatedAt || null;
      thin = short ? sum.id : null;
      c.work = w; c.only = false; c.title = title;   // (keepSelf, above: the Studio has it as it is, under this name)
      if (c === cur) { held(sum.id); selfMark(false); filed(); }
      settled(c, k);
      // "Updated" only when it was: a local store answers a vanished id with a
      // new draft rather than an error.
      opts.toast(was && sum.id === was ? 'Draft updated' : (backend.where === 'account' ? 'Saved to your drafts' : 'Saved to drafts on this browser'));
      return sum;
    }, function (e) {
      // A draft deleted elsewhere since it was opened: save it as a new one.
      if (was && /not found/i.test(e.message)) { c.id = null; c.base = null; return save(); }
      // Changed on another device since it was opened: keep both.
      if (was && e.conflict) return asCopy('This draft changed ' + (backend.where === 'account' ? 'on another device' : 'in another tab'));
      opts.toast(e.message);
      return null;
    });
  }

  /* THE FIRST SAVE ASKS FOR A NAME (owner, after the menu: "Should save draft
     ask for a name?"). Saved under a date name straight away, Your drafts
     filled with names nobody could tell apart. So the first Save of a drawing
     that has no name and is not a draft yet drops the name box (lib/nametab.js),
     filled with the date name and selected: one tap on Save keeps it, typing
     replaces it. Every Save after that is quiet. Backing out leaves the
     drawing as unnamed as it was: the filled-in name goes with the box.
     A date name in the field is still no name (a reopened drawing brings its
     date name back as its title): the box asks with that one selected. */
  function nameField() { return doc.getElementById('skriblName'); }
  function asks() {
    var el = nameField();
    // (a piece that only ever kept itself, keepSelf, has not been asked its name yet)
    if (!el || (cur.id && !cur.only) || !global.SkriblName || !global.SkriblName.open) return false;
    var v = el.value.trim();
    return !v || (global.SkriblName.isAuto && global.SkriblName.isAuto(v));
  }
  function saveAsking() {
    /* THE MENU'S SAVE TAKES THE PIECE UP AGAIN TOO (keepSelf, above), before
       it asks anything: come back to and saved from the menu before any Done,
       the drawing was a second piece of the same name, and the name box
       offered a new date name for one that had its own. */
    if (selfKeeps() && !cur.id && !lookedUp) {
      var p0 = null, w0 = null;
      try { p0 = opts.serialize(); w0 = work(p0); } catch (e) {}
      if (p0) return takeUp(cur, p0, w0).then(saveAsking);
    }
    if (!asks()) return save();
    // Refusals first, so the box never opens for a save that cannot happen.
    if (opts.busy && opts.busy()) { opts.toast('Preparing media \u2014 try again in a moment'); return Promise.resolve(null); }
    if (opts.hasContent && !opts.hasContent()) { opts.toast('Draw something to save'); return Promise.resolve(null); }
    return new Promise(function (resolve) {
      var el = nameField(), shell = doc.getElementById('nameShell');
      var filled = null, kept = false, seen = false, watch = null;
      global.SkriblName.open({ label: 'Save', onConfirm: function () { kept = true; save().then(resolve); } });
      setTimeout(function () {
        if (!el) return;
        if (!el.value) {
          filled = global.SkriblName.get();
          el.value = filled;
          el.dispatchEvent(new Event('input'));
        }
        // Selected: the box selects its text as it takes focus (nametab.js).
      }, 60);
      if (shell && global.MutationObserver) {
        watch = new MutationObserver(function () {
          var open = shell.classList.contains('open');
          if (open) { seen = true; return; }
          if (!seen) return;
          watch.disconnect();
          if (!kept && filled && el.value === filled) { el.value = ''; el.dispatchEvent(new Event('input')); }
          if (!kept) resolve(null);
        });
        watch.observe(shell, { attributes: true, attributeFilter: ['class'] });
      }
    });
  }

  /* ?draft=<id> on the way in: the other editor handed this one over.
     &release=1 with it (a host's Studio's Release, the owner's "All yes" to
     round two, Dec 12): once that draft is open, its Post sheet comes up, and
     what it posts as art names the draft (releasing(), lib/posttarget.js),
     so the host lets the draft go with the post. */
  var pendingRelease = null, releasingId = null;
  /* When the draft the address names has come, and which it is ({ id, base:
     its updatedAt }), or null: what was drawn on it over a host's page is laid
     over it then (lib/composekeep.js). */
  var arrived = null;
  function openFromUrl() {
    var id = null, release = false;
    try {
      var q = new URLSearchParams(global.location.search);
      id = q.get('draft');
      release = q.get('release') === '1';
    } catch (e) { return; }
    if (!id) return;
    try {
      var u = new URL(global.location.href);
      u.searchParams.delete('draft');
      u.searchParams.delete('release');
      global.history.replaceState(null, '', u.pathname + u.search + u.hash);
    } catch (e) {}
    if (release) pendingRelease = id;
    arrived = backend.load(id).then(function (rec) {
      /* WORK ON THE CANVAS IS ASKED ABOUT, never replaced (v317). Opening a
         draft from the Library lands on an editor that may be holding its own
         autosaved drawing, and loading over it lost that drawing without a
         word. So the sheet opens with this draft's row already asking "Tap
         again -- this replaces...", the question the sheet always asks.
         UNLESS IT IS THIS DRAFT, UNCHANGED (the owner, after the desk test:
         "it loads the file, but shows you the drafts menu over the draft you
         just picked"; their "all yes"). Saved, then opened from the Library,
         the canvas already holds it: nothing would be replaced, so it just
         opens. A different drawing is asked about in one line (ask, below),
         no longer with the whole list. */
      if (opts.hasContent && opts.hasContent()) {
        return whenSame(rec.payload).then(function (same) {
          if (same) { adopt(id, rec); return null; }
          /* THE SAME PIECE, FURTHER ALONG ON THIS CANVAS (Dec 24; the grid's
             G1 of Dec 23): drawn on here since it was last kept, then opened
             again from the Studio, it was asked about as if it were another
             drawing ("Open ...? What's on your canvas now goes to Drafts
             first"), and Open it filed the newer one as a second piece of the
             same name. Where the Studio's copy is the very one this browser
             last wrote and the canvas begins as it does, the canvas is that
             piece: it stays, and what was drawn since is kept (keepSelf). */
          var was = heldWas(), mine = null;
          try { mine = opts.serialize(); } catch (e) {}
          if (selfKeeps() && was && was.id === id && was.base && moment(was.base) === moment(rec.updatedAt) && sameStart(rec.payload, mine)) {
            adopt(id, rec);
            keepSelf(true);
            return null;
          }
          ask(id, rec);
          return null;
        });
      }
      opts.load(rec.payload);
      adopt(id, rec);
      return { id: id, base: cur.base };
    }, function (e) { opts.toast(e.message); return null; });
  }
  function adopt(id, rec) {
    cur = { id: id, base: rec.updatedAt || null, title: rec.title || null };
    if (global.SkriblName && rec.title) global.SkriblName.set(rec.title);
    held(id);
    // (keepSelf: the Studio has it as it was opened, so a Done with nothing new writes nothing)
    try { cur.work = work(rec.payload); } catch (e) { cur.work = null; }
    cur.only = selfMark();
    if (pendingRelease && pendingRelease === id) { pendingRelease = null; releasingId = id; postWhenReady(); }
  }
  /* RELEASE: the draft on the canvas, the editor's own Post opens its sheet
     (as ?post=1 does, lib/posttarget.js), once the Post button is ready for
     it: the drawing is laid down a frame or two after load. */
  function postWhenReady() {
    var tries = 0;
    (function go() {
      var b = doc.getElementById('postBtn');
      if (b && !b.disabled) { b.click(); return; }
      if (++tries < 60) global.setTimeout(go, 100);
    })();
  }
  /* THE DRAFT THE CANVAS WAS LAST, kept across a reload (this editor's kind,
     this browser), so a drawing that is already a saved draft, unchanged, is
     not saved again as a copy when another draft opens over it. A guess
     until proved: keepFirst compares it with the canvas before trusting it. */
  function heldKey() { return 'skribl.drafts.held.' + opts.kind; }
  /* AND THE COPY IT WAS (keepSelf, below): the moment the server wrote it, as
     this browser last saw it, beside its id, so a drawing taken up again
     after a reload is written over only from that copy, as Save writes. */
  // What is on the canvas is the draft it was last kept as, with nothing changed since.
  function unchanged() { try { return !!(opts && cur.id) && work(opts.serialize()) === cur.work; } catch (e) { return false; } }
  // It is in Drafts as it stands: another tab showing it, where there is one, need not keep it too (lib/othertab.js).
  function filed(sure) { var T = global.SkriblOtherTab; if (T && T.heard && T.heard() && (sure || unchanged())) T.done(); }
  function held(id) {
    try {
      if (id) global.localStorage.setItem(heldKey(), id); else global.localStorage.removeItem(heldKey());
      if (id && cur.base) global.localStorage.setItem(heldKey() + '.base', cur.base); else global.localStorage.removeItem(heldKey() + '.base');
    } catch (e) {}
  }
  function heldWas() {
    try { var id = global.localStorage.getItem(heldKey()); return id ? { id: id, base: global.localStorage.getItem(heldKey() + '.base') } : null; } catch (e) { return null; }
  }

  /* ONE SHORT QUESTION (the owner's "all yes" to A of the mock "Text, Song
     and Drafts"). A draft opened from the Library over a different drawing
     asks in one line under the header, in the glass "Another drawing is
     waiting" wears (lib/othertab.js, the owner's T1 and D2), with the same
     promise: Open it keeps what is on the canvas in Drafts first, as Save
     draft makes one, and says where it went; Keep drawing leaves everything
     as it was. If the drawing cannot be kept (Drafts full, the store not
     answering), nothing is replaced and the line says why. */
  var askBar = null;
  function ask(id, rec) {
    if (!askBar) {
      askBar = el('div', 'othertab sdrafts-ask');
      askBar.setAttribute('role', 'status');
      askBar.setAttribute('aria-live', 'polite');
      askBar.appendChild(el('span', 'othertab-words'));
      var b1 = el('button', 'othertab-open', 'Open it'), b2 = el('button', 'othertab-later', 'Keep drawing');
      b1.type = b2.type = 'button';
      askBar.appendChild(b1);
      askBar.appendChild(b2);
      doc.body.appendChild(askBar);
    }
    var words = askBar.querySelector('.othertab-words');
    var openBtn = askBar.querySelector('.othertab-open'), keepBtn = askBar.querySelector('.othertab-later');
    var name = shownTitle(rec.title);
    words.textContent = 'Open \u201C' + name + '\u201D? What\u2019s on your canvas now goes to Drafts first.';
    openBtn.disabled = keepBtn.disabled = false;
    askBar.hidden = false;
    keepBtn.onclick = function () { askBar.hidden = true; };
    openBtn.onclick = function () {
      openBtn.disabled = keepBtn.disabled = true;
      keepFirst().then(function () {
        askBar.hidden = true;
        opts.load(rec.payload);
        adopt(id, rec);
        opts.toast('Opened \u201C' + name + '\u201D. The drawing you had open is in Drafts.');
      }, function (e) {
        openBtn.disabled = keepBtn.disabled = false;
        words.textContent = (e && e.message ? e.message + ' ' : '') + 'Nothing was replaced.';
      });
    };
  }
  /* What is on the canvas, kept in Drafts before it is replaced: not again if
     it is the draft it was opened as or saved to, unchanged (compared, not
     assumed); its photo and song waited for first, 5s at most, read or still
     on their way back from the store (the editor's pending()), so a photo the
     restore has not put back yet is kept with the drawing, not lost. */
  function waiting() { return !!((opts.busy && opts.busy()) || (opts.pending && opts.pending())); }
  // Asked every tenth of a second, five seconds at most, until it is no longer so.
  function until(so) {
    return new Promise(function (done) {
      var n = 0;
      (function look() {
        if (!so() || ++n > 50) { done(); return; }
        setTimeout(look, 100);
      })();
    });
  }
  // What this browser's own store still owes the drawing, in a few words, or nothing (keepSelf, NEVER WITHOUT).
  function late() {
    var W = global.SkriblWrapPaper;
    // (lib/wrappaper.js itself did not come: the editor's own keeper of the paper says.)
    return waiting() ? 'photo or song' : (W ? W.waiting && W.waiting() : opts.paperOwed && opts.paperOwed()) ? 'wrapping paper' : '';
  }
  /* ...and what a draft opened over the drawing must wait for: filed without it, the drawing's copy here would go, and
     its bytes with it. Not a paper this browser's store has ANSWERED that it has none of (the editor's gone()): there
     is nothing left of that to wait for, and a person is never stuck behind it. */
  function mustWait() { return waiting() || (!!late() && !(opts.gone && opts.gone())); }
  function keepFirst() {
    var was = null;
    try { was = global.localStorage.getItem(heldKey()); } catch (e) {}
    var already = was ? backend.load(was).then(function (r) {
      try { return work(r.payload) === work(opts.serialize()); } catch (e) { return false; }
    }, function () { return false; }) : Promise.resolve(false);
    var c = cur, k = '';
    return already.then(function (same) {
      if (same) { filed(true); if (selfKeeps()) settled(c, pieceKey(opts.serialize())); return true; }
      return until(mustWait).then(function () {
        if (mustWait()) throw new Error('Your ' + late() + ' is still loading.');
        var title = (global.SkriblName && global.SkriblName.get()) || 'Untitled Skribl', payload = opts.serialize();
        if (selfKeeps()) k = pieceKey(payload);
        return backend.save(null, { kind: opts.kind, title: title, payload: payload,
                                    thumbnail: thumbFrom(opts.thumbnail && opts.thumbnail()) });
      }).then(function (sum) { filed(true); settled(c, k); return sum; });
    });
  }
  /* WHAT A DRAWING IS, to tell one from another: what the editor would save,
     less what is stamped when it is saved (the moments editor_post.js leaves
     out of "unchanged", Flip's savedAt, and the name a Flip without one is
     given by the minute), with a file known by its size and type, and every
     object's keys in one order: an account's draft comes back from the
     server with them sorted. A reloaded draft serialises to exactly what was
     saved, in both editors, once its photo and song are back
     (verify_clouddrafts, THE SAME DRAFT). */
  var STAMPED = { draftId: 1, createdAt: 1, updatedAt: 1, savedAt: 1, title: 1 };
  var MEDIA = { music: 1, photo: 1, bgImage: 1, musicMeta: 1, photoMeta: 1, mediaOmitted: 1 };
  function work(p, inkOnly) {
    return JSON.stringify(p, function (k, v) {
      if (STAMPED[k] || (inkOnly && MEDIA[k])) return undefined;
      if ((k === 'bloob' || k === 'told') && !v) return undefined;      // (no words of its own, said or not said: the same drawing)
      if (typeof Blob !== 'undefined' && v instanceof Blob) return { blob: v.size, type: v.type };
      if (!v || typeof v !== 'object' || Array.isArray(v)) return v;
      var o = {};
      Object.keys(v).sort().forEach(function (key) { o[key] = v[key]; });
      return o;
    });
  }
  /* A different drawing is told at once. The same drawing whose photo or song
     is still on its way back from the store (the Pad's lands about 0.1s
     after the page, Flip's too, and neither says it is busy all that time)
     is looked at again for 3s at most before it is asked about. */
  function whenSame(payload) {
    var want = work(payload), ink = work(payload, true), n = 0;
    return new Promise(function (done) {
      (function look() {
        var now;
        try { now = opts.serialize(); } catch (e) { done(false); return; }
        if (work(now) === want) { done(true); return; }
        if (work(now, true) !== ink || ++n > 30) { done(false); return; }
        setTimeout(look, 100);
      })();
    });
  }

  /* ---- a draft row's end (D3) ------------------------------------------ */
  /* THE SAME ⋯ AS A POSTED ROW (D3, the owner's pick A). A draft row ended in
     a bin while a posted row ended in a ⋯ on a phone and labelled buttons on
     a desk, so the two lists behaved differently. Now a phone's ⋯ opens Open
     in Pad (or Flip), Save a .skribl file, and Delete, last, under a line; a
     desk shows Save file and Delete, and the card itself opens the draft.
     Delete asks once, on itself, as a posted row's does: its word becomes the
     question and it turns red. The Library's Drafts tab and the editors' sheet
     end their rows here, so the two lists cannot drift apart again.

       rowEnd(row, it, { href | open(), remove() -> Promise, meta,
                         disarmers: [], float })

     `meta` is the row's second line, made a live region: a passing answer
     (a file that could not be made, a refused delete) and a desk's Delete
     question are said there. `disarmers` is the list's, so only one row asks
     at a time. `float` is for a list that scrolls (the editors' sheet): its
     open menu floats over the list instead of being cut off by it. */
  var DOTS = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="5" cy="12" r="1.9"/>'
    + '<circle cx="12" cy="12" r="1.9"/><circle cx="19" cy="12" r="1.9"/></svg>';
  function ico(paths) {
    return '<svg class="draft-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" '
      + 'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + paths + '</svg>';
  }
  // The kinds' own marks (lib/postedui.js), the download arrow, the one bin.
  // The Pad's nib as the editors' switch draws it (skribl/_skribl_nib.html nib(), the owner's "Yes", Dec 12,
  // to the Pad's mark beside Flip's book): its tip dipped in purple and the line it leaves, in its own box.
  var NIB =
    '<svg class="draft-ico nib-ic" viewBox="-28.78 -11.21 39.99 23.85" aria-hidden="true" focusable="false">' +
    '<path class="nib-line" pathLength="1" d="M -27.18 10.18 C -20.18 7.18 -16.18 13.18 -10.18 10.18" fill="none" stroke="#7c5cff" stroke-width="2" stroke-linecap="round"/>' +
    '<g class="nib-pen"><path class="nib-body" d="M 2.19 -7.71 L 7.71 -2.19 L 3.18 4.31 C -0.57 7.07 -5.3 8.56 -10.18 10.18 C -8.56 5.3 -7.07 0.57 -4.31 -3.18 Z" fill="currentColor"/>' +
    '<path class="nib-collar" d="M 4.38 -10.61 L 10.61 -4.38 L 8.98 -2.76 L 2.76 -8.98 Z" fill="currentColor"/>' +
    '<path class="nib-dip" d="M -5.12 8.46 C -6.77 9.06 -8.47 9.61 -10.18 10.18 C -9.61 8.47 -9.06 6.77 -8.46 5.12 Z" fill="#7c5cff"/>' +
    '<path class="nib-slit" d="M -1.84 1.84 L -6.79 6.79" fill="none" stroke="#7c5cff" stroke-width="1.25"/>' +
    '<circle class="nib-hole" cx="-1.13" cy="1.13" r="1.75" fill="#7c5cff"/></g>' +
    '</svg>';
  // Flip's book as the editors' switch draws it (skribl/_skribl_nib.html book(), the owner's "Yes, the nib
  // with the words beside", Dec 12): paper pages, a purple ball and its trail, in its own box.
  var BOOK = '<svg class="draft-ico book-ic" viewBox="1.85 4.09 20.3 16.71" aria-hidden="true" focusable="false">' +
    '<path class="book-page" d="M 11.25 6.75 C 8.85 5.3 6.1 4.95 3 5.45 L 3 18.35 C 6.1 17.85 8.85 18.2 11.25 19.65 Z" fill="#fff" stroke="currentColor" stroke-width="1.1" stroke-linejoin="round"/>' +
    '<path class="book-page" d="M 12.75 6.75 C 15.15 5.3 17.9 4.95 21 5.45 L 21 18.35 C 17.9 17.85 15.15 18.2 12.75 19.65 Z" fill="#fff" stroke="currentColor" stroke-width="1.1" stroke-linejoin="round"/>' +
    '<path class="book-trail" pathLength="1" d="M 5.6 15.2 C 6.9 9.4 10.9 8.4 14.1 12.4" fill="none" stroke="#7c5cff" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="0.001 0.12" opacity=".75"/>' +
    '<circle class="book-ball" cx="16" cy="14.1" r="2.05" fill="#7c5cff"/>' +
    '</svg>';
  var DOWN = '<path d="M12 3v12"/><path d="M7 10l5 5 5-5"/><path d="M5 21h14"/>';
  var BIN_D = '<path d="M3 6h18"/><path d="M8 6V4h8v2"/><path d="M19 6l-1 14H6L5 6"/><path d="M10 11v6M14 11v6"/>';

  // Delete's question is spoken as it is shown, through a live region (as the
  // posted rows' #postedStatus is), with no second line of words on screen.
  var live = null;
  function speak(words) {
    if (!live) {
      live = el('span', 'vis-hidden');
      live.setAttribute('role', 'status');
      live.setAttribute('aria-live', 'polite');
      doc.body.appendChild(live);
    }
    live.textContent = words;
  }

  // One row's menu is open at a time; a tap anywhere else or Escape shuts it,
  // and Escape hands focus back to its ⋯.
  var openRow = null;
  function rowMenu(row) {
    if (openRow && openRow !== row) {
      openRow.classList.remove('more-open', 'up');
      var was = openRow.querySelector('.draft-more');
      if (was) was.setAttribute('aria-expanded', 'false');
    }
    openRow = row || null;
    if (!row) return;
    row.classList.add('more-open');
    row.querySelector('.draft-more').setAttribute('aria-expanded', 'true');
    if (row._float) place(row); else flip(row, row.querySelector('.draft-acts'));
    var first = row.querySelector('.draft-act');
    if (first) first.focus();
  }
  /* ABOVE ITS ⋯ WHERE THE SCREEN ENDS FIRST (the owner's phone: the last
     draft's menu opened under its row, past the screen's foot, with only Open
     in sight). The phone's menu hangs from its row (skribl_library.html);
     .up stands it on the row's top instead, when the screen ends below it
     and there is more room above. lib/postedui.js does the same for a posted
     row's menu, whose rules these share. */
  function flip(row, menu) {
    row.classList.remove('up');
    var q = menu && menu.getBoundingClientRect(), r = row.getBoundingClientRect();
    if (q && q.height && q.bottom > global.innerHeight - 8 && r.top > global.innerHeight - r.bottom) row.classList.add('up');
  }
  /* A ROW IN A LIST THAT SCROLLS (the editors' sheet) FLOATS ITS MENU over
     the list, under its ⋯, or the list's own edge would cut it off. Fixed,
     so its box is the nearest transformed ancestor's (the sheet's), or the
     screen's; and above the ⋯ when the screen ends first. It shuts when the
     list scrolls under it. */
  function place(row) {
    if (!row._float) return;
    var acts = row.querySelector('.draft-acts');
    var more = row.querySelector('.draft-more').getBoundingClientRect(), rr = row.getBoundingClientRect();
    var cb = row.parentElement;
    while (cb && cb !== doc.body && global.getComputedStyle(cb).transform === 'none') cb = cb.parentElement;
    var o = { x: 0, y: 0 };
    if (cb && cb !== doc.body) { var b = cb.getBoundingClientRect(); o = { x: b.left + cb.clientLeft, y: b.top + cb.clientTop }; }
    var top = more.bottom - 4;
    if (top + acts.offsetHeight > global.innerHeight - 8) top = more.top + 4 - acts.offsetHeight;
    acts.style.left = (rr.right - 8 - acts.offsetWidth - o.x) + 'px';
    acts.style.top = (top - o.y) + 'px';
  }
  if (doc) {
    doc.addEventListener('pointerdown', function (e) {
      if (openRow && !openRow.contains(e.target)) rowMenu(null);
    }, true);
    doc.addEventListener('scroll', function (e) {
      if (openRow && openRow._float && e.target !== doc && e.target.contains && e.target.contains(openRow)) rowMenu(null);
    }, true);
    global.addEventListener('resize', function () { if (openRow && openRow._float) rowMenu(null); });
    doc.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape' || !openRow || !openRow.contains(e.target)) return;
      e.stopPropagation();
      var row = openRow;
      rowMenu(null);
      row.querySelector('.draft-more').focus();
    }, true);
  }

  /* SAVE A .SKRIBL FILE without opening the draft (D3): the file the editor's
     Save as a file makes, which is what a draft holds. A Flip draft keeps an
     in-between page as its recipe, which only Flip can draw, so a Flip draft
     holding one says so rather than write a file nothing else could read. */
  function saveFile(it) {
    return backend.load(it.id).then(function (rec) {
      var data = rec && rec.payload;
      if (!data || typeof data !== 'object') throw new Error('Couldn’t read that draft.');
      if ((data.frames || []).some(function (f) { return f && f.gen; })) {
        throw new Error('Only Flip can save this one as a file: open it there.');
      }
      var title = data.title || rec.title || it.title || 'Untitled Skribl';
      var file = Object.assign({}, data, { title: title });
      delete file.post;   // words typed for a post are not the drawing's to hand round
      // A plain download, not JSON, as the editors' own (iPhone Safari named
      // a JSON blob "name.skribl.json" and showed it instead of saving it).
      var blob = new Blob([JSON.stringify(file)], { type: 'application/octet-stream' });
      var a = doc.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = global.SkriblName ? global.SkriblName.filename(title) : 'skribl.skribl';
      doc.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
      return true;
    });
  }

  function rowEnd(row, it, how) {
    var title = shownTitle(it.title);
    var flip = it.kind === 'flip';
    row.classList.add('has-more');
    if (how.float) row._float = true;
    var more = el('button', 'draft-more');
    more.type = 'button';
    more.setAttribute('aria-expanded', 'false');
    more.setAttribute('aria-label', 'More for ' + title);
    more.innerHTML = DOTS;
    more.addEventListener('click', function () { rowMenu(row.classList.contains('more-open') ? null : row); });
    var acts = el('span', 'draft-acts');
    // Open is said in the phone's menu; on a desk the card itself opens it.
    var go = el(how.href ? 'a' : 'button', 'draft-act draft-go');
    if (how.href) go.href = how.href;
    else { go.type = 'button'; go.addEventListener('click', function () { rowMenu(null); how.open(); }); }
    go.innerHTML = (flip ? BOOK : NIB) + '<span class="draft-lbl">Open in ' + (flip ? 'Flip' : 'Pad') + '</span>';
    var file = el('button', 'draft-act draft-file');
    file.type = 'button';
    file.setAttribute('aria-label', 'Save ' + title + ' as a .skribl file');
    file.innerHTML = ico(DOWN) + '<span class="draft-lbl">Save<span class="draft-long"> a .skribl</span> file</span>';
    var meta = how.meta || null, metaText = meta ? meta.textContent : '', sayT = null;
    if (meta) meta.setAttribute('aria-live', 'polite');
    function say(words) {
      if (!meta) return;
      clearTimeout(sayT);
      meta.classList.remove('asks');
      meta.textContent = words;
      sayT = setTimeout(function () { meta.textContent = metaText; }, 8000);
    }
    file.addEventListener('click', function () {
      file.disabled = true;
      saveFile(it).then(function () { file.disabled = false; rowMenu(null); },
        function (e) { file.disabled = false; rowMenu(null); say(e.message); });
    });
    var del = el('button', 'draft-act draft-del');
    del.type = 'button';
    del.setAttribute('aria-label', 'Delete ' + title);
    del.innerHTML = ico(BIN_D) + '<span class="draft-lbl">Delete</span>';
    var word = del.querySelector('.draft-lbl');
    /* ASKED ONCE, AND IT HOLDS UNTIL THE PERSON LEAVES IT (the rule the
       posted rows' Delete and the editors' New Skribl follow): focus leaving
       it, a tap anywhere else, or a 20 s safety net puts it back.
       AND THE ARM NEVER MOVES (the v317 bin rule). In the phone's menu the
       button is the menu's width, so its word becomes the question; on a
       desk a longer word would push Save file aside, under the next click, so
       the button keeps its word and its box and turns red, and the row's
       second line asks. */
    var armed = false, armT = null;
    function outside(e) { if (!del.contains(e.target)) disarm(); }
    function disarm() {
      if (!armed) return;
      armed = false;
      clearTimeout(armT);
      doc.removeEventListener('pointerdown', outside, true);
      del.classList.remove('armed');
      word.textContent = 'Delete';
      del.setAttribute('aria-label', 'Delete ' + title);
      if (meta && meta.classList.contains('asks')) { meta.classList.remove('asks'); meta.textContent = metaText; }
    }
    if (how.disarmers) how.disarmers.push(disarm);
    del.addEventListener('focusout', disarm);
    del.addEventListener('click', function () {
      if (!armed) {
        if (how.disarmers) how.disarmers.forEach(function (d) { if (d !== disarm) d(); });
        armed = true;
        del.classList.add('armed');
        del.setAttribute('aria-label', 'Tap again to delete ' + title);
        if (row.classList.contains('more-open') || !meta) {
          word.textContent = 'Tap again to delete';
          speak('Tap again to delete ' + title);
        } else {
          clearTimeout(sayT);
          meta.classList.add('asks');
          meta.textContent = 'Tap Delete again to delete it';   // a live region: said as shown
        }
        armT = setTimeout(disarm, 20000);
        doc.addEventListener('pointerdown', outside, true);
        return;
      }
      disarm();
      // Asked first: the caller reads where focus is, and a disabled button drops it.
      var done = how.remove();
      del.disabled = true;
      Promise.resolve(done).then(function (ok) { if (ok === false) del.disabled = false; },
        function (e) { del.disabled = false; say(e.message); });
    });
    acts.appendChild(go);
    acts.appendChild(file);
    acts.appendChild(del);
    row.appendChild(more);
    row.appendChild(acts);
    return acts;
  }

  /* WHAT A FILE MUST BE BEFORE AN EDITOR OPENS IT OVER A DRAWING (the developer
     audit of Dec 24, its first, ninth and tenth; tried here the same day: a
     line drawn and kept, then Open a file on {"name":"settings","version":1},
     and the Pad said "Opened your file" over an empty canvas, its kept copy
     gone with it). Each editor asked the file for a marker (a version, a list
     called frames) and took the rest on trust: what was missing became an
     empty drawing, and the drawing that was there made way for it.

     fileKind(d) says what a parsed file IS, and changes nothing:
       'pad'    a drawing: it says so (playbackMode 'replay') and is one page,
                or it is the Pad's first kind of file, the drawing at the top
                with no pages;
       'flip'   a flip: it says so, or it has more than one page, whatever
                it says (what app.js normalizeSkribl takes two pages that do
                not say for; the Pad opened such a file as its first page
                alone and dropped the rest, and two pages that call
                themselves a drawing would be nobody's to open: in Flip every
                page of them is there);
       'either' one page that does not say: each editor opens it, as it did;
       null     not a drawing's file. Every page must be one an editor knows:
                the pages of today (strokeGroups), Flip's first (strokes), a
                long drawing's packed page, a recipe for a page in between,
                or a page that holds only what lies under the lines (a
                painted ground, a photo, a song), every point of it a point.
                A page with no drawing in it at all is still a page: it
                says so with an empty list, and is not the same as no list.
     NEVER A REAL FILE REFUSED: the rule asks for something a drawing holds,
     and takes every kind either editor has written or its reader takes
     (app.js normalizeSkribl, flip.js healFrame); it is not a schema.
     The same rule for both editors, here, where neither is the other's. */
  function holds(o) {   // what lies under the lines, with or without any
    return typeof o.baseSnapshot === 'string' || (!!o.photo && typeof o.photo === 'object') ||
      (!!o.music && typeof o.music === 'object');
  }
  // A LINE IS MADE OF POINTS, EVERY ONE: a hole in one stopped the page as it was painted, past the moment it could be refused,
  // and Flip kept the file's copy and never opened again (Dec 26).
  function points(l) { return !Array.isArray(l) || l.every(function (p) { return !!p && typeof p === 'object'; }); }
  function isPage(f) {
    return !!f && typeof f === 'object' && !Array.isArray(f) && points(f.strokes) &&
      (Array.isArray(f.strokeGroups) || Array.isArray(f.strokes) ||
       (!!f.packed && typeof f.packed === 'object') || (!!f.gen && typeof f.gen === 'object') || holds(f));
  }
  function fileKind(d) {
    if (!d || typeof d !== 'object' || Array.isArray(d)) return null;
    if (Array.isArray(d.frames) && d.frames.length) {
      if (!d.frames.every(isPage)) return null;
      if (d.playbackMode === 'flip' || d.frames.length > 1) return 'flip';
      return d.playbackMode === 'replay' ? 'pad' : 'either';
    }
    if (Array.isArray(d.strokes) && points(d.strokes) && (d.strokeGroups == null || Array.isArray(d.strokeGroups))) return 'pad';
    // ...or the first kind with nothing drawn over its photo, its song or
    // its painted ground: it says it is a drawing's (a version) and holds one.
    if (d.strokes == null && (d.version != null || d.schemaVersion != null) && holds(d)) return 'pad';
    return null;
  }

  global.SkriblSavedDrafts = {
    /* opts: {kind, serialize(), load(obj), hasContent(), busy() -> media still
              being read, thumbnail() -> canvas, otherUrl() -> the other
              editor's menu link, toast(msg)} */
    init: function (o) {
      opts = o;
      var saveBtn = doc.getElementById('saveCloudDraftItem');
      var openBtn = doc.getElementById('openCloudDraftItem');
      if (saveBtn) saveBtn.addEventListener('click', function () { if (opts.closeMenu) opts.closeMenu(); saveAsking(); });
      if (openBtn) openBtn.addEventListener('click', function () { if (opts.closeMenu) opts.closeMenu(); show(openBtn); });
      openFromUrl();
      return this;
    },
    save: save,
    saveAsking: saveAsking,   // the menu's Save: asks for a name the first time
    open: show,
    close: hide,
    /* New Skribl: whatever is drawn next is a new draft, not the old one. */
    // forget() hands back the draft it let go of, so an Undo can resume() it
    // and the next Save updates that draft instead of making a copy (v317).
    // `laid`: a document has just been laid in, over what this lets go of (the Pad's load; park, below, came before it).
    // It is not what an Undo asks back: New's own Undo lays its drawing in so, and then asks for what New let go of.
    forget: function (laid) {
      var was = opts ? cur.id : null;
      if (opts) {
        if (!laid) park();
        if (was || !laid) { cur.owed = owed(); forgot[was || ''] = cur; }
        if (selfKeeps()) owed(false);
        cur = { id: null };
        held(null);
      }
      return was;
    },
    resume: function (id) {
      if (!opts) return;
      cur = forgot[id || ''] || { id: id || null };
      unpark(cur);
      held(cur.id);
      if (cur.only) selfMark(true);   // (its save may have landed since)
      if (cur.owed && selfKeeps()) owed(true);
    },
    park: park,   // before a document is laid in over the canvas (the Pad's load)
    /* What a parsed file is, before an editor opens it: 'pad', 'flip',
       'either' or null (fileKind, above). */
    fileKind: fileKind,
    /* SAVED MEANS SAVED IN THE STUDIO: the Pad asks as Done says Saved. */
    keepSelf: keepSelf,
    /* ...and something of the piece has no Done to say it (words typed on its back): owed from now, so a page put away in the middle
       sends it the next time it opens, and New sets it aside (park). */
    owe: function () { if (selfKeeps()) owed(true); },
    keeping: function () { return keepRun; },
    current: function () { return opts ? cur.id : null; },
    unchanged: unchanged,
    base: function () { return opts && cur.id ? cur.base : null; },
    arriving: function () { return arrived; },
    /* The draft a host's Release opened, while it is still the one on the
       canvas: what its Post as art names, so the host lets it go with the post. */
    releasing: function () { return opts && releasingId && cur.id === releasingId && !late() && !(opts.unposted && opts.unposted()) ? releasingId : null; },
    where: function () { return backend.where; },
    /* For a page that lists drafts without editing one (the Library's Drafts
       tab, v317): the same storage the sheet reads, so the two cannot differ. */
    list: function () { return backend.list(); },
    // The Library shows the same note the sheet does (lib/draftstore.js's shelf).
    stalled: function () { return stalled() ? STALLED : ''; },
    remove: function (id) { return backend.remove(id); },
    /* A drawing this tab is NOT holding becomes a new draft as it is: another
       tab's autosave, kept for later (lib/othertab.js). No thumbnail: there is
       no canvas showing it to take one from. Resolves true once it is kept. */
    keep: function (kind, title, payload) {
      return backend.save(null, { kind: kind, title: title || 'Untitled Skribl', payload: payload, thumbnail: null })
        .then(function () { return true; });
    },
    /* The drawing on screen becomes a new draft, made as Save draft makes one
       (its name, its picture, its media), never written over the draft it was
       opened from: "Open it" keeps it before another tab's drawing opens in
       its place (lib/othertab.js, D2). Resolves true once it is kept; false
       while media is still being read, and the drawing is kept another way. */
    keepShown: function () {
      if (!opts || late()) return Promise.resolve(false);   // (not without what has not come back: it waits whole instead)
      var payload, c = cur, k = '';
      try { payload = opts.serialize(); if (selfKeeps()) k = pieceKey(payload); } catch (e) { return Promise.resolve(false); }
      var title = (global.SkriblName && global.SkriblName.get()) || 'Untitled Skribl';
      return backend.save(null, { kind: opts.kind, title: title, payload: payload, thumbnail: thumbFrom(opts.thumbnail && opts.thumbnail()) })
        .then(function () { filed(true); settled(c, k); return true; });
    },
    rowEnd: rowEnd,
    saveFile: saveFile,
    ago: ago
  };
})(window);
