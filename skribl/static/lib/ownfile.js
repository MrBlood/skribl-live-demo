/* ONE FILE OF A DRAWING'S, KEPT ONCE (Dec 26; Flip's photo and its song).
 *
 * Flip wrote its whole drawing to this browser's store at every save, its photo
 * inside it as text: 5.2 MB for one line drawn over a 3.9 MB photo, 26 MB for
 * five. And there was one place for all of it, whatever the tab and whatever the
 * drawing, so New pressed before a phone had handed the photo back sent the flip
 * to the Studio without it. So a file is given a key of its own as the drawing
 * takes it, its bytes go to the store once, under it, and the drawing's own copy
 * names it. (The Pad's have been kept so since Dec 25: editor_draft.js, whose
 * picks are another matter; the rule for the keys is one, lib/othertab.js bytes().)
 *
 *   var photo = SkriblOwnFile.keeper({
 *     base     where its bytes are kept: 'flip:photo'
 *     what     'photo', for the console
 *     bytes    () -> lib/othertab.js's keeper, or null where this page keeps nothing
 *     changed  () how it stands has changed (state(), below): the pill
 *     name     () a save, to name a key that has just landed
 *   });
 *   photo.hold(of, name, make, was)   at every save: what the page holds now. `of`, what tells one file from another
 *                                     (its text), or null for none; `make(again)`, its Blob (`again`: a second
 *                                     time of asking); `was`, { id }, the record it was picked for (below). A file already kept, or on its way, is left alone.
 *   photo.back(of, name, make, id)    the store has given these back, from under `id` (null: from before there were keys)
 *   photo.id()                        what a copy names it by, or null
 *   photo.state()                     'none' | 'saving' | 'durable' | 'failed'
 *   photo.file()                      the file as it is kept, for New to put away; photo.again(it), for its Undo
 *   photo.ids()                       every key this page holds for it, written yet or not; photo.ids(it), for one put away
 *   photo.there()                     is it in the store still? A list of promises: what is gone is written again
 *
 * WHAT IS UNDER AN ID NEVER CHANGES: another file is another id. NOTHING HERE
 * DELETES: what no copy names and no page holds is the sweep's to take.
 *
 * A FILE PICKED FOR THE DRAWING'S OWN RECORD (`was`: the store would not give it
 * back, and the person added it again) GOES ON BEING NAMED AS THE RECORD NAMED IT
 * UNTIL ITS OWN BYTES HAVE LANDED. Named by its new key at once, a write that did
 * not land left a copy that led to nothing, and the bytes that were kept, nobody's.
 * One from before there were keys the same: it is found by its name until then. */
(function (global) {
  'use strict';
  var WAIT = 12000;   // a write that has not settled by then is taken for lost, and the next save tries again (WebKit on a phone can hang one for good)
  function why(e) { return e ? ((e.name || 'Error') + (e.message ? ': ' + e.message : '')) : 'unknown'; }

  function keeper(cfg) {
    var file = null;   // { of, name, make, id, was, state, n }
    function put(mine) {
      var b = cfg.bytes(), n = mine.n = (mine.n || 0) + 1, blob = b && mine.make(n > 1);
      function end(state, e) {
        if (mine.n !== n || mine.state !== 'saving') return;   // given up already
        clearTimeout(timer);
        mine.state = state;                                    // (said of one New has put away too: its Undo may bring it back)
        if (e) console.error('[skribl] ' + cfg.what + ' bytes: ' + e);
        /* ITS OWN BYTES ARE IN: from here it goes by its own key, one New has put away too (the cold read of Dec 27, its
           third: asked of the file on the page alone, a photo that landed between New and its Undo went by the key of the
           one it was picked for from then on, and the bytes just added were nobody's). */
        var was = state === 'durable' && mine.was;
        if (state === 'durable') { mine.quiet = false; mine.was = null; }
        if (file !== mine) return;                             // another file since, or put away
        if (was) cfg.name();
        cfg.changed();
      }
      var timer = 0;
      mine.state = 'saving';
      if (!blob) { end('failed', 'none to be had'); return; }
      if (!mine.id) mine.id = b.mint();
      timer = setTimeout(function () { end('failed', 'store write did not settle in ' + WAIT + 'ms'); }, WAIT);
      global.SkriblDraftStore.put(b.key(cfg.base, mine.id), { blob: blob, name: mine.name, type: blob.type, savedAt: Date.now() })
        .then(function () { end('durable'); }, function (e) { end('failed', 'store write failed: ' + why(e)); });
    }
    function hold(of, name, make, was) {
      if (!cfg.bytes()) return;
      if (!of) { file = null; return; }
      if (!file || file.of !== of) {
        file = { of: of, name: name, make: make, id: null, was: was || null, state: 'none' };
      } else file.make = make;
      if (file.quiet && Date.now() < file.ownAt) return;
      if (file.state === 'none' || file.state === 'failed') put(file);
    }
    function back(of, name, make, id) {
      file = { of: of, name: name, make: make, id: id || null, was: id ? null : { id: null }, state: id ? 'durable' : 'none', quiet: !id, ownAt: Date.now() + 3000 };
      // From before there were keys: one of its own, behind everything, and quietly (its bytes are kept, where they were).
      if (!id) setTimeout(cfg.name, 3100);
    }
    function there() {
      var mine = file, b = cfg.bytes();
      if (!b || !mine || !mine.id || mine.state !== 'durable') return [];
      return [b.has(cfg.base, mine.id).then(function (is) { if (!is && file === mine && mine.state === 'durable') put(mine); })];
    }
    return { hold: hold, back: back, there: there,
             id: function () { return file ? (file.was ? file.was.id : file.id) : null; },
             state: function () { return file ? (file.quiet ? 'durable' : file.state) : 'none'; },
             file: function () { return file; }, again: function (it) { file = it; },
             ids: function (it) {
               var f = it === undefined ? file : it;
               return f ? [f.id, f.was && f.was.id].filter(Boolean) : [];
             } };
  }

  global.SkriblOwnFile = { keeper: keeper };
})(window);
