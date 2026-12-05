/* WRAPPING PAPER (Wrap, step 2; DECISIONS.md, "Wrap, mocked", answer 2), one
 * module for both editors.
 *
 * The artist wraps the drawing in paper: what shows before Play is the paper
 * over the drawing (or over its wrapped moment, or page), as see-through as
 * they say (0% solid, the exact slider on the Post sheet). The paper is
 * stretched to the drawing's shape. It is never part of the replay, the
 * drawing's own pictures of itself or its file: it lies over the drawing and
 * leaves.
 *
 *   choose(name)     a ready-made paper (READY: Confetti, Stars, Plaid,
 *                    Blooby stars, Hearts, Kraft with string; the server's
 *                    READY_PAPERS, skribl/wrapping.py, is the same list),
 *                    by name; resolves once its picture is there
 *   restore(p, src)  a wrap's paper as stored ({ see, ready }), its picture
 *                    from `src` when it is not a ready-made one (Wrap it
 *                    again: the post's own paper, /s/<id>/paper), and its
 *                    recording from `src`.json when it draws itself
 *   none()           no paper, and so none of its see-through, its way off
 *                    or its drawing itself: the next paper starts solid,
 *                    still, on Peel
 *   see(n)           how see-through, 0..100
 *   off(way)         how it comes off on Play (OFF: Lift, Slide, Peel,
 *                    Unwrap; step 3, answer 5): Peel until the artist picks,
 *                    so a paper carries `off` only for the other three
 *   before(way)      what it does before Play (BEFORE: Still, Draws itself;
 *                    step 3, answer 6): Still until the artist picks, so a
 *                    paper carries `before` only for Draws itself, and only
 *                    one with a recording to draw itself from (a ready-made
 *                    one's is papers/<name>.json; one kept as a picture
 *                    alone stays still)
 *   recording()      the recording one of the artist's own papers that draws
 *                    itself is posted with (`wrapPaperDrawing`; Wrap it
 *                    again's `paperDrawing`), or null
 *   on()             whether a paper is chosen and its picture is there
 *   over(canvas)     lays the paper over a canvas holding the drawing, in
 *                    place: the editors' picture of what is posted
 *   picture(w, h)    the paper alone at the drawing's shape, a data: URL
 *                    (posted as `wrapPaper`; kept beside the post)
 *   json()           the wrap's `paper` ({ see, ready?, off?, before? }), or
 *                    null: what a post carries (the server takes nothing else)
 *   keep()           the same for a draft, which also names which paper of
 *                    yours ({ see, mine }) or holds a new one whole
 *                    ({ see, fresh: { picture, thumb, drawing } })
 *   state()          { name, label, see, off, before, draws, fresh, mine }
 *                    for the sheet (draws: whether this paper can draw
 *                    itself; null while its picture is still coming)
 *
 * YOURS (answers 2 and 3): the papers the artist drew and kept, on the shelf
 * between New and Ready-made.
 *
 *   shelf()          a promise of the shelf: { fresh, mine: [{ id, thumb }],
 *                    where: 'account' | 'device' }. Signed in, the account's
 *                    (/api/papers); the device's are joined to it first, then
 *                    taken off the device. Signed out, this device's
 *                    (SkriblDraftStore, 'paper:<id>').
 *   pick(key)        'new', 'mine:<id>' or a ready-made name
 *   fresh(p)         a paper just drawn ({ picture, drawing }): New, chosen
 *   save()           keeps New with Yours; a promise of null, or the reason
 *   drawing()        the chosen paper to draw on: { drawing?, picture }
 *   remove(id)       one of yours, gone
 *
 * The ready-made papers were drawn through the real Pad with the pen
 * (skribl/static/papers/), each one shown to the owner; the last three
 * joined the shelf on Dec 3 ("I like your choices").
 */
(function () {
  'use strict';
  var me = document.currentScript && document.currentScript.src;
  var BASE = me ? me.replace(/lib\/wrappaper\.js(\?.*)?$/, 'papers/') : '/static/skribl/papers/';
  var READY = { confetti: 'Confetti', stars: 'Stars', plaid: 'Plaid',
                blooby: 'Blooby stars', hearts: 'Hearts', kraft: 'Kraft with string' };
  var OFF = { lift: 'Lift', slide: 'Slide', peel: 'Peel', unwrap: 'Unwrap' };
  var BEFORE = { still: 'Still', draws: 'Draws itself' };
  var cur = null;     // { name, img, ready: bool }
  var seeN = 0;
  var offW = 'peel';
  var beforeW = 'still';
  function offOf(p) { return p && OFF[p.off] ? p.off : 'peel'; }
  function beforeOf(p) { return p && p.before === 'draws' ? 'draws' : 'still'; }

  function load(src) {
    return new Promise(function (res) {
      var img = new Image();
      img.decoding = 'async';
      img.onload = function () { res(img); };
      img.onerror = function () { res(null); };
      img.src = src;
    });
  }
  function choose(name) {
    if (!READY[name]) return Promise.resolve(false);
    var pick = { name: name, img: null, ready: true };
    cur = pick;
    return load(BASE + name + '.webp').then(function (img) {
      if (cur !== pick) return false;
      if (!img) { cur = null; return false; }
      pick.img = img;
      return true;
    });
  }
  function restore(p, src) {
    if (!p || typeof p !== 'object') { cur = null; seeN = 0; offW = 'peel'; beforeW = 'still'; return Promise.resolve(false); }
    seeN = Math.max(0, Math.min(100, p.see | 0));
    offW = offOf(p);
    beforeW = beforeOf(p);
    if (p.ready && READY[p.ready]) return choose(p.ready);
    if (!src) { cur = null; return Promise.resolve(false); }
    var pick = { name: 'yours', img: null, ready: false, drawing: null };
    cur = pick;
    // One that draws itself was kept with its recording (skribl/papers.py).
    var rec = beforeW !== 'draws' ? null : fetch(src + '.json', { credentials: 'same-origin' })
      .then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
    return Promise.all([load(src), rec]).then(function (got) {
      if (cur !== pick) return false;
      if (!got[0]) { cur = null; return false; }
      pick.img = got[0];
      if (got[1] && typeof got[1] === 'object') pick.drawing = got[1];
      return true;
    });
  }
  function on() { return !!(cur && cur.img); }
  function over(canvas) {
    if (!on() || !canvas) return canvas;
    var c = canvas.getContext('2d');
    c.save();
    c.globalAlpha = 1 - seeN / 100;
    c.imageSmoothingQuality = 'high';
    c.drawImage(cur.img, 0, 0, canvas.width, canvas.height);
    c.restore();
    return canvas;
  }
  function picture(w, h) {
    if (!on() || !(w > 0 && h > 0)) return null;
    // Twice the drawing's size, for a crisp paper on a sharp screen, within
    // 2048px on its long side.
    var k = Math.min(2, 2048 / Math.max(w, h));
    var c = document.createElement('canvas');
    c.width = Math.max(1, Math.round(w * k));
    c.height = Math.max(1, Math.round(h * k));
    var x = c.getContext('2d');
    x.imageSmoothingQuality = 'high';
    x.drawImage(cur.img, 0, 0, c.width, c.height);
    // A JPEG: a paper is opaque, a PNG of a pattern this size can run to
    // megabytes, and the server gives back a PNG or a JPEG (not a WebP).
    return c.toDataURL('image/jpeg', 0.9);
  }
  /* WHAT IT DRAWS ITSELF FROM (Before Play), when it is not one of Skribl's
     own (theirs is papers/<name>.json): New's recording, one of Yours', or
     the post's own (Wrap it again). A paper kept as a picture alone has none,
     and stays still. */
  function recOf() {
    if (!on() || cur.ready) return null;
    var p = cur.name === 'new' ? freshP : (cur.id ? got[cur.id] : cur);
    return (p && p.drawing) || null;
  }
  function draws() { return on() && (cur.ready || !!recOf()); }
  function json() {
    if (!on()) return null;
    var p = { see: seeN };
    if (cur.ready) p.ready = cur.name;
    if (offW !== 'peel') p.off = offW;
    if (beforeW === 'draws' && draws()) p.before = 'draws';
    return p;
  }

  /* ---- YOURS ------------------------------------------------------------ */
  var CFG = window.SKRIBL_DRAFTS || {};
  var API = CFG.api ? String(CFG.api).replace(/drafts\/?$/, 'papers') : null;
  var mine = [];          // [{ id, thumb }], newest first
  var got = {};           // id -> { picture, drawing } once asked for
  var freshP = null;      // { picture, thumb, drawing }: New, not yet kept
  var where = (CFG.signedIn && API) ? 'account' : 'device';

  function heads() {
    var h = { 'Content-Type': 'application/json' };
    if (window.SKRIBL_CSRF_TOKEN) h['X-Skribl-CSRF'] = window.SKRIBL_CSRF_TOKEN;
    return h;
  }
  function said(r) {
    return r.json().then(function (d) { return (d && d.error) || ''; }, function () { return ''; })
      .then(function (e) { throw new Error(e || 'Couldn’t keep the paper. Try again.'); });
  }
  function store() { return window.SkriblDraftStore || null; }
  function localList() {
    var st = store();
    if (!st || !st.keys) return Promise.resolve([]);
    return st.keys().then(function (ks) {
      ks = ks.filter(function (k) { return typeof k === 'string' && k.indexOf('paper:') === 0; });
      return Promise.all(ks.map(function (k) { return st.get(k).catch(function () { return null; }); }));
    }).then(function (recs) {
      return recs.filter(function (r) { return r && r.id && r.picture && r.thumb; })
        .sort(function (a, b) { return (b.at || 0) - (a.at || 0); });
    }, function () { return []; });
  }
  /* A small tile for the shelf, made from the paper: a JPEG 240px wide. */
  function thumbOf(img) {
    var w = 240, h = Math.max(1, Math.round(240 * (img.naturalHeight || img.height) / (img.naturalWidth || img.width || 1)));
    var c = document.createElement('canvas');
    c.width = w; c.height = Math.min(h, 480);
    var x = c.getContext('2d');
    x.imageSmoothingQuality = 'high';
    x.drawImage(img, 0, 0, c.width, c.height);
    return c.toDataURL('image/jpeg', 0.85);
  }
  function post(rec) {
    return fetch(API, { method: 'POST', credentials: 'same-origin', headers: heads(),
      body: JSON.stringify({ picture: rec.picture, thumbnail: rec.thumb, drawing: rec.drawing || null }) })
      .then(function (r) { return r.ok ? r.json() : said(r); });
  }
  /* JOINED AT SIGN-IN (answer 3): what this device kept while signed out goes
     to the account, one at a time, each taken off the device once the
     account has it; one the account refuses (full) stays on the device. */
  function join() {
    return localList().then(function (recs) {
      return recs.reverse().reduce(function (p, rec) {
        return p.then(function () {
          return post(rec).then(function () {
            var st = store();
            return st && st.del ? st.del('paper:' + rec.id).catch(function () {}) : null;
          }, function () {});
        });
      }, Promise.resolve());
    });
  }
  function shelf() {
    var list;
    if (where === 'account') {
      list = join().then(function () {
        return fetch(API, { credentials: 'same-origin' });
      }).then(function (r) {
        if (r.status === 401) { where = 'device'; return localList(); }
        return r.ok ? r.json().then(function (d) {
          return (d.items || []).map(function (i) { return { id: i.id, thumb: i.thumbnail }; });
        }) : mine;
      }, function () { return mine; });
    } else {
      list = localList().then(function (recs) {
        recs.forEach(function (r) { got[r.id] = { picture: r.picture, drawing: r.drawing || null }; });
        return recs.map(function (r) { return { id: r.id, thumb: r.thumb }; });
      });
    }
    return list.then(function (l) {
      mine = l;
      return { fresh: freshP, mine: mine.slice(), where: where };
    });
  }
  function fetchMine(id) {
    if (got[id]) return Promise.resolve(got[id]);
    if (where !== 'account') return Promise.resolve(null);
    return fetch(API + '/' + encodeURIComponent(id), { credentials: 'same-origin' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        if (!d || !d.picture) return null;
        got[id] = { picture: d.picture, drawing: d.drawing || null };
        return got[id];
      }, function () { return null; });
  }
  function pickMine(id) {
    var pick = { name: 'mine:' + id, img: null, ready: false, id: id };
    cur = pick;
    return fetchMine(id).then(function (p) {
      if (cur !== pick) return false;
      if (!p) { cur = null; return false; }
      return load(p.picture).then(function (img) {
        if (cur !== pick) return false;
        if (!img) { cur = null; return false; }
        pick.img = img;
        return true;
      });
    });
  }
  function pickFresh() {
    if (!freshP) return Promise.resolve(false);
    var pick = { name: 'new', img: null, ready: false };
    cur = pick;
    return load(freshP.picture).then(function (img) {
      if (cur !== pick) return false;
      if (!img) { cur = null; return false; }
      pick.img = img;
      if (!freshP.thumb) freshP.thumb = thumbOf(img);
      // A JPEG, as a post's paper is: the Pad hands back a PNG, which for a
      // paper the size of a drawing can run to megabytes.
      if (/^data:image\/png/.test(freshP.picture)) {
        var c = document.createElement('canvas');
        c.width = img.naturalWidth; c.height = img.naturalHeight;
        c.getContext('2d').drawImage(img, 0, 0);
        try { freshP.picture = c.toDataURL('image/jpeg', 0.9); } catch (e) {}
      }
      return true;
    });
  }
  function pick(key) {
    if (key === 'new') return pickFresh();
    if (typeof key === 'string' && key.indexOf('mine:') === 0) return pickMine(key.slice(5));
    return choose(key);
  }
  function fresh(p) {
    if (!p || !p.picture) return Promise.resolve(false);
    freshP = { picture: p.picture, thumb: p.thumb || null, drawing: p.drawing || null };
    return pickFresh();
  }
  /* SAVE TO YOUR PAPERS: New becomes one of Yours, chosen as it was. */
  function save() {
    if (!freshP) return Promise.resolve(null);
    var rec = freshP;
    var kept = (where === 'account')
      ? post(rec).then(function (d) { return d.id; })
      : (function () {
          var st = store();
          if (!st) return Promise.reject(new Error('This browser can’t keep papers.'));
          var id = 'd' + Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
          return st.put('paper:' + id, { id: id, picture: rec.picture, thumb: rec.thumb, drawing: rec.drawing, at: Date.now() })
            .then(function () { return id; });
        }());
    return kept.then(function (id) {
      got[id] = { picture: rec.picture, drawing: rec.drawing };
      mine.unshift({ id: id, thumb: rec.thumb });
      if (freshP === rec) freshP = null;
      if (cur && cur.name === 'new') { cur.name = 'mine:' + id; cur.id = id; }
      return null;
    }, function (e) { return (e && e.message) || 'Couldn’t keep the paper. Try again.'; });
  }
  function remove(id) {
    var gone = (where === 'account')
      ? fetch(API + '/' + encodeURIComponent(id), { method: 'DELETE', credentials: 'same-origin', headers: heads() })
          .then(function (r) { if (!r.ok && r.status !== 404) return said(r); })
      : (store() ? store().del('paper:' + id) : Promise.resolve());
    return gone.then(function () {
      mine = mine.filter(function (m) { return m.id !== id; });
      delete got[id];
      if (cur && cur.id === id) cur = null;
      return null;
    }, function (e) { return (e && e.message) || 'Couldn’t delete the paper. Try again.'; });
  }
  /* THE CHOSEN PAPER TO DRAW ON: its own recording when it has one (New,
     Yours), else its picture (a ready-made one: answer 2, "a ready-made
     paper drawn on becomes a new paper of yours"). */
  function drawing() {
    if (!on()) return null;
    var p = cur.name === 'new' ? freshP : (cur.id ? got[cur.id] : null);
    return { drawing: (p && p.drawing) || cur.drawing || null, picture: p ? p.picture : cur.img.src };
  }
  function keep() {
    var p = json();
    if (!p) return null;
    if (cur.name === 'new' && freshP) p.fresh = { picture: freshP.picture, thumb: freshP.thumb, drawing: freshP.drawing };
    else if (cur.id) p.mine = cur.id;
    return p;
  }
  function restoreKept(p) {
    seeN = Math.max(0, Math.min(100, p.see | 0));
    offW = offOf(p);
    beforeW = beforeOf(p);
    if (p.fresh && p.fresh.picture) return fresh(p.fresh);
    if (typeof p.mine === 'string') return pickMine(p.mine);
    return null;
  }

  window.SkriblWrapPaper = {
    READY: READY,
    OFF: OFF,
    BEFORE: BEFORE,
    choose: choose,
    restore: function (p, src) {
      var r = (p && typeof p === 'object') ? restoreKept(p) : null;
      return r || restore(p, src);
    },
    none: function () { cur = null; seeN = 0; offW = 'peel'; beforeW = 'still'; },
    see: function (n) { seeN = Math.max(0, Math.min(100, Math.round(+n) || 0)); },
    off: function (w) { offW = OFF[w] ? w : 'peel'; },
    before: function (w) { beforeW = BEFORE[w] ? w : 'still'; },
    recording: function () { var p = json(); return p && p.before ? recOf() : null; },
    on: on,
    over: over,
    picture: picture,
    json: json,
    keep: keep,
    shelf: shelf,
    pick: pick,
    fresh: fresh,
    save: save,
    remove: remove,
    drawing: drawing,
    list: function () { return { fresh: freshP ? freshP.thumb : null, mine: mine.slice() }; },
    state: function () {
      var name = cur ? cur.name : null, can = on() ? draws() : null;
      return { name: name, label: !cur ? '' : READY[name] || (name === 'new' ? 'New' : 'Yours'), see: seeN, off: offW,
               before: beforeW === 'draws' && can !== false ? 'draws' : 'still', draws: can,
               fresh: !!freshP, mine: mine.length, where: where };
    }
  };
})();
