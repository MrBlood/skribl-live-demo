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
 *                    alone stays still, and so does a photo alone, with no
 *                    lines in its recording to draw)
 *   recording()      the recording one of the artist's own papers that draws
 *                    itself is posted with (`wrapPaperDrawing`; Wrap it
 *                    again's `paperDrawing`), or null
 *   on()             whether a paper is chosen and its picture is there
 *   over(canvas)     lays the paper over a canvas holding the drawing, in
 *                    place: the editors' picture of what is posted
 *   picture(w, h)    the paper alone at the drawing's shape, a data: URL
 *                    (posted as `wrapPaper`; kept beside the post)
 *   json()           the wrap's `paper` ({ see, ready?, off?, before?, fade? }),
 *                    or null: what a post carries (the server takes nothing
 *                    else)
 *   keep()           the same for a draft, which also names which paper of
 *                    yours ({ see, mine }) or holds a new one whole
 *                    ({ see, fresh: { picture, thumb, drawing } })
 *   state()          { name, label, see, off, before, draws, photo, fresh,
 *                    mine, tune, fade } for the sheet (draws: whether this
 *                    paper can draw itself; null while its picture is still
 *                    coming; photo: it can't because it is a photo alone,
 *                    with no lines to draw; tune: { name, seconds, of } or
 *                    null)
 *
 * THE GIFT'S TUNE (Wrap, step 4; answers 9 and 10): kept with the wrap, as
 * See-through is, so a paper picked after it keeps it, and none() (A moment)
 * takes it off with the paper.
 *
 *   tune()           the tune, or null: { data, seconds, name, of, and,
 *                    chosen in this browser, song, start, end, tempo }:
 *                    the stretch played, a WAV data: URL (posted as
 *                    `wrapPaperTune`; Wrap it again's `paperTune`), its
 *                    length, the song's name and whole length (said on the
 *                    sheet and kept in drafts, never posted: a song's name
 *                    is the person's own), and the whole song with where
 *                    the stretch sits in it, so Change opens it as it was
 *   setTune(t)       a tune from Add a tune or Change (lib/drawpaper.js),
 *                    or null: the cross
 *   fade(ms)         how long the tune fades, 0..4000 ms (the sheet's Fade,
 *                    under the tune; the owner's B, Dec 5): how long it
 *                    glides into the drawing's own music, or with none, how
 *                    long its end fades (lib/gifttune.js). 1.8 s until the
 *                    artist moves it; a post carries it (`fade`) only with a
 *                    tune, since without one there is nothing to fade
 *   keep()/restore() carry it in a draft whole; restore(p, src) of a posted
 *                    wrap whose paper says `tune: true` asks for its stretch
 *                    (src + '/tune', /s/<id>/paper/tune), named "Your tune"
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
  var tuneT = null;   // the gift's tune (tuneOf), or null
  var offW = 'peel';
  var beforeW = 'still';
  var FADE = 1800, fadeMs = FADE;   // the tune's fade (fade()), ms
  function offOf(p) { return p && OFF[p.off] ? p.off : 'peel'; }
  function fadeOf(p) {
    var f = p ? p.fade : null;
    return typeof f === 'number' && f >= 0 && f <= 4000 ? Math.round(f) : FADE;
  }
  /* A tune as kept: anything else is none. */
  function tuneOf(t) {
    if (!t || typeof t !== 'object' || typeof t.data !== 'string' || t.data.indexOf('data:audio/') !== 0) return null;
    var secs = +t.seconds;
    if (!(secs > 0)) return null;
    var o = { data: t.data, seconds: secs, name: typeof t.name === 'string' ? t.name.slice(0, 200) : '',
              of: +t.of >= secs ? +t.of : secs };
    if (typeof t.song === 'string' && t.song.indexOf('data:audio/') === 0) {
      o.song = t.song;
      o.start = Math.max(0, +t.start || 0);
      o.end = Math.max(o.start, +t.end || 0);
      if (t.tempo && typeof t.tempo === 'object') o.tempo = t.tempo;
    }
    return o;
  }
  /* A posted wrap's tune, its stretch alone: a WAV's length is its data
     chunk over its bytes a second (the server keeps the stretch as it was
     baked, lib/postedaudio.js, its tags taken out). */
  function wavSeconds(buf) {
    var v = new DataView(buf), rate = 0, i = 12;
    while (i + 8 <= v.byteLength) {
      var id = String.fromCharCode(v.getUint8(i), v.getUint8(i + 1), v.getUint8(i + 2), v.getUint8(i + 3));
      var n = v.getUint32(i + 4, true);
      if (id === 'fmt ' && i + 20 <= v.byteLength) rate = v.getUint32(i + 16, true);
      if (id === 'data') return rate > 0 ? Math.min(n, v.byteLength - i - 8) / rate : 0;
      i += 8 + n + (n & 1);
    }
    return 0;
  }
  function fetchTune(src) {
    return fetch(src, { credentials: 'same-origin' }).then(function (r) { return r.ok ? r.blob() : null; })
      .then(function (b) {
        if (!b || !b.size) return null;
        return Promise.all([b.arrayBuffer(), new Promise(function (res) {
          var fr = new FileReader();
          fr.onload = function () { res(fr.result); };
          fr.onerror = function () { res(null); };
          fr.readAsDataURL(b.type ? b : new Blob([b], { type: 'audio/wav' }));
        })]);
      })
      .then(function (got) {
        return got ? tuneOf({ data: got[1], seconds: wavSeconds(got[0]), name: 'Your tune' }) : null;
      }, function () { return null; });
  }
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
    if (!p || typeof p !== 'object') { cur = null; seeN = 0; offW = 'peel'; beforeW = 'still'; tuneT = null; fadeMs = FADE; return Promise.resolve(false); }
    seeN = Math.max(0, Math.min(100, p.see | 0));
    offW = offOf(p);
    beforeW = beforeOf(p);
    fadeMs = fadeOf(p);
    // Its tune: a draft's, whole; a post's, kept beside it (skribl/papers.py),
    // asked for as the paper is, unless one was chosen meanwhile. THE WRAP IS
    // BACK ONCE ITS TUNE IS (Wrap it again, lib/rewrap.js, opens the sheet
    // then): Save sends what came back, and a wrap saved before the tune had
    // come would have been saved without it, and the tune cleared.
    tuneT = tuneOf(p.tune);
    var tuneBack = p.tune === true && src
      ? fetchTune(src + '/tune').then(function (t) { if (t && !tuneT) tuneT = t; if (onTune) onTune(); }) : null;
    var both = function (pp) { return tuneBack ? Promise.all([pp, tuneBack]).then(function (r) { return r[0]; }) : pp; };
    if (p.ready && READY[p.ready]) return both(choose(p.ready));
    if (!src) { cur = null; return Promise.resolve(false); }
    var pick = { name: 'yours', img: null, ready: false, drawing: null };
    cur = pick;
    // One that draws itself was kept with its recording (skribl/papers.py).
    var rec = beforeW !== 'draws' ? null : fetch(src + '.json', { credentials: 'same-origin' })
      .then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
    return both(Promise.all([load(src), rec]).then(function (got) {
      if (cur !== pick) return false;
      if (!got[0]) { cur = null; return false; }
      pick.img = got[0];
      if (got[1] && typeof got[1] === 'object') pick.drawing = got[1];
      return true;
    }));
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
  /* A PHOTO ALONE IS A PAPER (the owner's yes, Dec 6: "picture alone as
     wrapping paper, with no drawn mark needed"), and it has nothing to draw:
     its recording is the photo with no lines, so it stays still, as one kept
     as a picture alone does. Draw on it still opens that recording, the
     photo under the pen as it was chosen. */
  function linesIn(rec) {
    var f = rec && Array.isArray(rec.frames) ? rec.frames[0] : rec;
    return !!(f && Array.isArray(f.strokes) && f.strokes.length);
  }
  function draws() { return on() && (cur.ready || linesIn(recOf())); }
  /* Why a paper can't draw itself: false for one with a recording and no
     lines (a photo alone), true for one kept as a picture alone. */
  function picOnly() { return on() && !cur.ready && !!recOf() && !linesIn(recOf()); }
  function json() { return on() ? asIs() : null; }
  function asIs() {
    var p = { see: seeN };
    if (cur.ready) p.ready = cur.name;
    if (offW !== 'peel') p.off = offW;
    // Asked of a paper whose picture is in; one still coming is taken at its word.
    if (beforeW === 'draws' && (!on() || draws())) p.before = 'draws';
    if (tuneT) p.fade = fadeMs;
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
  /* What a draft keeps (keep(), above). keep({ media: false }) is a quick
     autosave's (Flip's, in localStorage, whose rule is that media bytes never
     go there, flip.js): a new paper's picture and recording and the tune are
     left out, and `left` says which bytes, by their lengths, so the record
     beside it in IndexedDB that has them can be told for the same (merge). */
  function bytesOf(p) {
    var f = p && p.fresh && typeof p.fresh.picture === 'string' ? p.fresh.picture.length : 0;
    var t = p && p.tune && typeof p.tune.data === 'string' ? p.tune.data.length : 0;
    return f || t ? f + ':' + t : '';
  }
  function keep(o) {
    // WHAT IS STILL ON ITS WAY IN IS CHOSEN ALL THE SAME (Dec 21): a save in
    // that moment (a reload's own, a page put away) must not write it away. A
    // quick record whose bytes have yet to come back is kept as it was said...
    if (o && o.media === false && owed && owed.at === gen) return owed.p;
    if (!cur) return null;   // ...and a paper whose picture is loading, by its name
    var p = asIs();
    if (cur.name === 'new' && freshP) p.fresh = { picture: freshP.picture, thumb: freshP.thumb, drawing: freshP.drawing };
    else if (cur.id) p.mine = cur.id;
    if (tuneT) p.tune = tuneT;
    if (o && o.media === false && bytesOf(p)) {
      p.left = bytesOf(p);
      delete p.fresh;
      delete p.tune;
    }
    return p;
  }
  var owed = null;   // { p, at }: a quick record restored, and gen() then, until merge() has its bytes
  function restoreKept(p) {
    owed = p.left ? { p: p, at: gen } : null;
    seeN = Math.max(0, Math.min(100, p.see | 0));
    offW = offOf(p);
    beforeW = beforeOf(p);
    fadeMs = fadeOf(p);
    tuneT = tuneOf(p.tune);
    if (p.fresh && p.fresh.picture) return fresh(p.fresh);
    if (typeof p.mine === 'string') return pickMine(p.mine);
    return null;
  }

  /* Told when a posted wrap's tune comes (it is asked for after the sheet
     shows the paper): the sheet shows it then. */
  var onTune = null;

  /* Every change to the wrap made here counts one (gen()): a quick
     autosave's merge (flip.js) lays the paper it kept in IndexedDB only over
     the one it restored, never over one chosen since. */
  var gen = 0, wholeP = null;
  function changes(f) { return function () { gen++; return f.apply(null, arguments); }; }

  window.SkriblWrapPaper = {
    READY: READY,
    OFF: OFF,
    BEFORE: BEFORE,
    choose: changes(choose),
    restore: changes(function (p, src) {
      var r = (p && typeof p === 'object') ? restoreKept(p) : null;
      return r || restore(p, src);
    }),
    none: changes(function () { cur = null; seeN = 0; offW = 'peel'; beforeW = 'still'; tuneT = null; fadeMs = FADE; }),
    see: changes(function (n) { seeN = Math.max(0, Math.min(100, Math.round(+n) || 0)); }),
    off: changes(function (w) { offW = OFF[w] ? w : 'peel'; }),
    before: changes(function (w) { beforeW = BEFORE[w] ? w : 'still'; }),
    recording: function () { var p = json(); return p && p.before ? recOf() : null; },
    tune: function () { return on() ? tuneT : null; },
    setTune: changes(function (t) { tuneT = tuneOf(t); return !!tuneT; }),
    fade: changes(function (ms) { fadeMs = Math.max(0, Math.min(4000, Math.round(+ms) || 0)); }),
    onTune: function (f) { onTune = typeof f === 'function' ? f : null; },
    on: on,
    over: over,
    picture: picture,
    json: json,
    keep: keep,
    /* Whether a draft of the wrap carries bytes (a new paper's, the tune's):
       a quick autosave then keeps them in IndexedDB (flip.js). */
    heavy: function () { return !!bytesOf(keep()); },
    /* ...and the wrap whole, as the text the Pad's draft and an editor over a
       host's page keep there; null with none to carry. The same text while
       nothing about it has changed, so a save can tell it is kept already. */
    whole: function () {
      var p = keep();
      if (!bytesOf(p)) return (wholeP = null);
      var lite = JSON.stringify(keep({ media: false }));
      if (!wholeP || wholeP.lite !== lite || wholeP.fresh !== freshP || wholeP.tune !== tuneT)
        wholeP = { lite: lite, fresh: freshP, tune: tuneT, text: JSON.stringify(p) };
      return wholeP.text;
    },
    /* A quick autosave's paper (keep({ media: false })), and the full one
       kept beside it: the full one restored when the bytes the quick one
       left out are those, and the wrap is as the quick one restored it
       (`at`, gen() then). True when it was. */
    merge: function (lite, full, at) {
      if (!lite || !lite.left || !full || bytesOf(full) !== lite.left || gen !== at) return false;
      gen++;
      var r = restoreKept(full);
      if (!r) restore(full);
      return true;
    },
    gen: function () { return gen; },
    // A quick record restored, its paper's bytes still to come (merge), or not come at all.
    waiting: function () { return !!(owed && owed.at === gen); },
    shelf: shelf,
    pick: changes(pick),
    fresh: changes(fresh),
    save: save,
    remove: changes(remove),
    drawing: drawing,
    list: function () { return { fresh: freshP ? freshP.thumb : null, mine: mine.slice() }; },
    state: function () {
      var name = cur ? cur.name : null, can = on() ? draws() : null;
      return { name: name, label: !cur ? '' : READY[name] || (name === 'new' ? 'New' : 'Yours'), see: seeN, off: offW,
               before: beforeW === 'draws' && can !== false ? 'draws' : 'still', draws: can,
               photo: can === false && picOnly(),
               fresh: !!freshP, mine: mine.length, where: where,
               tune: tuneT ? { name: tuneT.name, seconds: tuneT.seconds, of: tuneT.of } : null, fade: fadeMs };
    }
  };
})();
