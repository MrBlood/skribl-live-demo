/* Running Blooby's own button (social/templates/social/running.html; running.py
 * running_songs): EACH SONG KEPT ONCE, for the drawings from before they were.
 *
 * It asks for some of them to be moved, and again until there is no more, and the
 * line beside it says how many are left as it goes: a button tells its outcome.
 * Stopped halfway (no signal, the page closed), what was moved stays moved, and it
 * goes on from there. One that can't be moved stays as it is, and is said. Then
 * the room they left is given back, and the numbers over it are written again; busy
 * just then, it is still to give, here and the next time the page is opened. */
(function () {
  'use strict';
  var doc = document, row = doc.querySelector('[data-songs]');
  if (!row) return;
  var go = row.querySelector('[data-songs-go]'), name = row.querySelector('[data-songs-name]'), meta = row.querySelector('[data-songs-meta]');
  var token = doc.querySelector('meta[name="social-csrf"]'), after = 0, moved = 0, busy = false, left = +row.getAttribute('data-songs'), only = !left;      // (`only`: the songs are all where songs are, and it is the room that is left)
  function many(n) { return n + (n === 1 ? ' song' : ' songs'); }
  function rest(words, more, again) {
    busy = false;
    name.textContent = words; meta.textContent = more;
    if (again) { go.textContent = again; go.removeAttribute('aria-disabled'); } else go.remove();
  }
  function ask(body) {
    return fetch(row.getAttribute('data-songs-url'), { method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': token ? token.getAttribute('content') : '' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json(); });
  }
  /* The card's own numbers, as the page would say them now. */
  function again() {
    return fetch(location.href, { credentials: 'same-origin' }).then(function (r) { return r.text(); }).then(function (t) {
      var now = new DOMParser().parseFromString(t, 'text/html');
      ['[data-room-whole]', '.room'].forEach(function (q) { var a = doc.querySelector(q), b = now.querySelector(q); if (a && b) a.replaceWith(doc.adoptNode(b)); });
    });
  }
  /* The room, given back. Whoever is looking at a drawing that moment is never made to wait for it for long, so it may be busy: then it is still there to give, and is asked for again. */
  function tidy() {
    var all = !moved && !left ? 'Room to give back' : left ? many(left) + (left === 1 ? ' stayed where it was' : ' stayed where they were') : 'Every song is kept once';
    name.textContent = all; meta.textContent = left || !moved ? 'Giving it back…' : 'Giving back the room they left…';
    ask({ tidy: true }).then(function (j) {
      return again().then(function () {
        if (!j.ok) throw new Error('busy');
        only = !left;
        if (left) rest(all, 'It plays as it did. The rest are kept once, and the room they left is given back.', 'Try again');
        else rest(moved ? all : 'The room is given back', moved ? 'The room they left is given back.' : 'No drawing needed it any longer.');
      });
    }).catch(function () { only = true; rest(all, 'Somebody was using the drawings, so the room is still to give back. Nothing is lost.', 'Give it back'); });
  }
  function step() {
    ask({ after: after })
      .then(function (j) {
        if (!j || !j.ok) throw new Error('refused');
        after = j.after; moved += j.moved; left = j.left;
        if (j.more) { name.textContent = 'Moved ' + moved + ', ' + left + ' to go'; step(); return; }
        after = 0;
        if (moved || !left) tidy();
        else rest(many(left) + (left === 1 ? ' stayed where it was' : ' stayed where they were'), 'It plays as it did. Nothing is lost.', 'Try again');
      })
      .catch(function () { rest('It stopped with ' + many(moved) + ' moved', 'What was moved stays moved. Nothing is lost.', 'Go on'); });
  }
  go.addEventListener('click', function () {
    if (busy) return;
    busy = true;
    go.setAttribute('aria-disabled', 'true');
    if (only) { go.textContent = 'Giving it back…'; tidy(); return; }
    go.textContent = 'Moving…';
    name.textContent = 'Moving them'; meta.textContent = 'Stay on this page.';
    step();
  });
})();
