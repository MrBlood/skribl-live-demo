/* Running Blooby's own button (social/templates/social/running.html; running.py
 * running_songs): EACH SONG KEPT ONCE, for the drawings from before they were.
 *
 * It asks for some of them to be moved, and again until there is no more, and the
 * line beside it says how many are left as it goes: a button tells its outcome.
 * Stopped halfway (no signal, the page closed), what was moved stays moved, and it
 * goes on from there. One that can't be moved stays as it is, and is said. Then
 * the room they left is given back, the same way, a few drawings at a time, and the
 * numbers over it are written again; stopped, or not all of it to be had just then,
 * it is still to give, here and the next time the page is opened. AND IT RESTS NOW AND
 * THEN, for five to ten minutes at a time, so as not to fill the database's disk with what the
 * database writes of it (Skribl's wants_rest): said, and gone on with by itself. */
(function () {
  'use strict';
  var doc = document, row = doc.querySelector('[data-songs]');
  if (!row) return;
  var go = row.querySelector('[data-songs-go]'), name = row.querySelector('[data-songs-name]'), meta = row.querySelector('[data-songs-meta]');
  var token = doc.querySelector('meta[name="social-csrf"]'), after = 0, moved = 0, busy = false, left = +row.getAttribute('data-songs'), only = !left, room = only;      // (`only`: the songs are all where songs are, and it is the room that is left; `room`: that was so as the page was opened)
  function many(n) { return n + (n === 1 ? ' song' : ' songs'); }
  function plays() { return left === 1 ? 'It plays as it did. ' : 'They play as they did. '; }
  function rest(words, more, again) {
    busy = false;
    name.textContent = words; meta.textContent = more;
    if (again) { go.textContent = again; go.removeAttribute('aria-disabled'); } else go.remove();
  }
  function ask(body) {
    return fetch(row.getAttribute('data-songs-url'), { method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': token ? token.getAttribute('content') : '' }, body: JSON.stringify(body) })
      .then(function (r) {
        if (r.status > 400 && r.status < 429) { var e = new Error('old'); e.old = true; throw e; }      // (signed out, or this page's own key has run out)
        return r.json();
      }).then(function (j) { if (!j || !j.ok) throw new Error('refused'); return j; });
  }
  /* What it says where it stopped. An answer that was lost on its way back may have moved some too: so how many there were is not said. */
  function stopped(e, words, again) {
    if (e && e.old) rest(words, 'This page has been open too long, or you have signed out. Open it again and go on. Nothing is lost.');
    else rest(words, 'What was done stays done. Nothing is lost.', again);
  }
  /* The card's own numbers, as the page would say them now. (Not read, they are as they were until the page is opened again.) */
  function again() {
    return fetch(location.href, { credentials: 'same-origin' }).then(function (r) { return r.text(); }).then(function (t) {
      var now = new DOMParser().parseFromString(t, 'text/html');
      ['[data-room-whole]', '.room'].forEach(function (q) { var a = doc.querySelector(q), b = now.querySelector(q); if (a && b) a.replaceWith(doc.adoptNode(b)); });
    }).catch(function () { /* as they were */ });
  }
  /* Resting: asked again every ten seconds, and nothing it says is touched until the answer is that it goes on. */
  function later(goOn) {
    var words = 'Resting for up to ten minutes, so as not to fill the disk. Leave this page open: it goes on by itself.';
    if (meta.textContent !== words) { meta.textContent = words; go.textContent = 'Resting…'; }
    setTimeout(goOn, 10000);
  }
  /* The room, given back: each drawing is written again where there is room, the newest first, and how far that has come is said. What is posted
   * while it goes can stand at the end and hold the rest: so where there is still a good deal to give, it is asked for once more, and once again. */
  var goes = 0, toGo = 0, wrote = 0;
  function tidy(before, all, resting) {
    var of = left ? many(left) + (left === 1 ? ' stayed where it was' : ' stayed where they were') : room ? 'Room to give back' : 'Every song is kept once';
    if (!resting) {
      name.textContent = of; go.textContent = only ? 'Giving it back…' : 'Moving…';
      meta.textContent = 'Giving back the room ' + (room ? 'no drawing needs' : 'the copies took') + (all ? ', ' + Math.round(100 * (all - toGo) / all) + '%' : '…');
    }
    ask({ tidy: true, before: before }).then(function (j) {
      toGo = j.left; wrote += j.written;
      if (j.more && j.rests) { later(function () { tidy(j.before, all || j.written + j.left, true); }); return; }
      if (j.more) { tidy(j.before, all || j.written + j.left); return; }
      if (j.still && !j.waits && ++goes < 3) { tidy(null); return; }
      goes = 0;
      return again().then(function () {
        only = !left;
        if (j.still) rest(only ? 'Some room is still to give back' : of, (left ? plays() : '') + (j.waits ? 'The database had ' + (left ? 'the room' : 'it') + ' in use just now' : 'That is as much ' + (left ? 'room ' : '') + 'as it could give just now') + '. Nothing is lost: try again later.', only ? 'Give it back' : 'Try again');
        else if (left) rest(of, plays() + (moved ? 'The rest are kept once' + (wrote ? ', and the room they left is given back.' : '.') : 'Nothing is lost.'), 'Try again');
        else if (!room) rest(of, 'The room the copies took is ' + (wrote ? 'given back.' : 'there for new drawings.'));      // (too little of it to be worth the trouble, on a small site: the database keeps it, and drawings fill it)
        else rest(wrote ? 'The room is given back' : 'There is none left to give back', wrote ? 'No drawing needed it any longer.' : 'It was given back already, or new drawings have it.');
      });
    }).catch(function (e) { only = !left; goes = 0; stopped(e, only ? 'Some room is still to give back' : of, only ? 'Give it back' : 'Try again'); });
  }
  function step() {
    ask({ after: after }).then(function (j) {
      after = j.after; moved += j.moved; left = j.left;
      if (j.more) {
        name.textContent = 'Moved ' + moved + ', ' + left + ' to go';
        if (j.rests) later(step); else { meta.textContent = 'Stay on this page.'; go.textContent = 'Moving…'; step(); }
        return;
      }
      after = 0;
      tidy(null);      // (whether or not any moved this time: what an earlier go left behind is still to give)
    }).catch(function (e) { stopped(e, 'It stopped partway', 'Go on'); });
  }
  go.addEventListener('click', function () {
    if (busy) return;
    busy = true;
    go.setAttribute('aria-disabled', 'true');
    if (only) { tidy(null); return; }
    go.textContent = 'Moving…';
    name.textContent = 'Moving them'; meta.textContent = 'Stay on this page.';
    step();
  });
})();
