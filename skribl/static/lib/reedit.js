/* EDIT, ON SKRIBL'S OWN PAGES (the Edit post mock's fifth answer, the owner's
 * "all yes, build it", Dec 9; DECISIONS.md, "Edit post, part two"): the
 * editor opened on a drawing its author has posted, to change it, its link
 * kept. The page is the Pad or Flip with ?edit=<id> (the template sets
 * window.SKRIBL_REEDIT); the Library's Edit on a row links to it. Only with
 * the drawing's own key, the one this browser kept when it posted it without
 * an account: a drawing made with an account is its host's to change (on
 * Blooby, Edit post), and so is one a host's post holds (routes.py
 * edit_skribl says why).
 *
 * WHAT IT DOES, for either editor (each hands its own half to start()):
 *   1. fetches the drawing as its author may see it, ?for=edit, so it is not
 *      counted as a play (routes.py get_skribl), with the key in a header so
 *      the answer says whether a change can be saved here (changeHere); when
 *      it cannot, it says so and goes back BEFORE anybody draws, so a change
 *      that could not be saved is never started;
 *   2. lays it in the editor (load: every line there, Undo reaching them) and
 *      says so (ready: the header's Save, the Post sheet as a change, its
 *      title and caption as they were);
 *   3. Save sends the drawing as a post is built (save(payload)), to
 *      PUT /api/skribls/<id> (creation.replace_post: a new version with an id
 *      of its own, the old link sending people on), with its key from this
 *      browser's posted list; this browser's list then names the new
 *      version (lib/posted.js move);
 *   4. then goes back where it came from: the page before, when it was this
 *      site's (WORKING-AGREEMENTS, "Never stranded"), else the drawing's link
 *      page. The editor keeps no draft while it is open (PAD_DRAFT_OFF,
 *      FLIP_NO_DRAFT): the drawing here is the posted one.
 */
(function (global) {
  'use strict';
  var id = global.SKRIBL_REEDIT;
  if (!id) return;
  // Both handed to the page by the server (skribl/security.py), so a host
  // that mounts Skribl under a prefix gets its own (verify_seam).
  var base = global.SKRIBL_API_BASE, players = global.SKRIBL_PLAYER_BASE || '';
  var now = id;   // the newest version's id: as it was handed over, and once saved

  function linkPage() { return players + '/' + encodeURIComponent(now); }
  function back() {
    var r = document.referrer, same = false;
    try { same = !!r && new URL(r).origin === location.origin; } catch (e) {}
    if (same && history.length > 1) history.back();
    else location.href = linkPage();
  }
  // The key an author without an account was given, kept in this browser's posted list.
  function key() {
    try {
      var list = global.SkriblPosted ? global.SkriblPosted.list() : [];
      for (var i = 0; i < list.length; i++) if (list[i] && list[i].id === id && list[i].tok) return list[i].tok;
    } catch (e) {}
    return null;
  }

  function start(o) {
    // The header is sent even empty: it is what asks the question.
    global.fetch(base + '/' + encodeURIComponent(id) + '?for=edit', {
      credentials: 'same-origin', headers: { 'X-Skribl-Delete-Token': key() || '' } })
      .then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); })
      .then(function (env) {
        if (env.changeHere !== true) {
          if (o.toast) o.toast(env.changeWhere === 'post'
            ? 'This drawing is in a post. Change it from the post.'
            : 'This drawing can’t be changed here. It’s still just as you posted it.');
          setTimeout(back, 2400);
          return;
        }
        var d = env.skribl || {};
        now = env.id || id;      // (changed since the page that led here was opened, or the answer to that change never came: what was handed over is what is changed)
        o.load(d);
        o.ready(env.title || '', env.caption || '');
      })
      .catch(function () {
        if (o.toast) o.toast('Couldn’t open that drawing to change it. It may not be yours, or it’s gone.');
        setTimeout(back, 2400);
      });
  }

  /* The drawing, built as a post's payload is (the editor's own builder):
     answers a promise of null, or the reason it did not go. */
  function save(payload) {
    if (!payload) return Promise.resolve('Couldn’t make the drawing to save. Try again.');
    var body = { payload: payload };
    var k = key();
    if (k) body.deleteToken = k;
    var h = { 'Content-Type': 'application/json' };
    if (global.SKRIBL_CSRF_TOKEN) h['X-Skribl-CSRF'] = global.SKRIBL_CSRF_TOKEN;
    return global.fetch(base + '/' + encodeURIComponent(now), {
      method: 'PUT', headers: h, credentials: 'same-origin', body: JSON.stringify(body)
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (d) {
        if (r.ok && d && d.id) {
          now = d.id;
          if (global.SkriblPosted && global.SkriblPosted.move) global.SkriblPosted.move(id, d.id, payload.title);
          return null;
        }
        return (d && d.error) || 'Couldn’t save it. Try again.';
      });
    }, function () { return 'Couldn’t save it: no connection. Try again.'; });
  }

  global.SkriblReedit = { id: id, start: start, save: save, back: back };
})(window);
