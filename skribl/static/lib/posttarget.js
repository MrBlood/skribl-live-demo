/* WHERE A HOST'S PEOPLE POST, ON THE PAGE (skribl/posttarget.py, a host's
 * post_target; first for the Skribl site's own app, docs/SOCIAL-SITE.md
 * section 86: round nine's mock, the owner's "I'll say yes to all", Dec 8).
 *
 * The host's answer is data on the page (#skriblPostTarget, never run).
 *
 * SIGNED OUT the Post sheet is its sign-in (_skribl_post.html renders it in
 * the host's words): going to sign in writes the editor's own autosave first,
 * so the drawing is there when the person comes back, and the host brings
 * them back with ?post=1, which opens the sheet again. Keep drawing puts it
 * away.
 *
 * SIGNED IN the sheet offers the host's two ways (lib/postsheet.js offerArt),
 * as a host's composer does, and the editor's Post asks here first
 * (editor_post.js, flip.js: SkriblPostTarget.deliver): ART goes to the host's
 * address with the host's token, one key for every try, and opens where the
 * host answers, the editor's draft as after a post of its own; a
 * refusal is said in the host's words and the button says Try again. ADD TO
 * A POST hands the drawing over in this browser (lib/handoff.js) and goes to
 * the host's page that adds it to a post; the autosave stays, so nothing is
 * lost if the post is never written.
 */
(function (global) {
  'use strict';
  var doc = global.document;
  var el = doc.getElementById('skriblPostTarget');
  if (!el) return;
  var T;
  try { T = JSON.parse(el.textContent); } catch (e) { return; }
  if (!T || typeof T !== 'object' || !T.words) return;
  var W = T.words, R = W.refused || {};
  var sending = false, key = '';

  function sheet() { return global.SkriblPostSheet && global.SkriblPostSheet.current; }

  /* The editor's own autosave: the Pad's (editor_draft.js) or Flip's. */
  function keepDrawing() {
    try {
      if (typeof global.writeAutosave === 'function') global.writeAutosave();
      else if (typeof global.saveNow === 'function') global.saveNow();
    } catch (e) { /* the sign-in still goes: the autosave written as drawn is there */ }
  }
  /* Posted: as after the editor's own Post. The Pad drops its crash-recovery
     copy (clearAutosave, as editor_post.js does) and writes the drawing on the
     screen again as the page goes, so a step back finds the Pad as it was
     left (verify_linkpage's Back to Pad holds that for its own Post); Flip
     keeps its draft, as its own Post does. */
  function forgetDrawing() {
    try {
      if (global.SkriblOtherTab) global.SkriblOtherTab.done();
      if (typeof global.clearAutosave === 'function') global.clearAutosave();
    } catch (e) { /* posted all the same */ }
  }

  function newKey() {
    var a = new Uint8Array(16), out = '';
    if (global.crypto && global.crypto.getRandomValues) global.crypto.getRandomValues(a);
    else for (var i = 0; i < a.length; i++) a[i] = Math.floor(Math.random() * 256);
    for (var j = 0; j < a.length; j++) out += (a[j] < 16 ? '0' : '') + a[j].toString(16);
    return out;
  }

  function said(j) {
    if (j && j.error && R[j.error]) return R[j.error];
    if (j && j.status === 413 && R.too_big) return R.too_big;
    if (j && j.status === 429 && R.limited) return R.limited;
    if (j && j.status === 403 && R.stale) return R.stale;
    if (j && j.status === 401 && R.signed_out) return R.signed_out;
    return R.failed;
  }
  function refuse(words) {
    sending = false;
    var s = sheet();
    if (!s) return;
    s.setState('error');
    s.refuse(words);
  }

  function postArt(payload, title) {
    var headers = { 'Content-Type': 'application/json' };
    headers[T.token.header] = T.token.value;
    if (!key) key = newKey();
    var body = { art: true, title: title, payload: payload, key: key };
    // RELEASED FROM A STUDIO: the draft a host's Release opened (lib/savedrafts.js), named so the
    // host lets it go with the post, in one step.
    var D = global.SkriblSavedDrafts, releasing = D && D.releasing ? D.releasing() : null;
    if (releasing) body.draft = releasing;
    fetch(T.post_url, { method: 'POST', credentials: 'same-origin', headers: headers, body: JSON.stringify(body) })
      .then(function (r) {
        return r.json().catch(function () { return {}; }).then(function (j) {
          if (!j || typeof j !== 'object') j = {};
          j.status = r.status;
          return j;
        });
      }, function () { return { error: 'network' }; })
      .then(function (j) {
        // Opened where the host says: a path on this site, never another's.
        if (j.ok && typeof j.go === 'string' && j.go.charAt(0) === '/' && j.go.charAt(1) !== '/') {
          key = '';
          // (ITS OWN WORDS ARE IN A POST ONCE THE HOST SAYS SO, `bloob`, posttarget.py, and those that say what it shows, `told`: without that, the
          // copy that has them is not let go of.)
          if ((!payload.bloob || j.bloob) && (!payload.told || j.told)) forgetDrawing();
          global.location.assign(j.go);
          return;
        }
        refuse(said(j));
      });
  }

  function handOver(payload, preview) {
    var H = global.SkriblHandoff;
    if (!H) { refuse(R.failed); return; }
    H.put(payload, preview).then(function () { global.location.assign(T.add_url); },
                                 function () { refuse(R.failed); });
  }

  global.SkriblPostTarget = {
    /* The editor's Post, asked first: true when it is answered here. */
    deliver: function (payload, preview) {
      if (!T.signed_in) return true;          // the sheet is its sign-in: nothing is sent from it
      if (sending) return true;
      sending = true;
      var s = sheet(), art = s && s.art ? s.art() : null;
      if (art) postArt(payload, art.title);
      else handOver(payload, preview);
      return true;
    }
  };

  function ready() {
    var s = sheet();
    if (T.signed_in) {
      if (s && s.offerArt) s.offerArt({ start: 'art', art: W.art, post: W.post, line: W.line, post_line: W.post_line,
                                        button: W.button, busy: W.busy, untitled: W.untitled });
    } else {
      var go = doc.getElementById('postSigninGo'), keep = doc.getElementById('postSigninKeep');
      if (go) go.addEventListener('click', keepDrawing);
      if (keep) keep.addEventListener('click', function () { var x = sheet(); if (x && x.close) x.close(); });
    }
    // BACK FROM SIGNING IN (?post=1): the drawing restored, the sheet opens
    // again, and the address says nothing of it, so a reload does not.
    var q = new URLSearchParams(global.location.search);
    if (q.get('post') === '1') {
      q.delete('post');
      var rest = q.toString();
      try { global.history.replaceState(global.history.state, '', global.location.pathname + (rest ? '?' + rest : '') + global.location.hash); } catch (e) { /* stays */ }
      if (T.signed_in) {
        global.setTimeout(function () {
          var b = doc.getElementById('postBtn');
          if (b && !b.disabled) b.click();
        }, 600);
      }
    }
  }
  if (doc.readyState === 'complete') ready();
  else global.addEventListener('load', ready);
})(window);
