/* THE POST SHEET'S CHOICES, FIVE BUTTONS (skribl/_skribl_post.html, both editors; the owner, Dec 29: "Some of the menus are huge, can they be more
   manageable?", and of the ways shown them, B, with "your pick of 5 buttons"; DECISIONS.md, "The Post sheet, five buttons").

   The sheet had a row for each choice, one under the other, and was half as tall again as a phone. Now a button for each says what is picked (Words,
   Comes, Wrap, Speed, Plays), and under them is the row of whichever is up, the same row it always was, in one place. Every control stays the sheet's own
   (lib/postsheet.js, lib/postname.js, each editor's): this only says which row is up, and reads what each has picked off the row itself.

   A BUTTON IS THERE WHERE ITS ROW IS: words on the back or none, a name or none, the Pad's speeds (a Flip has none). One that comes or goes, glides. Where
   fewer than two are there (a wrap done again: lib/rewrap.js) there is nothing to pick between, and the row stands alone.
   They are tabs: one stop for Tab, the arrows between them. */
(function (global) {
  'use strict';
  var doc = global.document, row = doc.getElementById('postChoices'), rooms = doc.getElementById('postRooms');
  var sheet = doc.getElementById('postSheet'), overlay = doc.getElementById('postOverlay');
  if (!row || !rooms || !sheet || !overlay) return;
  var $ = function (q) { return sheet.querySelector(q); };
  var said = function (q) { var e = $(q); return e ? e.textContent.trim() : ''; };
  var SAYS = {
    words: function () { return $('#postItsBloobSeg [data-who="me"].on') ? 'For you' : 'With it'; },
    comes: function () { return said('#postComes [aria-pressed="true"]'); },
    wrap: function () {
      var paper = $('#postWrapPaper:not([hidden]) .post-wrap-tile[aria-pressed="true"]'), at = said('#postWrapHint'), m;
      if (paper) return paper.getAttribute('aria-label') || 'Paper';
      m = /^(?:(Page \d+)|(\d+:\d\d)) of/.exec(at);
      return !m ? 'Finished' : m[1] || 'At ' + m[2];
    },
    speed: function () { return said('#postSpeedSeg button.on'); },
    plays: function () { return said('#postPlaysSeg:not([hidden]) button.on') || 'Forever'; }
  };
  var all = Array.prototype.map.call(row.children, function (b) {
    var key = b.getAttribute('data-post-choice'), room = doc.getElementById('postRoom-' + key);
    return { key: key, btn: b, room: room, field: room.firstElementChild, says: b.querySelector('.post-choice-says') };
  });
  var up = null;
  function there(c) { return !c.field.hidden && (c.key === 'wrap' || !sheet.classList.contains('is-rewrap')); }

  /* What each says, and which are there. */
  function look() {
    var here = all.filter(there);
    row.hidden = here.length < 2;
    all.forEach(function (c) {
      var t = SAYS[c.key](), out = !there(c);
      if (c.says.textContent !== t) c.says.textContent = t;
      if (c.btn.classList.contains('is-out') !== out) { c.btn.classList.toggle('is-out', out); c.btn.toggleAttribute('inert', out); }
    });
    if (!up || !there(up)) pick(here[0] || null, !up || overlay.hidden);
  }
  function pick(c, now) {
    if (c === up && (!c || !c.room.hidden)) return;
    var H = global.SkriblPostSheet && global.SkriblPostSheet.current;
    up = c;
    all.forEach(function (o) { var on = o === c; o.btn.setAttribute('aria-selected', String(on)); o.btn.tabIndex = on ? 0 : -1; });
    function change() { all.forEach(function (o) { o.room.hidden = o !== c; }); }
    if (now || !H || !H.settle || !rooms.getClientRects().length) { change(); return; }
    H.settle([rooms], change);
    if (c && c.room.animate && !global.matchMedia('(prefers-reduced-motion: reduce)').matches) c.room.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 220, easing: 'ease' });
  }
  row.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.post-choice');
    all.forEach(function (c) { if (c.btn === b) pick(c); });
  });
  row.addEventListener('keydown', function (e) {
    var here = all.filter(there), i = here.indexOf(up), to = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: here.length - 1 }[e.key];
    if (to === undefined || i < 0) return;
    e.preventDefault();
    pick(here[(to + here.length) % here.length]);
    up.btn.focus();
  });
  if (global.MutationObserver) {
    new MutationObserver(look).observe(rooms, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ['class', 'aria-pressed', 'hidden'] });
    new MutationObserver(look).observe(overlay, { attributes: true, attributeFilter: ['hidden'] });
    new MutationObserver(look).observe(sheet, { attributes: true, attributeFilter: ['class'] });
  }
  look();
  global.SkriblPostChoices = { up: function () { return up && up.key; }, pick: function (key) { all.forEach(function (c) { if (c.key === key && there(c)) pick(c); }); } };
})(window);
