/* Running Blooby's own button (social/templates/social/running.html; running.py
 * running_songs): EACH SONG KEPT ONCE, for the drawings from before they were.
 *
 * It asks for some of them to be moved, and again until there is no more, and the
 * line beside it says how many are left as it goes: a button tells its outcome.
 * Stopped halfway (no signal, the page closed), what was moved stays moved, and it
 * goes on from there. One that can't be moved stays as it is, and is said. Then
 * the room they left is given back, and the numbers over it are written again. */
(function () {
  'use strict';
  var doc = document, row = doc.querySelector('[data-songs]');
  if (!row) return;
  var go = row.querySelector('[data-songs-go]'), name = row.querySelector('[data-songs-name]'), meta = row.querySelector('[data-songs-meta]');
  var token = doc.querySelector('meta[name="social-csrf"]'), after = 0, moved = 0, busy = false;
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
  function tidy() {
    name.textContent = 'Every song is kept once'; meta.textContent = 'Giving back the room they left…';
    ask({ tidy: true }).then(function (j) {
      return again().then(function () {
        rest('Every song is kept once', j.ok ? 'The room they left is given back.' : 'The room they left is used again before the database grows.');
      });
    }).catch(function () { rest('Every song is kept once', 'The room they left is used again before the database grows.'); });
  }
  function step() {
    ask({ after: after })
      .then(function (j) {
        if (!j || !j.ok) throw new Error('refused');
        after = j.after; moved += j.moved;
        if (j.more) { name.textContent = 'Moved ' + moved + ', ' + j.left + ' to go'; step(); return; }
        if (!j.left) tidy();
        else rest(many(j.left) + (j.left === 1 ? ' stayed where it was' : ' stayed where they were'), 'The rest are kept once. Nothing is lost, and every one of them plays.', 'Try again');
        if (j.left) after = 0;
      })
      .catch(function () { rest('It stopped with ' + many(moved) + ' moved', 'What was moved stays moved. Nothing is lost.', 'Go on'); });
  }
  go.addEventListener('click', function () {
    if (busy) return;
    busy = true;
    go.setAttribute('aria-disabled', 'true'); go.textContent = 'Moving…';
    name.textContent = 'Moving them'; meta.textContent = 'Stay on this page.';
    step();
  });
})();
