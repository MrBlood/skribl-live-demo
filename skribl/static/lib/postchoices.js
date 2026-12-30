/* THE POST SHEET'S CHOICES, FIVE BUTTONS (skribl/_skribl_post.html, both editors; the owner, Dec 29: "Some of the menus are huge, can they be more
   manageable?", and of the ways shown them, B, with "your pick of 5 buttons"; DECISIONS.md, "The Post sheet, five buttons").

   The sheet had a row for each choice, one under the other, and was half as tall again as a phone. Now a button for each says what is picked (Words,
   Appear, Wrap, Speed, Plays), and under them is the row of whichever is up, the same row it always was, in one place. Every control stays the sheet's own
   (lib/postsheet.js, lib/postname.js, each editor's): this only says which row is up, and reads what each has picked off the row itself.
   APPEAR, how the words come (`comes` everywhere in the code), wears the mark of the way that is picked as well: each way's is in the button, and one shows.

   A BUTTON IS THERE WHERE ITS ROW IS: a name or none, the Pad's speeds (a Flip has none); what is there is known as the sheet opens, and does not change
   while it is up. WORDS IS ALWAYS THERE where the posts made here take them (since Dec 30, the owner's Yes to A of "Describe a drawing"): with none on the
   back it is where the drawing is described for somebody who can't see it (lib/describe.js), and says "None yet" or "Described". Where fewer than two are (a wrap done again: lib/rewrap.js) there is nothing to pick between, and the row
   stands alone.
   A host that opens the sheet to change one thing ("Viewers start at Auto · Change") has that row up: at(), from editor_compose.js.
   They are tabs: one stop for Tab, the arrows between them. */
(function (global) {
  'use strict';
  var doc = global.document, row = doc.getElementById('postChoices'), rooms = doc.getElementById('postRooms');
  var sheet = doc.getElementById('postSheet'), overlay = doc.getElementById('postOverlay');
  if (!row || !rooms || !sheet || !overlay) return;
  var $ = function (q) { return sheet.querySelector(q); };
  var said = function (q) { var e = $(q); return e ? e.textContent.trim() : ''; };
  var SAYS = {
    // (A Bloob first: who it is for. With none, whether the drawing has been described.)
    words: function () {
      return !$('#postItsBloob:not([hidden])') ? ($('#postTellBtn:not(.is-empty)') ? 'Described' : 'None yet') : $('#postItsBloobSeg [data-who="me"].on') ? 'For you' : 'With it';
    },
    comes: function () { var e = $('#postComes [aria-pressed="true"]'); return e && e.getAttribute('data-says') || said('#postComes [aria-pressed="true"]'); },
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
    return { key: key, btn: b, room: room, fields: Array.prototype.slice.call(room.children), says: b.querySelector('.post-choice-says') };
  });
  var up = null, picked = false;      // (picked: by somebody; until then the first that is there is up, whichever comes)
  function there(c) { return c.fields.some(function (f) { return !f.hidden; }) && (c.key === 'wrap' || !sheet.classList.contains('is-rewrap')); }

  /* What each says, and which are there. */
  function look() {
    var here = all.filter(there);
    row.hidden = here.length < 2;
    all.forEach(function (c) {
      var t = SAYS[c.key]();
      if (c.says.textContent !== t) c.says.textContent = t;
      if (c.btn.hidden === there(c)) c.btn.hidden = !there(c);
    });
    var way = $('#postComes [aria-pressed="true"]');
    if (way) row.querySelectorAll('[data-way]').forEach(function (g) { g.classList.toggle('is-at', g.getAttribute('data-way') === way.getAttribute('data-comes')); });
    if (!picked || !up || !there(up)) { picked = picked && !!up && there(up); pick(here[0] || null, !picked || overlay.hidden); }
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
    all.forEach(function (c) { if (c.btn === b) { picked = true; pick(c); } });
  });
  row.addEventListener('keydown', function (e) {
    var here = all.filter(there), i = here.indexOf(up), to = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: here.length - 1 }[e.key];
    if (to === undefined || i < 0) return;
    e.preventDefault();
    picked = true;
    pick(here[(to + here.length) % here.length]);
    up.btn.focus();
  });
  if (global.MutationObserver) {
    new MutationObserver(look).observe(rooms, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ['class', 'aria-pressed', 'hidden'] });
    new MutationObserver(look).observe(overlay, { attributes: true, attributeFilter: ['hidden'] });
    new MutationObserver(look).observe(sheet, { attributes: true, attributeFilter: ['class'] });
  }
  look();
  /* How much taller the tallest of the rows is than the one that is up, as they stand (lib/postsheet.js holdTop). */
  function more() {
    var most = 0;
    look();      // (the sheet is taking its place: the buttons are in it first)
    all.filter(there).forEach(function (c) {
      if (c.room.hidden) c.room.style.cssText = 'display: block !important; position: absolute; left: 0; right: 0; visibility: hidden';
      most = Math.max(most, c.room.offsetHeight);
      c.room.style.cssText = '';
    });
    return Math.max(0, most - rooms.offsetHeight);
  }
  global.SkriblPostChoices = { more: more, up: function () { return up && up.key; }, at: function (key) { all.forEach(function (c) { if (c.key === key && there(c)) { picked = true; pick(c, true); } }); } };
})(window);
