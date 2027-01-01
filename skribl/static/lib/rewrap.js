/* WRAP IT AGAIN (DECISIONS.md, "Wrap, mocked", answer 11): the editor opened
 * on a drawing its author has already posted, to change what shows before
 * Play and nothing else. The page is the Pad or Flip with ?wrap=<id> (the
 * template sets window.SKRIBL_REWRAP); a host's menu links to it ("Wrap it
 * again", the first line of your own post's menu on the Skribl site).
 *
 * WHAT IT DOES, for either editor (each hands its own half to start()):
 *   1. fetches the post as its author may see it, ?for=wrap so it is not
 *      counted as a play (routes.py api_get_skribl);
 *   2. lays it in the editor (load) and opens the Post sheet wrap-only
 *      (open): the picture, the Wrap row and "Save the wrap", nothing else;
 *   3. Save sends the wrap and its two pictures, made as a post's are, to
 *      PUT /api/skribls/<id>/wrap (skribl/wrapping.py), with the anonymous
 *      author's key from this browser's posted list when there is one;
 *   4. then goes back where it came from: the page before, when it was this
 *      site's (the way back is where you were: WORKING-AGREEMENTS, "Never
 *      stranded"), else the drawing's link page. Closing the sheet goes back
 *      too, wrapping nothing: the drawing here is the posted one, and drawing
 *      on it would change nothing that is kept.
 */
(function (global) {
  'use strict';
  var id = global.SKRIBL_REWRAP;
  if (!id) return;
  // Both handed to the page by the server (skribl/security.py), so a host
  // that mounts Skribl under a prefix gets its own (verify_seam).
  var base = global.SKRIBL_API_BASE, players = global.SKRIBL_PLAYER_BASE || '';
  // The drawing as it was handed over: changed since the page that led here was opened, it has an id of its own.
  var at = id;

  function linkPage() { return players + '/' + encodeURIComponent(at); }
  function back() {
    var r = document.referrer, same = false;
    try { same = !!r && new URL(r).origin === location.origin; } catch (e) {}
    if (same && history.length > 1) history.back();
    else location.href = linkPage();
  }
  // The key an anonymous author was given, kept in this browser's posted list.
  function key() {
    try {
      var list = global.SkriblPosted ? global.SkriblPosted.list() : [];
      for (var i = 0; i < list.length; i++) if (list[i] && (list[i].id === id || list[i].id === at) && list[i].tok) return list[i].tok;
    } catch (e) {}
    return null;
  }

  function start(o) {
    global.fetch(base + '/' + encodeURIComponent(id) + '?for=wrap', { credentials: 'same-origin' })
      .then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); })
      .then(function (env) {
        var d = env.skribl || {}, P = global.SkriblWrapPaper;
        at = env.id || id;
        o.load(d);
        // Its wrapping paper (Wrap, step 2), from beside the drawing, so the
        // sheet opens on the wrap as it is.
        var paper = d.wrap && d.wrap.paper;
        if (paper && P) return P.restore(paper, linkPage() + '/paper').then(function () { o.open(env.title || ''); });
        o.open(env.title || '');
      })
      .catch(function () {
        if (o.toast) o.toast('Couldn’t open that drawing to wrap it. It may not be yours, or it’s gone.');
        setTimeout(back, 2400);
      });
  }

  /* `wrap`: { at } / { page } / null; `cards`: { full, small, large } as a
     post's (`large`, its sharp one, replaced with the card: a wrap saved
     without one keeps none, since the old one shows the old wrap);
     `paper`: the wrapping paper's picture, with a wrap in paper (Wrap, step
     2); `drawing`: its recording, for one of the artist's own papers that
     draws itself (step 3); `tune`: the gift's tune, its stretch (step 4),
     the one it had when it came back with the paper (lib/wrappaper.js
     restore) unless it was changed or taken off: a wrap saved without one
     plays none. Answers a promise of null, or the reason it did not go. */
  function save(wrap, cards, paper, drawing, tune) {
    if (!cards || !cards.full) return Promise.resolve('Couldn’t make the wrap’s picture. Try again.');
    var body = { wrap: wrap || null, thumbnail: cards.full };
    if (paper) body.paper = paper;
    if (paper && drawing) body.paperDrawing = drawing;
    if (paper && tune) body.paperTune = tune;
    if (cards.small) body.thumbnailSmall = cards.small;
    if (cards.large) body.thumbnailLarge = cards.large;
    var k = key();
    if (k) body.deleteToken = k;
    var h = { 'Content-Type': 'application/json' };
    if (global.SKRIBL_CSRF_TOKEN) h['X-Skribl-CSRF'] = global.SKRIBL_CSRF_TOKEN;
    return global.fetch(base + '/' + encodeURIComponent(at) + '/wrap', {
      method: 'PUT', headers: h, credentials: 'same-origin', body: JSON.stringify(body)
    }).then(function (r) {
      if (r.ok) return null;
      return r.json().then(function (d) { return (d && d.error) || 'Couldn’t save the wrap. Try again.'; },
                           function () { return 'Couldn’t save the wrap. Try again.'; });
    }, function () { return 'Couldn’t save the wrap: no connection. Try again.'; });
  }

  global.SkriblRewrap = { id: id, start: start, save: save, back: back };
})(window);
