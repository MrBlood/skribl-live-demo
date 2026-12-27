/* THE WRAPPING PAPER'S BYTES, KEPT ONCE, for both editors (Dec 26). The Pad's own
 * from Dec 25 (the developer audit's fifth), moved here whole from editor_draft.js
 * as Flip was given the same: a keeper each, one rule.
 *
 *   var paper = SkriblWrapBytes.keeper({
 *     base     where its bytes are kept: 'pad:wrap', 'flip:wrap' (lib/othertab.js bytes(), `loose`)
 *     bytes    () -> that keeper, or null where this page keeps nothing (a post's box, the player)
 *     changed  () how it stands has changed (state(), below): the pill
 *     name     () a key has just landed: a save, to name it
 *     sweep    () something has been let go
 *     note     () this page holds what no copy names yet
 *     asked    () a paper's bytes are being asked for
 *     back     () ...and they are back
 *     missed   (none) ...or they are not; `none`: the store has answered that it has none
 *   });
 *   paper.say()     what a copy says of the paper as it stands: { paper, id } or { paper, to }, or null
 *   paper.store()   at every save and every change: its bytes set out, if they are not the ones kept or on their way
 *   paper.bring(w)  a copy's own { paper, id, to } laid back, and its bytes asked for
 *   paper.seek()    asked for again; paper.seeking(), the asking that is out; paper.owed(), still waiting for them
 *   paper.forget()  another document is on the canvas
 *   paper.state()   'none' | 'saving' | 'durable' | 'failed', as a photo's
 *   paper.ids()     the keys it holds, written yet or not (kept(), the one that has landed; writing(), one is on its way)
 *   paper.there()   whether what is kept is in the store still, a list of promises (what is gone is written again)
 *   SkriblWrapBytes.whole(lite, json)   a quick record's paper with the store's bytes
 *
 * THE WRAP IS THE DRAWING'S TOO (Dec 21). The moment shown before Play and the
 * wrapping paper ride in the quick record, and what a paper weighs (a new one's
 * picture and recording, its tune) goes to IndexedDB beside the photo. Read back,
 * it is laid on the paper it was left out of (lib/wrappaper.js merge), and until
 * it is, that module says the paper as it was kept, so a save in between writes
 * the same.
 *
 * ITS BYTES HAVE A KEY OF THEIR OWN, AND THE KEY FOLLOWS THE BYTES. What a paper
 * weighs is what is left out of the quick record (`paper.left` says how much:
 * lib/wrappaper.js keep({ media: false })); how see-through it is, how it comes
 * off and what it does before Play ride IN the quick record. The first build
 * made a key for every change of the whole text. So a slider moved was megabytes
 * written again under a new name (eleven papers in the store after ten touches);
 * and the copy named the new key before anything was under it, so a write that
 * failed, or a page that went first, left a copy that led to nothing while the
 * paper it had kept lay unnamed, for the sweep.
 * Now A KEY IS MADE ONLY FOR BYTES THAT HAVE CHANGED (one for each try at writing
 * them: a write that failed is tried again under a new one, and what the failed
 * one may have left is nobody's), and THE COPY NAMES A KEY ONLY ONCE ITS BYTES
 * HAVE LANDED. Until a new paper's have, the copy goes on naming the last that
 * did, with the paper as it was kept then (kept.lite); when they land a save
 * names them, and only then is the one before nobody's. The bytes set out as
 * soon as the paper changes, so by the save that follows they have usually
 * landed. A write that fails leaves the last good paper named, the pill says so
 * as it does of a photo's, and it is tried again at every change and every save.
 * Read back, the settings are the quick record's and the bytes the store's. */
(function (global) {
  'use strict';
  function why(e) { return e ? ((e.name || 'Error') + (e.message ? ': ' + e.message : '')) : 'unknown'; }
  /* THE SAME TUNE IS THE SAME BYTES, whichever object says it: laid back (Undo clear, New's Undo, a draft), a tune is made
     again from what was kept (lib/wrappaper.js tuneOf). Asked by the object, the paper that was kept was taken for another,
     written under a new key, and the copy named that one: with a store that took nothing it was lost (the cold read of Dec
     27, its fourth). */
  function alike(a, b) {
    if (a === b) return true;
    if (!a || !b) return false;
    var ks = Object.keys(a);
    return ks.length === Object.keys(b).length && ks.every(function (k) {
      return a[k] === b[k] || (typeof a[k] === 'object' && JSON.stringify(a[k]) === JSON.stringify(b[k]));
    });
  }
  function same(a, b) {
    return !!a && !!b && a.picture === b.picture && a.thumb === b.thumb && a.drawing === b.drawing && alike(a.tune, b.tune);
  }
  /* THE QUICK RECORD'S SETTINGS, THE STORE'S BYTES. The record in the store is
     the paper whole as it stood when its bytes were written; how it is set may
     have changed since without a new write (above). So a paper laid back, or
     filed with a drawing kept for later, is the quick record with the store's
     picture, recording and tune. Null when the stored text will not read. */
  function whole(lite, json) {
    var full = null;
    try { full = json ? JSON.parse(json) : null; } catch (e) { full = null; }
    if (!full || !lite) return null;
    var out = Object.assign({}, lite);
    delete out.left;
    if (full.fresh) out.fresh = full.fresh;
    if (full.tune) out.tune = full.tune;
    return out;
  }

  function keeper(cfg) {
    var kept = null;       // { id, sig, lite }: the paper whose bytes are in the store, and what a copy says of it
                           // (id null: under the old one key, where a copy with no key finds it)
    var put = null;        // { id, sig, lite, quiet }: one on its way there
    var state = 'none';
    var owed = null;       // { gen, id, to, lite }: a paper restored and still waiting for its bytes (the wrap as it stood then)
    var asking = null;     // the read that is looking for them: Save draft waits for it
    /* lib/wrappaper.js ITSELF DID NOT COME (a weak signal): there is no paper on the sheet to ask, and a copy that said none
       lost the drawing its own at the first save, which a visit makes by itself (Dec 27; so since there were papers). What
       the copy said is said again as it was, until another document is on the canvas (forget). */
    var mute = null;
    function W() { return global.SkriblWrapPaper; }
    function S() { return global.SkriblDraftStore; }
    function key(id) { return cfg.bytes().key(cfg.base, id); }

    // What the paper weighs, as it stands: the same while its bytes are the same.
    function sig() {
      var p = W() ? W().keep() : null, f = p && p.fresh;
      return p ? { picture: (f && f.picture) || null, thumb: (f && f.thumb) || null, drawing: (f && f.drawing) || null, tune: p.tune || null } : null;
    }
    function isOwed() { return !!(owed && W() && W().gen() === owed.gen); }

    /* A PAPER IS ONE DOCUMENT'S. A draft, a file or Undo's snapshot opened brings
       its own wrap whole; what was kept for the drawing that made way is not the
       new one's to name while its own bytes are on their way (it would come back
       wrapped in the other drawing's paper). Unless it is the very same paper. */
    function forget() {
      mute = null;
      if (kept && same(kept.sig, sig())) {
        if (put && !same(put.sig, kept.sig)) put = null;   // a write still out was another paper's
        return;
      }
      kept = put = owed = null;
      state = 'none';
      cfg.sweep();
    }

    function say() {
      if (!W()) return mute;
      var paper = W() ? W().keep({ media: false }) : null, id = null, to = null;
      if (paper && paper.left && isOwed()) { id = owed.id; to = owed.to; }   // as it was kept: the key the copy named, or none (by a page that cannot ask for it, too)
      else if (paper && paper.left && cfg.bytes()) {
        if (kept && same(kept.sig, sig())) id = kept.id;         // its bytes are there; how it is set rides here
        else if (kept && !kept.away) { paper = kept.lite; id = kept.id; }   // another's have not landed: the one that is kept, as it was kept
        /* ...else a first paper, its bytes not landed yet: the copy says the key
           they are GOING TO (`to`), and names it (`id`) once they have. A paper has
           no name: a copy that said no key at all was found its paper by two
           lengths, among the papers kept, the newest first, and two gift tunes of
           one length are two papers of one length (Dec 25, the third cold read).
           Only the version before, put back, writes a paper with no key now. */
        else if (put && same(put.sig, sig())) to = put.id;
      }
      if (!paper) return null;
      var out = { paper: paper };
      if (id) out.id = id; else if (to) out.to = to;
      return out;
    }

    // `again`: the same bytes under the same key once more (there() found them gone).
    function store(again) {
      if (!S() || !W() || !cfg.bytes() || isOwed()) return;
      var text = W().whole();
      /* NO PAPER WITH BYTES ON THE SHEET (a ready-made one, or none). The paper
         that is kept is not forgotten for that: the person may tap back to it,
         and its bytes are there. It is put AWAY (no copy says it; this page goes
         on holding it, and it goes when the page does or when another paper's
         bytes land). Forgotten at the tap, it was let go, and megabytes were
         written afresh under another key at the tap back (Dec 25, the third cold
         read's fourth, the same slip). A write still out is nobody's. */
      if (!text) {
        if (kept) kept.away = true;
        if (put || state !== 'none') {
          put = null; state = 'none';
          cfg.sweep(); cfg.changed();
        }
        return;
      }
      var is = sig();
      if (put && same(put.sig, is)) return;   // on its way
      var had = !!(kept && same(kept.sig, is));
      if (had) kept.away = false;
      // One from the old one key (bring) is given a key of its own behind everything, as a photo is.
      var own = had && !kept.id;
      if (own && Date.now() < kept.ownAt) return;
      // (Found gone, and the write that would have put it back refused: not "kept" until one lands.)
      if (had && !own && !again && !kept.missing) {
        /* BACK TO THE PAPER THAT IS KEPT, WITH ANOTHER'S WRITE STILL OUT (tapping
           between papers on a slow store): that write is nobody's when it lands.
           Left standing, it became "the kept paper" as it landed: the copy named
           a paper that was not on the sheet, and the one on the sheet was let go. */
        if (put) { put = null; cfg.sweep(); }
        if (state !== 'durable') { state = 'durable'; cfg.changed(); }
        return;
      }
      var mine = put = { id: (had && !own) ? kept.id : cfg.bytes().mint(), sig: is, lite: W().keep({ media: false }), quiet: own };
      if (!own) state = 'saving';   // (its bytes are kept already, where they were: the pill says nothing of it)
      S().put(key(mine.id), { json: text }).then(function () {
        if (put !== mine) return;      // another paper since: this one is nobody's, and the sweep's
        put = null; kept = mine; state = 'durable';
        cfg.changed();
        cfg.name();                    // the copy names it now; then the one before is nobody's
        cfg.sweep();
      }, function (e) {
        if (put !== mine) return;
        put = null;
        if (kept && kept.id === mine.id) kept.missing = true;   // written again because it was gone: still gone
        if (!mine.quiet) state = 'failed';   // the copy goes on naming the one that is kept; the next save tries again
        cfg.changed();
        console.error('[skribl] the wrapping paper: store write failed: ' + why(e));
      });
    }

    function bring(w) {
      var lite = w && w.paper;
      kept = put = owed = null;
      state = 'none';
      mute = !W() && lite ? Object.assign({ paper: lite }, w.id ? { id: w.id } : w.to ? { to: w.to } : null) : null;
      if (mute) setTimeout(function () { cfg.missed(false); });
      if (!W()) return;
      W().restore(lite);
      if (!lite || !lite.left) return;
      owed = { gen: W().gen(), id: w.id || null, to: (!w.id && w.to) || null, lite: lite };   // `to`: written before its bytes had landed (say)
      if (!S() || !cfg.bytes()) return;   // a page that cannot ask goes on saying what the copy said
      cfg.asked();
      seek();
    }

    function seek() {
      if (!owed || !S() || !cfg.bytes()) return;
      var gen = owed.gen, id = owed.id, to = owed.to, lite = owed.lite;
      /* Laid back as whole() makes it. merge() takes it only if those are the
         bytes the quick record left out (their lengths), and only if the wrap
         has not been changed since it was read. */
      function lay(rec) {
        var w = whole(lite, rec && rec.json);
        return !!w && W().merge(lite, w, gen);
      }
      function laid(from) {
        owed = null;
        state = 'durable';
        kept = { id: from || null, sig: sig(), lite: W().keep({ media: false }), ownAt: Date.now() + 3000 };
        cfg.back();
        // Found under a key the copy did not name: nothing names it yet, so this page says at once that it holds it,
        // and the copy names it from the save that follows.
        if (from && from !== id) { cfg.note(); cfg.name(); }
        if (!from) setTimeout(function () { store(); }, 3100);  // from the old one key: a key of its own, behind everything
        cfg.changed();
        return true;
      }
      /* A PAPER NAMED WITH NO KEY has no name to be found by. It is a copy's from
         before the keys (under the old one key, or where that key's bytes were
         moved to); or one the version before, put back, wrote again without the
         key it did not know of; or this code's own, a first paper whose bytes
         had not landed as the copy was written. The last two are among the
         papers kept, and stay there: no paper is taken while a copy names one so
         (lib/othertab.js, `loose`). Up to eight places are tried, the likeliest
         first, and the one whose bytes are the ones left out is it, by their
         lengths (bytes().places; lib/wrappaper.js merge). */
      var no = null;   // one of them would not be read: then it is not "none of these"
      var found = (id || to)
        ? S().get(key(id || to)).then(function (rec) { return lay(rec) && laid(id || to); })
        : (cfg.places ? cfg.places() : cfg.bytes().places(cfg.base)).then(function (list) {
            return list.reduce(function (sofar, place) {
              return sofar.then(function (ok) {
                return ok || (place.rec ? Promise.resolve(place.rec) : S().get(place.key)).then(function (rec) { return lay(rec) && laid(place.id); },
                                                                                               function (e) { no = e; return false; });
              });
            }, Promise.resolve(false)).then(function (ok) { if (!ok && no) throw no; return ok; });
          });
      /* A PAPER THAT DOES NOT COME BACK IS SAID (Dec 25; the third cold read: the
         pill said Saved and the sheet showed no paper, and a draft opened over it
         or New then Undo then dropped it for good). Amber, as for bytes that are
         not kept, and asked for again. */
      var none = false;
      var mine = asking = found.then(function (ok) { if (!ok) none = true; },
                                     function (e) { console.error('[skribl] the wrapping paper: could not be read: ' + why(e)); })
        .then(function () {
          if (asking !== mine) return;
          asking = null;
          if (isOwed()) cfg.missed(none);
        });
    }

    /* Is what is kept in the store still (lib/othertab.js bytes().has, whose
       "could not ask" is never "not there")? What is not is written again at
       once: a page that goes makes no next save. */
    function there() {
      var was = kept;
      if (!was || !was.id || state !== 'durable' || put || !cfg.bytes()) return [];
      return [cfg.bytes().has(cfg.base, was.id).then(function (is) { if (!is && kept === was && !put) store(true); })];
    }

    return { say: say, store: store, bring: bring, seek: seek, forget: forget, there: there, owed: function () { return !!mute || isOwed(); },
             state: function () { return state; }, seeking: function () { return asking; },
             kept: function () { return (kept && kept.id) || null; }, writing: function () { return !!put; },
             ids: function () { return [kept && kept.id, put && put.id, owed && owed.id, mute && (mute.id || mute.to)].filter(Boolean); } };
  }

  global.SkriblWrapBytes = { keeper: keeper, whole: whole };
})(window);
